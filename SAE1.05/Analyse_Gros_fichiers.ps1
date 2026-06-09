Write-Output "1. Choix du dossier..."
$rep = python selecteur.py

if ($rep) {
    $rep = $rep.Trim()
    if (Test-Path $rep) {
        Write-Output "   Dossier : $rep"

        Write-Output "2. Analyse en cours..."
        python analyse_donnees.py "$rep"

        Write-Output "3. Lancement de l'interface..."
        python affichage_graphique.py
    }
}
Read-Host "Fini. Entrée pour quitter..."