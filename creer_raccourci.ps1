param([string]$Dossier = (Split-Path -Parent $MyInvocation.MyCommand.Path))

$Dossier = $Dossier.TrimEnd('\')
$bat = Join-Path $Dossier "lancer_comptabilite.bat"
$ico = Join-Path $Dossier "logo.ico"

if (-not (Test-Path $bat)) {
    Write-Host "ERREUR : fichier introuvable : $bat"
    exit 1
}
if (-not (Test-Path $ico)) {
    Write-Host "ERREUR : icone introuvable : $ico"
    exit 1
}

$w = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath("Desktop")
$cheminRaccourci = Join-Path $desktop "Comptabilite Sculpteur.lnk"

$lnk = $w.CreateShortcut($cheminRaccourci)
$lnk.TargetPath = $bat
$lnk.WorkingDirectory = $Dossier
$lnk.IconLocation = "$ico,0"
$lnk.Description = "Comptabilite Sculpteur"
$lnk.Save()

Write-Host "Raccourci cree sur le bureau : $cheminRaccourci"
Write-Host "Icone : $ico"
