"""
sequence_demarrage.py
Exemple d'integration de la licence au demarrage d'une application,
sans appels bloquants (callbacks), comme le fait ce projet.

Adaptez les noms (FenetreActivation, Application, Database) a votre code.
"""

from datetime import date

import licence


# ----------------------------------------------------------------------
# Persistance : ici dans SQLite (meme principe que la table `config`).
# ----------------------------------------------------------------------
def _lire_licence_stockee(db):
    """Renvoie la licence enregistree sur ce PC (ou None)."""
    return db.config("licence_saisie")  # adaptez a votre couche donnees


def _stocker_licence(db, licence_saisie):
    db.definir_config("licence_saisie", licence_saisie)  # adaptez


def _revoquer_licence(db):
    db.definir_config("licence_saisie", "")  # adaptez


# ----------------------------------------------------------------------
# Sequence de demarrage (a appeler apres construction de la fenetre
# principale, fenetre masquee au besoin).
# ----------------------------------------------------------------------
def demarrer_securite(app, db):
    """Enchaîne : licence -> application. Utilise des callbacks."""
    code = licence.id_machine()
    licence_stockee = _lire_licence_stockee(db)
    valide, fin = licence.licence_valide(code, licence_stockee or "")

    if valide:
        _ouvrir_application(app)
    else:
        FenetreActivation(  # a definir dans votre projet (CTkToplevel)
            app, db, code,
            callback_reussite=_ouvrir_application,   # appelle (app)
            callback_echec=app.destroy,
        )


def _ouvrir_application(app):
    app.deiconify()  # ou app.mainloop() selon votre architecture


# ----------------------------------------------------------------------
# Fenetre d'activation : exemple de squelette (sans UI concrete).
# ----------------------------------------------------------------------
class FenetreActivation:
    """Squelette : fenêtre enfant qui affiche le code d'installation,
    demande la licence, puis appelle callback_reussite / callback_echec."""

    def __init__(self, maitre, db, code_installation,
                 callback_reussite=None, callback_echec=None):
        self.db = db
        self.code_installation = code_installation
        self.callback_reussite = callback_reussite
        self.callback_echec = callback_echec
        # ... construire la fenêtre (CTkToplevel), afficher code_installation ...

    def _valider(self, licence_saisie):
        """A appeler quand l'utilisateur valide la licence saisie."""
        valide, fin = licence.licence_valide(self.code_installation, licence_saisie)
        if valide:
            _stocker_licence(self.db, licence_saisie)
            self.callback_reussite()
        else:
            self._afficher_erreur("Licence incorrecte ou expirée.")


# ----------------------------------------------------------------------
# Exemple texte minimal (sans interface) pour tester le flux :
#   python sequence_demarrage.py
# ----------------------------------------------------------------------
def _exemple_console():
    code = licence.id_machine()
    print("Code d'installation de CE PC :", licence.formater(code))
    print("1) Fournisseur :", "python licence_outils.py --generer",
          "(une seule fois, puis coller cle_publique.pem dans licence.py)")
    print("2) Fournisseur :",
          f"python licence_outils.py --licence {licence.formater(code)} --mois 12")
    saisie = input("Collez la licence ici : ").strip()
    valide, fin = licence.licence_valide(code, saisie)
    if valide:
        print(f"[OK] Licence valide jusqu'au {fin.strftime('%d/%m/%Y')}.")
    else:
        print("[X] Licence invalide ou expirée.")


if __name__ == "__main__":
    _exemple_console()
