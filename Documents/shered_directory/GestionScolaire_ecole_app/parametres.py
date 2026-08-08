"""
parametres.py
Fenêtre modale des paramètres : nom de l'établissement et mot de passe.
"""

import customtkinter as ctk
import theme
from auth import FenetreChangerMotDePasse


class FenetreParametres(ctk.CTkToplevel):
    """Réglages de l'application (nom de l'école, mot de passe)."""

    def __init__(self, maitre, db):
        super().__init__(maitre)
        self.db = db
        self.title("Paramètres")
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)
        self.transient(maitre)
        self.grab_set()

        self._construire()
        self._centrer()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.bind("<Escape>", lambda _: self.destroy())

    def _construire(self):
        conteneur = ctk.CTkFrame(self, fg_color="transparent")
        conteneur.pack(padx=30, pady=25)

        ctk.CTkLabel(
            conteneur, text="Paramètres",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            conteneur, text="Personnalisez l'application.",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).pack(anchor="w", pady=(2, 16))

        ctk.CTkLabel(
            conteneur, text="Nom de l'établissement",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).pack(anchor="w", pady=(0, 4))
        self.entry_nom_ecole = ctk.CTkEntry(
            conteneur, placeholder_text="Ex. : École Les Palmiers",
            **theme.style_champ_texte()
        )
        self.entry_nom_ecole.insert(0, self.db.obtenir_ecole())
        self.entry_nom_ecole.pack(fill="x", pady=(0, 14))
        self.entry_nom_ecole.bind("<Return>", lambda _: self._enregistrer())

        self.label_message = ctk.CTkLabel(
            conteneur, text="", font=theme.POLICE_PETITE, text_color=theme.SUCCES
        )
        self.label_message.pack(anchor="w", pady=(0, 14))

        ctk.CTkButton(
            conteneur, text="Enregistrer", command=self._enregistrer,
            **theme.style_bouton_principal()
        ).pack(fill="x", pady=(0, 8))

        ctk.CTkButton(
            conteneur, text="Changer le mot de passe",
            command=self._changer_mot_de_passe, **theme.style_bouton_secondaire()
        ).pack(fill="x")

    def _centrer(self):
        theme.centrer_fenetre(self, 400, 300)

    def _enregistrer(self):
        nom = self.entry_nom_ecole.get().strip()
        if not nom:
            nom = "ECOLE +"
        self.db.definir_ecole(nom)
        self.label_message.configure(text="Nom de l'établissement enregistré.")

    def _changer_mot_de_passe(self):
        FenetreChangerMotDePasse(self, self.db)
