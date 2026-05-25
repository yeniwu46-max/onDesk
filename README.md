# onDesk

Q 版 Windows 桌面宠物（桌宠），基于 Python + PySide6。角色素材通过 `assets/manifest.json` 配置。

仓库：https://github.com/yeniwu46-max/onDesk

## 快速开始

```powershell
git clone https://github.com/yeniwu46-max/onDesk.git
cd onDesk
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python scripts\import_user_sprites.py
python main.py
```

## 操作

| 操作 | 效果 |
|------|------|
| 左键拖拽 | 拎起宠物，松开后落回任务栏上方 |
| 右键菜单 | **大小**、**动画帧率**、**侧边栏隐藏/唤出**、暂停行走、坐下、重载素材、退出 |
| 侧边露出条 | 隐藏到左/右侧后，点击屏幕边缘露出区域可唤出 |

## 目录结构

```
onDesk/
├── main.py
├── pet/                 # 窗口、动画、状态机
├── assets/
│   ├── reference.png
│   ├── manifest.json
│   └── sprites/
├── scripts/
│   ├── import_user_sprites.py
│   └── github_publish.ps1
└── desk_pet.spec
```

## 导入精灵图

将 `stand.png`、`walk.png`、`drag.png`、`sit.png` 放入 `assets/sources/`，然后：

```powershell
python scripts\import_user_sprites.py
```

脚本会去除棋盘格背景（保留肤色）、切帧并更新 `manifest.json`。

## 打包 exe

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install_to_sai.ps1
# 或在本目录: pip install pyinstaller && pyinstaller desk_pet.spec
```

`dist/`、`.venv/` 不会提交到 Git（见 `.gitignore`）。

## 版权

参考图/角色若为他人 OC，请勿未授权商用或二次发布。
