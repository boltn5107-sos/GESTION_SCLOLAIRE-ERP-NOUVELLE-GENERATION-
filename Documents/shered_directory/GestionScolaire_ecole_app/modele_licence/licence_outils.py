"""
licence_outils.py
OUTIL RESERVE AU FOURNISSEUR — generation des paires de cles et des
licences. Contient/charge la CLE PRIVEE : ne JAMAIS distribuer ce
fichier avec l'application.

Usage :
  # 1) Generer la paire de cles (a faire UNE seule fois) :
  python licence_outils.py --generer

  # 2) Generer une licence pour un client (12 mois par defaut) :
  python licence_outils.py --licence ABCDE-FGHIJ-KLMNO-PQRST --mois 12

  # 3) Verification de bout en bout (ne modifie rien) :
  python licence_outils.py --verifier <CODE> "V20260731...."
  python licence_outils.py --autotest

Dependance :  pip install cryptography
"""

import argparse
import calendar
import os
import sys
from datetime import date

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except ImportError:
    raise SystemExit(
        "Module 'cryptography' manquant.\nInstallez-le :  pip install cryptography"
    )

import licence  # réutilise nettoyer/formater/base32

FICHIER_PRIVEE = "cle_privee.pem"
FICHIER_PUBLIQUE = "cle_publique.pem"


def _chemin_publique(chemin_privee):
    """Clé publique écrite à côté de la clé privée (dossier sécurisé)."""
    dossier = os.path.dirname(os.path.abspath(chemin_privee))
    return os.path.join(dossier, "cle_publique.pem")


# ----------------------------------------------------------------------
def generer_paire(chemin_privee=FICHIER_PRIVEE, chemin_publique=FICHIER_PUBLIQUE,
                  forcer=False):
    """Cree la paire de cles Ed25519. A executer UNE seule fois.

    Refuse d'ecraser une paire existante (toutes les licences deja
    distribuees deviendraient invalides). Passez forcer=True pour
    reinitialiser (uniquement si aucune licence n'est en circulation).
    """
    if os.path.exists(chemin_privee) and not forcer:
        raise SystemExit(
            f"ERREUR : {chemin_privee} existe deja.\n"
            "Ne regenerez PAS la paire : les licences deja distribuees\n"
            "deviendraient invalides. Si vous etes SUR de vouloir\n"
            "reinitialiser, ajoutez --forcer."
        )

    privee = Ed25519PrivateKey.generate()

    pem_privee = privee.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pem_publique = privee.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    with open(chemin_privee, "wb") as f:
        f.write(pem_privee)
    with open(chemin_publique, "wb") as f:
        f.write(pem_publique)

    print(f"[OK] Cle privee  : {chemin_privee}   (A GARDER SECRETE)")
    print(f"[OK] Cle publique: {chemin_publique}")
    print()
    print("ETAPE SUIVANTE : collez le contenu de", chemin_publique,
          "dans PUBLIC_KEY_PEM de licence.py.")
    print()
    print("SECURITE : conservez", chemin_privee, "hors de portee "
          "(USB chiffré, coffre). Quiconque possede la cle privee peut",
          "generer des licences.")


def _charger_cle_privee(chemin_privee=FICHIER_PRIVEE):
    with open(chemin_privee, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)


def date_fin_licence(mois=12, reference=None):
    """Date de fin = 'reference' + 'mois' mois (mois-a-mois)."""
    reference = reference or date.today()
    total = reference.month - 1 + mois
    annee = reference.year + total // 12
    mois_cible = total % 12 + 1
    jour = min(reference.day, calendar.monthrange(annee, mois_cible)[1])
    return date(annee, mois_cible, jour)


def generer_licence(cle_privee, code_machine, fin):
    """Licence signee pour un code d'installation, valable jusqu'a 'fin'."""
    date_texte = fin.strftime("%Y%m%d")
    payload = f"{licence.nettoyer(code_machine)}|{date_texte}".encode("utf-8")
    signature = cle_privee.sign(payload)
    return licence.VERSION + date_texte + licence._b32_encoder(signature)


def verifier_localement(code_machine, licence_saisie, cle_privee=None):
    """Verifie une licence (utilise la cle publique derivee de la privee
    ou, si fournie, une cle privee : equivalent a licence.verifier_licence)."""
    if cle_privee is None:
        cle_privee = _charger_cle_privee()
    publique = cle_privee.public_key()
    brut = licence.nettoyer(licence_saisie)
    if len(brut) <= 9 or brut[0] != licence.VERSION:
        return False
    date_texte = brut[1:9]
    try:
        signature = licence._b32_decoder(brut[9:])
    except Exception:
        return False
    payload = f"{licence.nettoyer(code_machine)}|{date_texte}".encode("utf-8")
    try:
        publique.verify(signature, payload)
        return True
    except Exception:
        return False


# ----------------------------------------------------------------------
def _autotest():
    """Test de bout en bout en memoire (ne cree aucun fichier)."""
    from datetime import timedelta
    privee = Ed25519PrivateKey.generate()
    machine = "AAAAA-BBBBB-CCCCC-DDDDD"
    fin = date_fin_licence(12) + timedelta(days=1)
    code = generer_licence(privee, machine, fin)
    assert verifier_localement(machine, code, cle_privee=privee), "verif echouee"
    assert not verifier_localement("XXXXX-YYYYY-ZZZZZ-11111", code,
                                   cle_privee=privee), "mauvais PC accepte"
    print(f"[OK] AUTOTEST reussi — licence d'exemple :")
    print("     ", licence.formater(code))
    print("     expire le", fin.strftime("%d/%m/%Y"))


def _main():
    ap = argparse.ArgumentParser(description="Outils de licence fournisseur")
    ap.add_argument("--generer", action="store_true",
                    help="generer la paire de cles (une seule fois)")
    ap.add_argument("--forcer", action="store_true",
                    help="ecraser une paire existante (danger)")
    ap.add_argument("--licence", metavar="CODE_MACHINE",
                    help="generer une licence pour ce code d'installation")
    ap.add_argument("--mois", type=int, default=12,
                    help="duree en mois (defaut 12)")
    ap.add_argument("--fin", metavar="AAAA-MM-JJ",
                    help="date de fin exacte au lieu de --mois")
    ap.add_argument("--verifier", nargs=2, metavar=("CODE", "LICENCE"),
                    help="verifier une licence")
    ap.add_argument("--autotest", action="store_true",
                    help="test de bout en bout (sans fichiers)")
    ap.add_argument("--cle-privee", metavar="CHEMIN", default=FICHIER_PRIVEE,
                    help=f"chemin de la cle privee (defaut: {FICHIER_PRIVEE})")
    ap.add_argument("--cle-publique", metavar="CHEMIN", default=None,
                    help="chemin de sortie de la cle publique (--generer)")
    args = ap.parse_args()

    if args.generer:
        chemin_publique = args.cle_publique or _chemin_publique(args.cle_privee)
        generer_paire(args.cle_privee, chemin_publique, forcer=args.forcer)
    elif args.autotest:
        _autotest()
    elif args.verifier:
        code, licence_texte = args.verifier
        try:
            cle_privee = _charger_cle_privee(args.cle_privee)
        except FileNotFoundError:
            print(f"ERREUR : cle privee introuvable : {args.cle_privee}")
            sys.exit(1)
        ok = verifier_localement(code, licence_texte, cle_privee=cle_privee)
        print("Licence VALIDE." if ok else "Licence INVALIDE.")
        sys.exit(0 if ok else 1)
    elif args.licence:
        code = licence.nettoyer(args.licence)
        if len(code) != 20:
            print("ERREUR : code d'installation invalide (20 caracteres attendus).")
            sys.exit(1)
        fin = (date.fromisoformat(args.fin) if args.fin
               else date_fin_licence(args.mois))
        try:
            cle_privee = _charger_cle_privee(args.cle_privee)
        except FileNotFoundError:
            print(f"ERREUR : cle privee introuvable : {args.cle_privee}")
            sys.exit(1)
        code_licence = generer_licence(cle_privee, code, fin)
        print("Code d'installation :", licence.formater(code))
        print("Validite            : jusqu'au", fin.strftime("%d/%m/%Y"))
        print("LICENCE A ENVOYER AU CLIENT :")
        print(licence.formater(code_licence))
    else:
        ap.print_help()


if __name__ == "__main__":
    _main()
