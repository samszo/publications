#!/usr/bin/env python3
"""Copie les PDF et DOCX de chaque chapitre (_chapitres/) dans le site html.

Lancé par Quarto après le rendu (project: post-render dans _quarto.yml).
Les liens « Télécharger ce chapitre » ajoutés par style/telechargements.lua
pointent vers _book/telechargements/. Pour mettre à jour ces fichiers,
relancer d'abord : python3 outils/chapitres.py --to pdf,docx
"""
import glob, os, shutil

SORTIE = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book")


def main():
    if not os.path.isdir(os.path.join(SORTIE, "chapitres")):
        return  # rendu sans html
    dest = os.path.join(SORTIE, "telechargements")
    os.makedirs(dest, exist_ok=True)
    n = 0
    for f in sorted(glob.glob("_chapitres/*.pdf") + glob.glob("_chapitres/*.docx")):
        shutil.copy2(f, dest)
        n += 1
    print(f"Téléchargements : {n} fichiers copiés dans {dest}")


if __name__ == "__main__":
    main()
