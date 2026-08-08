"""
activation.py
Protection du logiciel par clé d'accès unique par ordinateur, valable
une durée limitée (12 mois par défaut).

- id_machine()          : code d'installation propre à chaque PC (affiché au client).
- cle_activation()      : clé d'accès pour un code d'installation et une date
                          de fin de licence (même formule que generer_cle.py,
                          outil réservé au fournisseur).
- verifier_cle()        : renvoie la date de fin de licence si la clé saisie
                          est valide pour ce PC, sinon None.
- date_fin_licence()    : date de fin = aujourd'hui + nombre de mois.
"""

import hashlib
import hmac
import os
import platform
import subprocess
import sys
import uuid
from datetime import date, timedelta

# ----------------------------------------------------------------------
# REGLAGES DU FOURNISSEUR  (à personnaliser)
# ----------------------------------------------------------------------
_SECRET = b"GS-2026-K3Y-7fK2-9dQ1-xR4p-Lm8Z"

CONTACT_TELEPHONE = "+221 77 446 74 96"
CONTACT_EMAIL = "www.seex74@email.com"

# Fichier de coordonnées lu à côté du programme (et distribué avec le
# .exe). S'il existe, il prend le pas sur les constantes ci-dessus :
# le fournisseur peut ainsi changer son numéro / email sans recompiler.
# Format : une coordonnée par ligne (ex : "Téléphone : +221 77 00 00 00").
CONTACT_FICHIER = "contact.txt"


def _repertoire_programme():
    """Dossier où se trouve le programme (.exe) ou le script en cours."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _charger_contact_fichier():
    """Lit les coordonnées depuis contact.txt s'il existe."""
    chemin = os.path.join(_repertoire_programme(), CONTACT_FICHIER)
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            lignes = [l.strip() for l in f if l.strip()]
        return lignes or None
    except (OSError, UnicodeDecodeError):
        return None


def texte_contact():
    """Coordonnées du fournisseur, affichées dans le logiciel."""
    lignes = _charger_contact_fichier()
    if lignes is None:
        lignes = []
        if CONTACT_TELEPHONE:
            lignes.append(f"Téléphone : {CONTACT_TELEPHONE}")
        if CONTACT_EMAIL:
            lignes.append(f"Email : {CONTACT_EMAIL}")
    return "\n".join(lignes)


# ----------------------------------------------------------------------
_MASQUE = 0x08000000  # CREATE_NO_WINDOW : pas de console qui clignote
_EPOQUE = date(2000, 1, 1)
_JOURS_PAR_MOIS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def nettoyer(texte):
    """Normalise un code saisi : majuscules, sans tirets ni espaces."""
    return texte.upper().replace("-", "").replace(" ", "")


def formater(code):
    """Formate un code en groupes de 5 caractères (plus lisible)."""
    brut = nettoyer(code)
    if len(brut) < 20:
        return brut
    return "-".join(brut[i:i + 5] for i in range(0, 20, 5))


def date_fin_licence(mois=12):
    """Date de fin de licence = aujourd'hui + 'mois' mois (mois-à-mois)."""
    aujourd = date.today()
    total = aujourd.month - 1 + mois
    annee = aujourd.year + total // 12
    mois_cible = total % 12 + 1
    jour = min(aujourd.day, _JOURS_PAR_MOIS[mois_cible - 1])
    return date(annee, mois_cible, jour)


# ----------------------------------------------------------------------
def _code_date(fin):
    """Encodage de la date de fin : jours depuis 2000-01-01 en hexa (4 car.)."""
    return format((fin - _EPOQUE).days, "X").zfill(4)


def _date_depuis_code(code_date):
    """Retrouve la date de fin encodée dans une clé."""
    return _EPOQUE + timedelta(days=int(code_date, 16))


def cle_activation(code_installation, fin):
    """Clé d'accès pour un code d'installation, valable jusqu'à 'fin'.

    Les 4 premiers caractères codent la date de fin de licence, les 16
    suivants sont une signature : seule la clé du fournisseur fonctionne.
    """
    code_date = _code_date(fin)
    signature = hmac.new(
        _SECRET,
        f"{nettoyer(code_installation)}|{code_date}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:16].upper()
    return formater(code_date + signature)


def verifier_cle(code_installation, cle_saisie):
    """Renvoie la date de fin de licence si la clé est valide, sinon None."""
    brut = nettoyer(cle_saisie)
    if len(brut) != 20:
        return None
    code_date, signature = brut[:4], brut[4:]
    attendue = hmac.new(
        _SECRET,
        f"{nettoyer(code_installation)}|{code_date}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:16].upper()
    if not hmac.compare_digest(signature, attendue):
        return None
    try:
        return _date_depuis_code(code_date)
    except ValueError:
        return None


# ----------------------------------------------------------------------
def _executer(commande, delai):
    """Lance une commande sans afficher de console et renvoie sa sortie."""
    try:
        p = subprocess.run(
            commande, capture_output=True, text=True, timeout=delai,
            creationflags=_MASQUE,
        )
        return p.stdout
    except Exception:
        return ""


def _identifiants():
    """Rassemble plusieurs identifiants stables de l'ordinateur."""
    resultats = []

    sortie = _executer(["wmic", "csproduct", "get", "UUID"], 10)
    for ligne in sortie.splitlines():
        ligne = ligne.strip().strip("\x00")
        if ligne and ligne.lower() != "uuid":
            resultats.append(ligne)
            break

    if not resultats:
        sortie = _executer(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_ComputerSystemProduct).UUID"], 15)
        ligne = sortie.strip()
        if ligne and "Win32_ComputerSystemProduct" not in ligne:
            resultats.append(ligne)

    try:
        resultats.append(hex(uuid.getnode()))
    except Exception:
        pass

    try:
        resultats.append(platform.node())
    except Exception:
        pass

    return resultats


def id_machine():
    """Code d'installation de l'ordinateur actuel."""
    brut = "|".join(_identifiants()).encode("utf-8", "ignore")
    empreinte = hashlib.sha256(brut).hexdigest().upper()[:20]
    return formater(empreinte)
