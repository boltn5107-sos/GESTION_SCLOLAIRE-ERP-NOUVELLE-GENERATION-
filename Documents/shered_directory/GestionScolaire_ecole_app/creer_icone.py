"""
creer_icone.py
Génère GestionScolaire.ico à partir du logo de l'application (diplôme),
pour le .exe compilé et les raccourcis de l'installeur.
"""

import icons
from PIL import Image


def creer():
    img = icons._obtenir_pil("diplome", 256, "#2563EB")
    img.save(
        "GestionScolaire.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print("OK : GestionScolaire.ico genere")


if __name__ == "__main__":
    creer()
