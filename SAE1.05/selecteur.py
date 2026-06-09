import sys
from PyQt5.QtWidgets import QApplication, QFileDialog
from pathlib import Path


def selectionner_dossier():

    app = QApplication(sys.argv)


    dossier_choisi = QFileDialog.getExistingDirectory(None, "Sélectionnez le répertoire à analyser")


    if dossier_choisi:

        chemin_propre = Path(dossier_choisi)


        print(chemin_propre.resolve())


if __name__ == "__main__":
    selectionner_dossier()