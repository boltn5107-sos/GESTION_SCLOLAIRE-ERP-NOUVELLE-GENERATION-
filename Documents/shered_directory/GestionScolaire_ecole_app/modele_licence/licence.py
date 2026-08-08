"""
licence.py
Module CLIENT de protection par licence signée (Ed25519).
A copier dans votre projet et a distribuer AVEC l'application.

SECURITE AMELIOREE (vs secret partagé/HMAC) :
  - Le client ne possede QUE la clé PUBLIQUE du fournisseur.
  - Une licence ne peut être générée que par le fournisseur (clé privée).
  - Même si un attaquant extrait la clé publique de l'exécutable,
    il ne PEUT PAS forger de licences valides.

MISE EN PLACE (voir licence_outils.py) :
  1. Fournisseur :  python licence_outils.py --generer
     -> crée cle_privee.pem (gardée secrète) + cle_publique.pem
  2. Copier le contenu de cle_publique.pem dans PUBLIC_KEY_PEM ci-dessous.
  3. Fournisseur : python licence_outils.py --licence <CODE_MACHINE> --mois 12
  4. Client :      verifier_licence(code_machine, licence) au démarrage.

FORMAT D'UNE LICENCE :  V + AAAA-MM-JJ (fin) + signature base32 (copier-coller)

Dépendance à installer :  pip install cryptography
"""

import base64
import hashlib
import platform
import subprocess
import uuid
from datetime import date, datetime

try:
    from cryptography.hazmat.primitives import serialization
except ImportError:
    raise SystemExit(
        "Module 'cryptography' manquant.\nInstallez-le :  pip install cryptography"
    )

# ----------------------------------------------------------------------
# A REMPLACER par la clé publique du fournisseur (sortie de
# `licence_outils.py --generer`, fichier cle_publique.pem).
# ----------------------------------------------------------------------
PUBLIC_KEY_PEM = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEASCGr/Z3ieCPg9Gl4dvSTq3gPsL81wNVFCvptazAuI0Y=
-----END PUBLIC KEY-----"""

VERSION = "V"  # marqueur de version du format (faites-le évoluer si besoin)

_cle_publique = None


def _obtenir_cle_publique():
    """Charge la clé publique une seule fois (au premier contrôle)."""
    global _cle_publique
    if _cle_publique is not None:
        return _cle_publique
    try:
        _cle_publique = serialization.load_pem_public_key(PUBLIC_KEY_PEM)
    except Exception:
        raise RuntimeError(
            "Clé publique invalide dans PUBLIC_KEY_PEM de licence.py.\n"
            "Générez une paire avec licence_outils.py --generer puis "
            "collez le contenu de cle_publique.pem."
        )
    return _cle_publique


# ----------------------------------------------------------------------
# Normalisation / formatage
# ----------------------------------------------------------------------
def nettoyer(texte):
    """Normalise un code : majuscules, sans tirets ni espaces."""
    return (texte or "").upper().replace("-", "").replace(" ", "")


def formater(texte):
    """Formate un code en groupes de 5 caractères (plus lisible)."""
    brut = nettoyer(texte)
    if len(brut) < 5:
        return brut
    return "-".join(brut[i:i + 5] for i in range(0, len(brut), 5))


# ----------------------------------------------------------------------
# Encodage base32 (sans caractères de remplissage)
# ----------------------------------------------------------------------
def _b32_encoder(donnees):
    return base64.b32encode(donnees).decode("ascii").rstrip("=")


def _b32_decoder(texte):
    t = texte.upper().rstrip("=")
    pad = (8 - len(t) % 8) % 8
    return base64.b32decode(t + "=" * pad)


# ----------------------------------------------------------------------
# Dates
# ----------------------------------------------------------------------
def _date_depuis_texte(texte):
    return datetime.strptime(texte, "%Y%m%d").date()


# ----------------------------------------------------------------------
# Empreinte de l'ordinateur (code d'installation)
# ----------------------------------------------------------------------
def _executer(commande, delai=10):
    """Lance une commande sans fenêtre et renvoie sa sortie."""
    try:
        masque = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        p = subprocess.run(
            commande, capture_output=True, text=True, timeout=delai,
            creationflags=masque,
        )
        return p.stdout
    except Exception:
        return ""


def _identifiants():
    """Rassemble plusieurs identifiants stables de l'ordinateur."""
    resultats = []

    if platform.system() == "Windows":
        for ligne in _executer(["wmic", "csproduct", "get", "UUID"]).splitlines():
            ligne = ligne.strip().strip("\x00")
            if ligne and ligne.lower() != "uuid":
                resultats.append(ligne)
                break
        if not resultats:
            sortie = _executer(
                ["powershell", "-NoProfile", "-Command",
                 "(Get-CimInstance Win32_ComputerSystemProduct).UUID"])
            ligne = sortie.strip()
            if ligne and "Win32_ComputerSystemProduct" not in ligne:
                resultats.append(ligne)
    else:
        for chemin in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
            try:
                with open(chemin, encoding="utf-8") as f:
                    resultats.append(f.read().strip())
                    break
            except Exception:
                pass
        resultats.append(_executer(["cat", "/sys/class/dmi/id/product_uuid"]).strip())

    try:
        resultats.append(hex(uuid.getnode()))
    except Exception:
        pass
    try:
        resultats.append(platform.node())
    except Exception:
        pass

    return [r for r in resultats if r]


def id_machine():
    """Code d'installation (empreinte) de l'ordinateur actuel."""
    brut = "|".join(_identifiants()).encode("utf-8", "ignore")
    empreinte = hashlib.sha256(brut).hexdigest().upper()[:20]
    return formater(empreinte)


# ----------------------------------------------------------------------
# Vérification d'une licence (côté client)
# ----------------------------------------------------------------------
def verifier_licence(code_machine, licence_saisie):
    """Renvoie la date de fin de licence si la licence est valide pour ce
    code d'installation, sinon None."""
    brut = nettoyer(licence_saisie)
    if len(brut) <= 9 or brut[0] != VERSION:
        return None

    date_texte = brut[1:9]
    try:
        fin = _date_depuis_texte(date_texte)
    except ValueError:
        return None

    try:
        signature = _b32_decoder(brut[9:])
    except Exception:
        return None
    if len(signature) != 64:
        return None

    payload = f"{nettoyer(code_machine)}|{date_texte}".encode("utf-8")
    try:
        _obtenir_cle_publique().verify(signature, payload)
    except Exception:
        return None

    return fin


def licence_valide(code_machine, licence_saisie, aujourdhui=None):
    """Renvoie (valide: bool, date_fin: date|None)."""
    aujourdhui = aujourdhui or date.today()
    fin = verifier_licence(code_machine, licence_saisie)
    if fin is None:
        return False, None
    return fin >= aujourdhui, fin
