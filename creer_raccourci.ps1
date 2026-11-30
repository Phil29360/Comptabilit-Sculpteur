param([string]$Dossier = (Split-Path -Parent $MyInvocation.MyCommand.Path))

$w = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath("Desktop")
$cheminRaccourci = Join-Path $desktop "Comptabilite Sculpteur.lnk"

$lnk = $w.CreateShortcut($cheminRaccourci)
$lnk.TargetPath = (Join-Path $Dossier "lancer_comptabilite.bat")
$lnk.WorkingDirectory = $Dossier
$lnk.IconLocation = (Join-Path $Dossier "logo.ico")
$lnk.Description = "Comptabilite Sculpteur"
$lnk.Save()

Write-Host "Raccourci cree sur le bureau : $cheminRaccourci"
