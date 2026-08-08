"""
main.py
Point d'entrée de l'application de gestion scolaire.
Lance la fenêtre principale avec la barre latérale de navigation.
"""

import customtkinter as ctk
from datetime import date

import theme
import icons
import activation
import dialogs
from database import Database
from auth import FenetreActivation, FenetreAuthentification, FenetreChangerMotDePasse
from parametres import FenetreParametres

from views.dashboard import VueTableauDeBord
from views.eleves import VueEleves
from views.notes import VueNotes
from views.presences import VuePresences
from views.paiements import VuePaiements
from views.emploi_temps import VueEmploiDuTemps
from views.classes_matieres import VueClassesMatieres


class Application(ctk.CTk):
    def __init__(self):
        super().__init__()

        theme.appliquer_theme()
        self.db = Database()
        self.reussie = False

        # L'interface est construite puis masquée tant que la sécurité
        # (activation + mot de passe) n'a pas abouti.
        self.withdraw()

        self.title("Gestion Scolaire")
        # La fenêtre principale s'adapte à l'écran (petit écran : rien ne
        # dépasse, pas de barre latérale ni de pied coupé).
        largeur = min(1100, self.winfo_screenwidth() - 60)
        hauteur = min(620, self.winfo_screenheight() - 130)
        self.geometry(f"{largeur}x{hauteur}")
        self.minsize(min(900, largeur), min(560, hauteur))
        self.resizable(True, True)
        self.configure(fg_color=theme.NOIR_CASSE)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._construire_barre_laterale()
        self._construire_zone_contenu()

        self.vues = {}
        self.afficher_vue("dashboard")

        self._demarrer_securite()

    # ------------------------------------------------------------------
    def _demarrer_securite(self):
        code_installation = activation.id_machine()
        if not self.db.activation_valide(code_installation):
            expiree = self.db.activation_info(code_installation) is not None
            FenetreActivation(
                self, self.db, code_installation, expiree=expiree,
                callback_reussite=self._demarrer_authentification,
                callback_echec=self._quitter,
            )
        else:
            self._demarrer_authentification()

    def _demarrer_authentification(self):
        FenetreAuthentification(
            self, self.db,
            callback_reussite=self._ouvrir,
            callback_echec=self._quitter,
        )

    def _ouvrir(self):
        self.reussie = True
        self.deiconify()

    def _quitter(self):
        self.destroy()

    # ------------------------------------------------------------------
    def _construire_barre_laterale(self):
        barre = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=theme.BLEU_FONCE)
        barre.grid(row=0, column=0, sticky="nswe")
        barre.grid_propagate(False)

        # En-tête / logo texte
        entete = ctk.CTkFrame(barre, fg_color="transparent")
        entete.pack(fill="x", pady=(12, 8), padx=20)

        ctk.CTkLabel(
            entete, text="", image=icons.icone("diplome", 40, theme.TEXTE_SIDEBAR)
        ).pack()
        ctk.CTkLabel(
            entete, text=self.db.obtenir_ecole(), font=theme.POLICE_LOGO, text_color=theme.TEXTE_SIDEBAR
        ).pack(pady=(2, 0))
        ctk.CTkLabel(
            entete, text="Gestion scolaire hors-ligne",
            font=theme.POLICE_PETITE, text_color="#CBD5E1"
        ).pack()

        separateur = ctk.CTkFrame(barre, height=1, fg_color="#3B82F6")
        separateur.pack(fill="x", padx=20, pady=(0, 8))

        boutons = [
            ("maison", " Tableau de bord", "dashboard"),
            ("eleve", " Élèves", "eleves"),
            ("notes", " Notes", "notes"),
            ("calendrier", " Présences", "presences"),
            ("paiement", " Paiements", "paiements"),
            ("horloge", " Emploi du temps", "emploi_temps"),
            ("ecole", " Classes & Matières", "classes_matieres"),
        ]

        self.boutons_nav = {}
        for nom_icone, texte, cle in boutons:
            btn = ctk.CTkButton(
                barre, text=texte, image=icons.icone(nom_icone, 20, theme.TEXTE_SIDEBAR),
                compound="left", anchor="w",
                fg_color="transparent", hover_color=theme.BLEU_FONCE_2,
                text_color=theme.TEXTE_SIDEBAR, font=theme.POLICE_TEXTE,
                corner_radius=10, height=34, cursor="hand2",
                command=lambda c=cle: self.afficher_vue(c),
            )
            btn.pack(fill="x", padx=14, pady=2)
            self.boutons_nav[cle] = btn

        # Pied de barre
        pied = ctk.CTkFrame(barre, fg_color="transparent")
        pied.pack(side="bottom", fill="x", pady=(0, 6), padx=14)

        ctk.CTkButton(
            pied, text=" Paramètres",
            image=icons.icone("parametres", 16, theme.TEXTE_SIDEBAR),
            compound="left", anchor="w", height=30,
            fg_color="transparent", hover_color=theme.BLEU_FONCE_2,
            text_color=theme.TEXTE_SIDEBAR, font=theme.POLICE_PETITE,
            corner_radius=8, cursor="hand2",
            command=self._ouvrir_parametres,
        ).pack(fill="x", pady=(0, 3))

        ctk.CTkButton(
            pied, text=" Changer le mot de passe",
            image=icons.icone("cadenas", 16, theme.TEXTE_SIDEBAR),
            compound="left", anchor="w", height=30,
            fg_color="transparent", hover_color=theme.BLEU_FONCE_2,
            text_color=theme.TEXTE_SIDEBAR, font=theme.POLICE_PETITE,
            corner_radius=8, cursor="hand2",
            command=self._changer_mot_de_passe,
        ).pack(fill="x", pady=(0, 3))

        ctk.CTkButton(
            pied, text=" Contact support",
            image=icons.icone("email", 16, theme.TEXTE_SIDEBAR),
            compound="left", anchor="w", height=30,
            fg_color="transparent", hover_color=theme.BLEU_FONCE_2,
            text_color=theme.TEXTE_SIDEBAR, font=theme.POLICE_PETITE,
            corner_radius=8, cursor="hand2",
            command=self._afficher_contact,
        ).pack(fill="x", pady=(0, 4))

        info = self.db.activation_info(activation.id_machine())
        if info:
            try:
                fin = date.fromisoformat(info["fin"])
                texte_validite = f"Licence valable\njusqu'au {fin.strftime('%d/%m/%Y')}"
            except ValueError:
                texte_validite = "Données stockées localement\nsur cet ordinateur"
        else:
            texte_validite = "Données stockées localement\nsur cet ordinateur"

        ctk.CTkLabel(
            pied, text=texte_validite,
            font=theme.POLICE_PETITE, text_color="#CBD5E1", justify="center"
        ).pack()

    def _changer_mot_de_passe(self):
        FenetreChangerMotDePasse(self, self.db)

    def _ouvrir_parametres(self):
        FenetreParametres(self, self.db)

    def _afficher_contact(self):
        texte = "Aucune coordonnée de contact renseignée."
        try:
            texte = activation.texte_contact() or texte
            dialogs.informer("Contact du fournisseur", texte, maitre=self)
        except Exception:
            dialogs._log_erreur()
            try:
                import tkinter.messagebox
                tkinter.messagebox.showinfo("Contact du fournisseur", texte)
            except Exception:
                pass

    def _construire_zone_contenu(self):
        self.zone_contenu = ctk.CTkFrame(self, fg_color=theme.NOIR_CASSE, corner_radius=0)
        self.zone_contenu.grid(row=0, column=1, sticky="nswe")
        self.zone_contenu.grid_columnconfigure(0, weight=1)
        self.zone_contenu.grid_rowconfigure(0, weight=1)

    # ------------------------------------------------------------------
    def afficher_vue(self, cle):
        for c, btn in self.boutons_nav.items():
            btn.configure(fg_color="#3B82F6" if c == cle else "transparent")

        for widget in self.zone_contenu.winfo_children():
            widget.destroy()

        classes_vues = {
            "dashboard": VueTableauDeBord,
            "eleves": VueEleves,
            "notes": VueNotes,
            "presences": VuePresences,
            "paiements": VuePaiements,
            "emploi_temps": VueEmploiDuTemps,
            "classes_matieres": VueClassesMatieres,
        }
        classe_vue = classes_vues.get(cle)
        if classe_vue:
            vue = classe_vue(self.zone_contenu, self.db, self)
            vue.grid(row=0, column=0, sticky="nswe")


def lancer_application():
    try:
        theme.appliquer_theme()

        # La sécurité (activation + mot de passe) démarre dans
        # Application.__init__ via des callbacks ; l'application se ferme
        # d'elle-même si l'utilisateur abandonne.
        app = Application()
        app.mainloop()
    except Exception as e:
        dialogs.erreur("Erreur critique", str(e))
        raise


if __name__ == "__main__":
    lancer_application()
