import json
from pathlib import Path
import sys


def lister_fichiers_recursif(repertoire_base):
    liste_resultat = []

    p = Path(repertoire_base)


    try:
        for fichier in p.rglob('*'):
            if fichier.is_file():

                liste_resultat.append([str(fichier.resolve()), fichier.stat().st_size])

    except PermissionError:
        pass

    return liste_resultat
def trier_fichiers(liste_fichiers):

    return sorted(liste_fichiers, key=lambda x: x[1], reverse=True)


def filtrer_fichiers(liste_fichiers, taille_mini_mib, nb_maxi_fichiers):
    liste_filtree = []
    seuil_octets = taille_mini_mib * 1048576

    for element in liste_fichiers:
        if element[1] > seuil_octets:
            liste_filtree.append(element)

    return liste_filtree[:nb_maxi_fichiers]


def creer_json(liste_fichiers, nom_fichier_json):

    for liste_fichier in liste_fichiers:

        liste_fichier[0] = liste_fichier[0].replace('\\', '\\\\')

    with open(nom_fichier_json, 'w', encoding='utf-8') as f:
        json.dump(liste_fichiers, f, indent=4)


if __name__ == "__main__":


    if len(sys.argv) > 1:
        repertoire_de_base = sys.argv[1]
    else:

        repertoire_de_base = "."

    print(f"Analyse de : {repertoire_de_base}")

    ma_liste = lister_fichiers_recursif(repertoire_de_base)

    if ma_liste:
        ma_liste_triee = trier_fichiers(ma_liste)
        ma_liste_finale = filtrer_fichiers(ma_liste_triee, 10, 100)
        creer_json(ma_liste_finale, "resultat.json")
        print("Fichier resultat.json généré avec succès.")
    else:
        print("Aucun fichier trouvé.")