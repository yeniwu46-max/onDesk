"""Transparent always-on-top desktop pet window."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QWidget

from pet.behavior import (
    clamp_x,
    dock_y,
    pick_walk_direction,
    random_walk_interval_ms,
    work_area,
)
from pet.settings import load_settings, save_settings
from pet.sprite import SpriteManifest, SpritePlayer
from pet.states import PetMode, PetStateMachine

SCALE_OPTIONS = [
    (0.75, "小 (75%)"),
    (1.0, "标准 (100%)"),
    (1.25, "大 (125%)"),
    (1.5, "特大 (150%)"),
    (2.0, "超大 (200%)"),
]

FPS_OPTIONS = [
    (0.5, "慢 (0.5x)"),
    (0.75, "较慢 (0.75x)"),
    (1.0, "正常 (1x)"),
    (1.25, "较快 (1.25x)"),
    (1.5, "快 (1.5x)"),
    (2.0, "很快 (2x)"),
]

# 隐藏到侧边后，屏幕内仍露出的窗口宽度比例（至少 56px）
SIDEBAR_VISIBLE_RATIO = 0.42
SIDEBAR_MIN_PEEK = 56


class PetWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._settings = load_settings()
        self._manifest = SpriteManifest()
        self._manifest.set_display_scale(float(self._settings["display_scale"]))
        self._manifest.set_fps_multiplier(float(self._settings["fps_multiplier"]))

        self._player = SpritePlayer(self._manifest)
        self._fsm = PetStateMachine()

        self._label = QLabel(self)
        self._label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._label.setStyleSheet("background: transparent;")
        self._label.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self._base_height = 0

        self._dragging = False
        self._drag_offset = QPoint()
        self._fall_target_y: int | None = None
        self._walk_direction = 1

        self._hidden_side: str | None = self._settings.get("hidden_side")
        self._pos_before_hide: QPoint | None = None

        self._player.frame_changed.connect(self._on_frame)
        self._player.state_finished.connect(self._on_state_finished)

        self._walk_timer = QTimer(self)
        self._walk_timer.timeout.connect(self._schedule_walk)
        self._walk_timer.setSingleShot(True)

        self._fall_timer = QTimer(self)
        self._fall_timer.timeout.connect(self._tick_fall)
        self._fall_timer.setInterval(16)

        self._sit_timer = QTimer(self)
        self._sit_timer.timeout.connect(self._end_sit)
        self._sit_timer.setSingleShot(True)

        self._build_menu()
        self._place_on_taskbar()
        self._player.set_state("idle")
        if self._hidden_side:
            self._apply_sidebar_hide(self._hidden_side)
        else:
            self._schedule_walk()

    def _persist_settings(self) -> None:
        save_settings(
            {
                "display_scale": self._manifest.display_scale,
                "fps_multiplier": self._manifest.fps_multiplier,
                "hidden_side": self._hidden_side,
            }
        )

    def _build_menu(self) -> None:
        self._menu = QMenu(self)

        size_menu = self._menu.addMenu("大小")
        self._scale_group = QActionGroup(self)
        for scale, label in SCALE_OPTIONS:
            act = QAction(label, self)
            act.setCheckable(True)
            act.setData(scale)
            if abs(self._manifest.display_scale - scale) < 0.01:
                act.setChecked(True)
            act.triggered.connect(lambda checked, s=scale: self._set_scale(s) if checked else None)
            self._scale_group.addAction(act)
            size_menu.addAction(act)

        fps_menu = self._menu.addMenu("动画帧率")
        self._fps_group = QActionGroup(self)
        for mult, label in FPS_OPTIONS:
            act = QAction(label, self)
            act.setCheckable(True)
            act.setData(mult)
            if abs(self._manifest.fps_multiplier - mult) < 0.01:
                act.setChecked(True)
            act.triggered.connect(lambda checked, m=mult: self._set_fps(m) if checked else None)
            self._fps_group.addAction(act)
            fps_menu.addAction(act)

        sidebar_menu = self._menu.addMenu("侧边栏")
        self._act_hide_left = QAction("隐藏到左侧", self)
        self._act_hide_left.triggered.connect(lambda: self._hide_to_side("left"))
        sidebar_menu.addAction(self._act_hide_left)

        self._act_hide_right = QAction("隐藏到右侧", self)
        self._act_hide_right.triggered.connect(lambda: self._hide_to_side("right"))
        sidebar_menu.addAction(self._act_hide_right)

        self._act_show_sidebar = QAction("从侧边栏唤出", self)
        self._act_show_sidebar.triggered.connect(self._show_from_sidebar)
        self._act_show_sidebar.setEnabled(self._hidden_side is not None)
        sidebar_menu.addAction(self._act_show_sidebar)

        self._menu.addSeparator()

        self._act_pause = QAction("暂停/auto 行走", self)
        self._act_pause.setCheckable(True)
        self._act_pause.toggled.connect(self._toggle_walking)
        self._menu.addAction(self._act_pause)

        self._act_sit = QAction("坐下", self)
        self._act_sit.triggered.connect(self._start_sit)
        self._menu.addAction(self._act_sit)

        self._act_reload = QAction("重新加载素材", self)
        self._act_reload.triggered.connect(self._reload_assets)
        self._menu.addAction(self._act_reload)

        self._menu.addSeparator()
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(QApplication.quit)
        self._menu.addAction(quit_action)

    def _update_sidebar_menu_state(self) -> None:
        self._act_show_sidebar.setEnabled(self._hidden_side is not None)
        hidden = self._hidden_side is not None
        self._act_hide_left.setEnabled(not hidden)
        self._act_hide_right.setEnabled(not hidden)

    def _set_scale(self, scale: float) -> None:
        self._manifest.set_display_scale(scale)
        self._persist_settings()
        self._player.set_state(self._fsm.sprite_state, restart=False)
        self._refresh_frame()

    def _set_fps(self, mult: float) -> None:
        self._manifest.set_fps_multiplier(mult)
        self._persist_settings()
        self._player.refresh_timing()

    def _refresh_frame(self) -> None:
        pix = self._player.current_pixmap()
        self._resize_to_pixmap(pix)

    def _screen(self):
        return QApplication.primaryScreen()

    def _hide_to_side(self, side: str) -> None:
        if self._hidden_side:
            return
        screen = self._screen()
        if not screen:
            return
        self._pos_before_hide = self.pos()
        self._hidden_side = side
        self._walk_timer.stop()
        if self._fsm.mode == PetMode.WALK:
            self._stop_walk()
        self._apply_sidebar_hide(side)
        self._persist_settings()
        self._update_sidebar_menu_state()

    def _peek_pixels(self) -> int:
        return max(SIDEBAR_MIN_PEEK, int(self.width() * SIDEBAR_VISIBLE_RATIO))

    def _apply_sidebar_hide(self, side: str) -> None:
        screen = self._screen()
        if not screen:
            return
        geo = work_area(screen)
        peek = self._peek_pixels()
        y = self.y()
        if side == "left":
            x = geo.left() - self.width() + peek
        else:
            x = geo.right() - peek
        self.move(x, y)

    def _show_from_sidebar(self) -> None:
        if not self._hidden_side:
            return
        screen = self._screen()
        if not screen:
            return
        if self._pos_before_hide is not None:
            geo = work_area(screen)
            x = clamp_x(screen, self._pos_before_hide.x(), self.width())
            y = min(self._pos_before_hide.y(), dock_y(screen, self.height()))
            y = max(geo.top(), y)
            self.move(x, y)
        else:
            self._place_on_taskbar()
        self._hidden_side = None
        self._pos_before_hide = None
        self._persist_settings()
        self._update_sidebar_menu_state()
        self._schedule_walk()

    def _is_peek_click(self, event: QMouseEvent) -> bool:
        screen = self._screen()
        if not screen or not self._hidden_side:
            return False
        geo = work_area(screen)
        g = event.globalPosition().toPoint()
        peek = self._peek_pixels()
        if self._hidden_side == "left":
            return geo.left() <= g.x() < geo.left() + peek
        return geo.right() - peek < g.x() <= geo.right()

    def _place_on_taskbar(self) -> None:
        screen = self._screen()
        if not screen:
            return
        pix = self._player.current_pixmap()
        self._resize_to_pixmap(pix)
        geo = work_area(screen)
        x = geo.right() - self.width() - 80
        y = dock_y(screen, self.height())
        self.move(x, y)
        self._base_height = self.height()

    def _resize_to_pixmap(self, pix: QPixmap) -> None:
        old_bottom = self.y() + self.height()
        self._label.setPixmap(pix)
        self._label.resize(pix.size())
        self.resize(pix.size())
        self._label.move((self.width() - self._label.width()) // 2, 0)
        if self._base_height and self._fsm.mode in (PetMode.WALK, PetMode.IDLE, PetMode.SIT):
            if not self._hidden_side:
                self.move(self.x(), old_bottom - self.height())
        self._base_height = max(self._base_height, self.height())

    def _on_frame(self, pix: QPixmap) -> None:
        self._resize_to_pixmap(pix)
        if self._fsm.mode == PetMode.WALK and not self._dragging and not self._hidden_side:
            self._step_walk()

    def _step_walk(self) -> None:
        screen = self._screen()
        if not screen:
            return
        dx = self._manifest.walk_pixels_per_frame * self._walk_direction
        x = clamp_x(screen, self.x() + dx, self.width())
        self.move(x, self.y())
        geo = work_area(screen)
        at_edge = x <= geo.left() or x >= geo.right() - self.width()
        if at_edge:
            self._stop_walk()

    def _stop_walk(self) -> None:
        self._walk_timer.stop()
        name = self._fsm.to_idle()
        self._player.set_state(name)

    def _schedule_walk(self) -> None:
        if self._hidden_side or not self._fsm.walking_enabled or self._dragging:
            self._walk_timer.start(random_walk_interval_ms())
            return
        if self._fsm.mode not in (PetMode.IDLE, PetMode.SIT):
            self._walk_timer.start(5000)
            return
        screen = self._screen()
        if not screen:
            return
        direction = pick_walk_direction(screen, self.x(), self.width())
        self._walk_direction = direction
        name = self._fsm.to_walk(direction)
        self._player.set_state(name)
        self._walk_timer.start(8000)

    def _toggle_walking(self, paused: bool) -> None:
        self._fsm.walking_enabled = not paused
        if paused:
            self._walk_timer.stop()
            if self._fsm.mode == PetMode.WALK:
                self._stop_walk()
        else:
            self._schedule_walk()

    def _start_sit(self) -> None:
        if self._dragging or self._hidden_side:
            return
        self._walk_timer.stop()
        name = self._fsm.to_sit()
        self._player.set_state(name)
        self._sit_timer.start(6000)

    def _end_sit(self) -> None:
        if self._fsm.mode == PetMode.SIT:
            name = self._fsm.to_idle()
            self._player.set_state(name)
            self._schedule_walk()

    def _reload_assets(self) -> None:
        try:
            scale = self._manifest.display_scale
            fps_mult = self._manifest.fps_multiplier
            self._manifest.reload()
            self._manifest.set_display_scale(scale)
            self._manifest.set_fps_multiplier(fps_mult)
            self._player.set_state(self._fsm.sprite_state, restart=True)
            self._refresh_frame()
        except (OSError, KeyError, FileNotFoundError) as exc:
            print(f"Reload failed: {exc}")

    def _on_state_finished(self, state: str) -> None:
        if state.startswith("walk"):
            self._stop_walk()
            self._schedule_walk()
        elif state == "fall":
            name = self._fsm.on_fall_finished()
            self._player.set_state(name)
            self._schedule_walk()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            if self._hidden_side and self._is_peek_click(event):
                self._show_from_sidebar()
                event.accept()
                return
            if self._hidden_side:
                event.accept()
                return
            self._dragging = True
            self._walk_timer.stop()
            self._fall_timer.stop()
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            name = self._fsm.to_drag()
            if self._manifest.has_state("drag"):
                self._player.set_state(name)
            else:
                self._player.set_state(self._fsm.to_idle())
            event.accept()
            return
        if event.button() == Qt.MouseButton.RightButton:
            self._update_sidebar_menu_state()
            self._menu.exec(event.globalPosition().toPoint())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._dragging and event.buttons() & Qt.MouseButton.LeftButton:
            pos = event.globalPosition().toPoint() - self._drag_offset
            self.move(pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._dragging:
            self._dragging = False
            self._start_fall()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _start_fall(self) -> None:
        screen = self._screen()
        if not screen:
            name = self._fsm.to_idle()
            self._player.set_state(name)
            return
        target = dock_y(screen, self.height())
        if abs(self.y() - target) < 2:
            name = self._fsm.to_idle()
            self._player.set_state(name)
            self._schedule_walk()
            return
        self._fall_target_y = target
        if self._manifest.has_state("fall"):
            name = self._fsm.to_fall()
            self._player.set_state(name)
        self._fall_timer.start()

    def _tick_fall(self) -> None:
        if self._fall_target_y is None:
            self._fall_timer.stop()
            return
        dy = self._fall_target_y - self.y()
        if abs(dy) <= 8:
            self.move(self.x(), self._fall_target_y)
            self._fall_target_y = None
            self._fall_timer.stop()
            if self._fsm.mode == PetMode.FALL:
                if self._manifest.has_state("fall") and not self._manifest.states["fall"].loop:
                    return
            name = self._fsm.to_idle()
            self._player.set_state(name)
            self._schedule_walk()
            return
        step = max(8, int(abs(dy) * 0.25))
        self.move(self.x(), self.y() + (step if dy > 0 else -step))
