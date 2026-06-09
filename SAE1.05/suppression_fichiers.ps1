Write-Output "Script PowerShell pour supprimer des fichiers sans confirmation"
$reponse = Read-Host "Veuillez confirmer (OUI)"
if ($reponse -eq "OUI") {
    $conf = Read-Host "Etes-vous certain ? (OUI)"
    if ($conf -eq "OUI") {
    } else { Write-Output "Annulé" }
} else { Write-Output "Annulé" }
Read-Host "Entrée pour quitter..."