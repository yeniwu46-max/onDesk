# Create desktop and Start Menu shortcuts (no exe build required)
# Usage: powershell -ExecutionPolicy Bypass -File scripts\create_shortcut.ps1

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Launcher = Join-Path $Root "launch_deskpet.bat"

if (-not (Test-Path $Launcher)) {
    throw "Missing launcher: $Launcher"
}

$Wsh = New-Object -ComObject WScript.Shell
$Desktop = [Environment]::GetFolderPath("Desktop")
$StartMenu = Join-Path ([Environment]::GetFolderPath("StartMenu")) "Programs"
$LinkName = "DeskPet.lnk"

foreach ($Dir in @($Desktop, $StartMenu)) {
    $Lnk = Join-Path $Dir $LinkName
    $Sc = $Wsh.CreateShortcut($Lnk)
    $Sc.TargetPath = $Launcher
    $Sc.WorkingDirectory = $Root
    $Sc.WindowStyle = 7
    $Sc.Description = "Desktop Pet"
    $Sc.Save()
    Write-Host "Shortcut: $Lnk"
}

$BinDir = Join-Path $env:LOCALAPPDATA "DeskPet"
New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
Copy-Item $Launcher (Join-Path $BinDir "launch_deskpet.bat") -Force
$CmdShim = Join-Path $BinDir "deskpet.cmd"
$batContent = "@echo off`r`ncd /d `"$Root`"`r`ncall `"$Launcher`"`r`n"
[System.IO.File]::WriteAllText($CmdShim, $batContent)

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($UserPath -notlike "*$BinDir*") {
    [Environment]::SetEnvironmentVariable("Path", ($UserPath + ";" + $BinDir), "User")
    Write-Host "Added deskpet command (new terminal)"
}

Write-Host "Done. Double-click DeskPet on Desktop."
