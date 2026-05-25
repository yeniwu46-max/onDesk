# 打包桌宠并创建桌面 / 开始菜单快捷方式
# 用法: powershell -ExecutionPolicy Bypass -File scripts\deploy.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "==> 检查依赖..."
python -m pip install -q -r requirements.txt
$BuildExe = $true
try {
    python -m pip install -q pyinstaller 2>$null
} catch {
    $BuildExe = $false
    Write-Host "磁盘空间不足或 pip 失败，将仅创建快捷方式（不打包 exe）"
}

if (-not (Test-Path "assets\sprites\idle\00.png")) {
    Write-Host "==> 生成/导入精灵图..."
    python scripts\import_user_sprites.py
}

$Exe = Join-Path $Root "dist\DeskPet.exe"
if ($BuildExe) {
    Write-Host "==> PyInstaller 打包 (约 1-2 分钟)..."
    python -m PyInstaller --noconfirm desk_pet.spec 2>$null
    if (Test-Path $Exe) {
        $UserAssets = Join-Path $Root "dist\assets"
        if (-not (Test-Path $UserAssets)) {
            Copy-Item -Recurse (Join-Path $Root "assets") $UserAssets
        }
        Write-Host "已生成: $Exe"
    } else {
        Write-Host "exe 打包跳过，使用脚本启动"
    }
}

& (Join-Path $Root "scripts\create_shortcut.ps1")

Write-Host ""
Write-Host "部署完成! 双击桌面「Q版桌宠」启动。"
if (Test-Path $Exe) {
    Write-Host "  独立程序: $Exe"
}
Write-Host "  开发启动: $Root\启动桌宠.bat"
