# Sync project to E:\sai\desk_pet, build exe, create shortcuts
$ErrorActionPreference = "Stop"
$Src = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Dst = "E:\sai\desk_pet"

New-Item -ItemType Directory -Force -Path "E:\sai" | Out-Null
robocopy $Src $Dst /E /XD .venv build dist __pycache__ /NFL /NDL /NJH /NJS /nc /ns /np | Out-Null

Set-Location $Dst
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}
.\.venv\Scripts\pip install -q -r requirements.txt pyinstaller
.\.venv\Scripts\python scripts\import_user_sprites.py
.\.venv\Scripts\python -m PyInstaller --noconfirm desk_pet.spec
Copy-Item -Recurse -Force assets dist\assets

$Exe = Join-Path $Dst "dist\DeskPet.exe"
$Wsh = New-Object -ComObject WScript.Shell
foreach ($Dir in @([Environment]::GetFolderPath("Desktop"), "E:\sai", "$env:APPDATA\Microsoft\Windows\Start Menu\Programs")) {
    $Sc = $Wsh.CreateShortcut((Join-Path $Dir "DeskPet.lnk"))
    $Sc.TargetPath = $Exe
    $Sc.WorkingDirectory = Split-Path $Exe
    $Sc.Save()
}
"@echo off`r`nstart `"`" `"$Exe`"`r`n" | Set-Content "E:\sai\launch_deskpet.bat" -Encoding ASCII
Write-Host "Done: $Exe"
