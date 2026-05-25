<<<<<<< HEAD
# Q 版桌面宠物 (Desk Pet)

Windows 透明置顶桌面宠物，基于 Python + PySide6。角色素材通过 `assets/manifest.json` 配置，支持 AI 生成多帧 PNG 替换。

## 上传到 GitHub

本地已初始化 Git 并完成首次提交。你只需登录 GitHub 后执行：

```powershell
cd f:\homework\desk_pet
gh auth login
gh repo create desk_pet --public --source=. --remote=origin --push
```

若仓库已在 GitHub 上创建（空仓库），改用：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\push_github.ps1 -RepoUrl https://github.com/你的用户名/desk_pet.git
```

`dist/`、`.venv/`、个人设置 `assets/settings.json` 不会上传（见 `.gitignore`）。

## 快速开始

```powershell
cd f:\homework\desk_pet
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python scripts\import_user_sprites.py    # 导入你生成的立绘/精灵条（推荐）
# 或 python scripts\prepare_placeholders.py   # 从 reference.png 生成占位精灵
python main.py
```

## 操作

| 操作 | 效果 |
|------|------|
| 左键拖拽 | 拎起宠物，松开后落回任务栏上方 |
| 右键菜单 | **大小**、**动画帧率**、**侧边栏隐藏/唤出**、暂停行走、坐下、重载素材、退出 |
| 侧边露出条 | 隐藏到左/右侧后，点击屏幕边缘露出的约 24px 区域可唤出 |

## 目录结构

```
desk_pet/
├── main.py
├── pet/                 # 窗口、动画、状态机
├── assets/
│   ├── reference.png    # 角色参考图
│   ├── manifest.json    # 动画状态配置
│   └── sprites/         # 各状态 PNG 帧
├── scripts/
│   └── prepare_placeholders.py
└── desk_pet.spec        # PyInstaller 打包
```

## 导入你的精灵图（站立 / 走路条 / 拎起 / 坐下）

把四张图放在 Cursor 工作区 `assets/` 下（或复制到 `assets/sources/` 并命名为 `stand.png`、`walk.png`、`drag.png`、`sit.png`），然后：

```powershell
python scripts\import_user_sprites.py
python main.py
```

脚本会自动：去除棋盘格背景、横向切帧、生成 `walk_left`（镜像）、更新 `manifest.json`。

也可手动将 PNG 放入 `assets/sprites/` 并编辑 `manifest.json`，运行中右键 **重新加载素材**。

### 统一规格建议

- 画布 256×256 或 320×320，PNG RGBA
- 角色约占画布高度 70–80%，**不要立牌底座**

### Prompt 模板（每次生成复用）

**Positive:**

```
chibi anime full body, navy messy hair, red sleepy eyes, black open jacket,
white t-shirt, dark rolled pants, grey sneakers, hugging light grey briefcase
with two buckles, clean lineart, flat cel shading, transparent background,
same character design, [ACTION: standing idle / walking right / being lifted / sitting]
```

**Negative:**

```
different face, different hair color, background, watermark, text, standee base,
extra limbs, deformed hands, blurry
```

将 `[ACTION]` 换成：`standing idle frame N`、`walking right cycle frame N` 等。

### 状态与目录

| 状态 | 目录 | 建议帧数 |
|------|------|----------|
| idle | `sprites/idle/` | 4–8 |
| walk_right | `sprites/walk_right/` | 4 |
| walk_left | `sprites/walk_left/` | 4 |
| drag | `sprites/drag/` | 1–2 |
| sit | `sprites/sit/` | 1–2 |
| fall | `sprites/fall/` | 2–3 |

`manifest.json` 示例：

```json
{
  "display_scale": 1.0,
  "walk_pixels_per_frame": 3,
  "states": {
    "idle": {
      "frames": ["idle/00.png", "idle/01.png"],
      "fps": 8,
      "loop": true
    }
  }
}
```

- `walk_pixels_per_frame`：行走时每帧水平移动的像素数
- `loop: false`：播完切状态（如 fall 落地）

## 快捷启动（推荐）

```powershell
cd f:\homework\desk_pet
powershell -ExecutionPolicy Bypass -File scripts\create_shortcut.ps1
```

会在**桌面**和**开始菜单**创建 `DeskPet` 快捷方式；也可双击项目里的 `launch_deskpet.bat`。

新开终端后还可输入命令 `deskpet` 启动。

## 打包 exe（可选，需足够磁盘空间）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\deploy.ps1
# 成功时生成 dist\DeskPet.exe，快捷方式会优先启动 exe
```

## 版权

参考图/角色若为他人 OC，请勿未授权商用或二次发布。
=======
# onDesk
桌宠
>>>>>>> 58dbd9c523226426830079a0b937e42a96878491
