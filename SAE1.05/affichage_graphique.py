import sys
import json
import random
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton, QLineEdit, QMessageBox
from PyQt5.QtChart import QChart, QChartView, QPieSeries
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt

NB_LEGENDES_PAR_PAGE = 25
FICHIER_JSON = "resultat.json"

class Onglets(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Résultat de recherche des 'gros' fichiers...")
        self.setGeometry(200, 100, 1000, 700)
        self.onglets = QTabWidget()
        self.setCentralWidget(self.onglets)
    def add_onglet(self, titre, layout_a_ajouter):
        onglet = QWidget()
        layout_onglet = QVBoxLayout()
        layout_onglet.addWidget(layout_a_ajouter)
        onglet.setLayout(layout_onglet)
        self.onglets.addTab(onglet, titre)

class Camembert:
    def __init__(self, liste_fichiers, liste_couleurs):
        self.liste_fichiers = liste_fichiers
        self.liste_couleurs = liste_couleurs
    def dessine_camembert(self):
        series = QPieSeries()
        series.setLabelsVisible(True)
        taille_totale = sum(item[1] for item in self.liste_fichiers)
        if taille_totale == 0: taille_totale = 1
        font = QFont("Arial Narrow", 12, QFont.Bold)
        for i, (nom, taille) in enumerate(self.liste_fichiers):
            etiquette = f"{taille // 1048576} MiB"
            slice_ = series.append(etiquette, taille)
            if i < len(self.liste_couleurs):
                slice_.setBrush(self.liste_couleurs[i])
            slice_.setLabelFont(font)
            slice_.setLabelPosition(slice_.LabelPosition.LabelOutside)
        for slice_ in series.slices():
            slice_.setLabelVisible(slice_.angleSpan() > 6)
        fromage = QChart()
        fromage.addSeries(series)
        fromage.setTitle("Répartition des tailles des fichiers")
        fromage.legend().hide()
        return QChartView(fromage)

class Legendes:
    def __init__(self, liste_fichiers, liste_couleurs, num_legende_start):
        self.liste_fichiers = liste_fichiers
        self.liste_couleurs = liste_couleurs
        self.num_legende_start = num_legende_start
        self.num_legende_stop = min(len(liste_fichiers), num_legende_start + 25)
        self.cases_a_cocher = []
    def dessine_legendes(self):
        legendes = QWidget()
        layout_legendes = QVBoxLayout(legendes)
        layout_legendes.setAlignment(Qt.AlignTop)
        for i in range(self.num_legende_start, self.num_legende_stop):
            case = QCheckBox()
            case.setChecked(False)
            self.cases_a_cocher.append(case)
            rect = QLabel()
            rect.setFixedSize(16, 16)
            c = self.liste_couleurs[i].name()
            rect.setStyleSheet(f"background-color: {c}; border: 1px solid black;")
            nom = self.liste_fichiers[i][0]
            taille = self.liste_fichiers[i][1] // 1048576
            lbl = QLabel(f"{nom} <span style='color:red;'>({taille} MiB)</span>")
            ligne = QHBoxLayout()
            ligne.addWidget(case)
            ligne.addWidget(rect)
            ligne.addWidget(lbl)
            w_ligne = QWidget()
            w_ligne.setLayout(ligne)
            layout_legendes.addWidget(w_ligne)
        return legendes
    def recupere_etats_case_a_cocher(self):
        return [c.isChecked() for c in self.cases_a_cocher]

class Boutons:
    def __init__(self, repertoire_base, callback):
        self.repertoire_base = repertoire_base
        self.callback = callback
    def dessine_boutons(self):
        boutons = QWidget()
        layout = QVBoxLayout(boutons)
        layout.setAlignment(Qt.AlignTop)
        btn = QPushButton("Créer le script pwsh de suppression des fichiers...")
        btn.setFixedSize(500, 40)
        btn.clicked.connect(self.callback)
        txt = QLineEdit()
        txt.setText(self.repertoire_base)
        txt.setFixedSize(490, 30)
        layout.addWidget(btn, alignment=Qt.AlignHCenter)
        layout.addWidget(txt, alignment=Qt.AlignHCenter)
        return boutons

tous_les_objets_legendes = []
donnees_globales = []

def creation_script_suppression():
    lignes = []
    lignes.append('Write-Output "Script PowerShell pour supprimer des fichiers sans confirmation"')
    lignes.append('$reponse = Read-Host "Veuillez confirmer (OUI)"')
    lignes.append('if ($reponse -eq "OUI") {')
    lignes.append('    $conf = Read-Host "Etes-vous certain ? (OUI)"')
    lignes.append('    if ($conf -eq "OUI") {')
    idx_global = 0
    for obj_legende in tous_les_objets_legendes:
        etats = obj_legende.recupere_etats_case_a_cocher()
        for est_coche in etats:
            if est_coche:
                chemin = donnees_globales[idx_global][0]
                lignes.append(f'        Remove-Item -Path "{chemin}" -Force')
            idx_global += 1
    lignes.append('    } else { Write-Output "Annulé" }')
    lignes.append('} else { Write-Output "Annulé" }')
    lignes.append('Read-Host "Entrée pour quitter..."')
    with open("suppression_fichiers.ps1", "w", encoding="utf-8") as f:
        f.write("\n".join(lignes))
    QMessageBox.information(None, "Succès", "Script 'suppression_fichiers.ps1' généré !")

def generer_couleurs(nb):
    liste = []
    for _ in range(nb):
        liste.append(QColor(random.randint(0,255), random.randint(0,255), random.randint(0,255)))
    return liste

if __name__ == "__main__":
    app = QApplication(sys.argv)
    try:
        with open(FICHIER_JSON, 'r', encoding='utf-8') as f:
            donnees_globales = json.load(f)
    except:
        donnees_globales = []
    couleurs = generer_couleurs(len(donnees_globales))
    fenetre = Onglets()
    if donnees_globales:
        cam = Camembert(donnees_globales, couleurs)
        fenetre.add_onglet("Camembert", cam.dessine_camembert())
        nb_pages = (len(donnees_globales) // NB_LEGENDES_PAR_PAGE) + 1
        for i in range(nb_pages):
            debut = i * NB_LEGENDES_PAR_PAGE
            if debut < len(donnees_globales):
                leg = Legendes(donnees_globales, couleurs, debut)
                tous_les_objets_legendes.append(leg)
                fenetre.add_onglet(f"Légende {i+1}", leg.dessine_legendes())
        path_str = "Répertoire analysé"
        if donnees_globales: path_str = str(Path(donnees_globales[0][0]).parent)
        ihm = Boutons(path_str, creation_script_suppression)
        fenetre.add_onglet("IHM", ihm.dessine_boutons())
    fenetre.show()
    sys.exit(app.exec_())