"""
views/dashboard.py
Tableau de bord : vue d'ensemble avec statistiques clés.
"""

import customtkinter as ctk
import theme
import icons


class VueTableauDeBord(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        self._construire()

    def _construire(self):
        conteneur = ctk.CTkScrollableFrame(self, fg_color="transparent")
        conteneur.pack(fill="both", expand=True, padx=30, pady=25)

        theme.en_tete(
            conteneur, "Tableau de bord",
            "Vue d'ensemble de l'activité de l'établissement.",
            padx=0, pady=(0, 20),
        )

        stats = self.db.statistiques_globales()

        cartes_frame = ctk.CTkFrame(conteneur, fg_color="transparent")
        cartes_frame.pack(fill="x", pady=(0, 25))
        for i in range(4):
            cartes_frame.grid_columnconfigure(i, weight=1)

        self._carte(cartes_frame, 0, "eleve", "Élèves inscrits", str(stats["nb_eleves"]), "#2563EB", "#DBEAFE")
        self._carte(cartes_frame, 1, "ecole", "Classes", str(stats["nb_classes"]), "#7C3AED", "#EDE9FE")
        self._carte(cartes_frame, 2, "croix", "Absents aujourd'hui", str(stats["nb_absents_jour"]), "#DC2626", "#FEE2E2")
        self._carte(cartes_frame, 3, "paiement", "Recettes totales", f"{stats['total_recettes']:,.0f}", "#059669", "#D1FAE5")

        # Section actions rapides
        ctk.CTkLabel(
            conteneur, text="Actions rapides",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE
        ).pack(anchor="w", pady=(10, 12))

        actions_frame = ctk.CTkFrame(conteneur, fg_color="transparent")
        actions_frame.pack(fill="x")

        actions = [
            ("+ Ajouter un élève", "eleves"),
            ("+ Saisir des notes", "notes"),
            ("+ Faire l'appel", "presences"),
            ("+ Enregistrer un paiement", "paiements"),
        ]
        for texte, cle in actions:
            ctk.CTkButton(
                actions_frame, text=texte, command=lambda c=cle: self.app.afficher_vue(c),
                **theme.style_bouton_principal()
            ).pack(side="left", padx=(0, 12))

    def _carte(self, parent, colonne, nom_icone, titre, valeur, couleur, teinte):
        carte = theme.CarteOmbre(parent)
        carte.grid(row=0, column=colonne, sticky="nswe", padx=8)
        corps = carte.carte

        ligne = ctk.CTkFrame(corps, fg_color="transparent")
        ligne.pack(fill="x", padx=16, pady=18)

        badge = ctk.CTkFrame(ligne, width=48, height=48, corner_radius=14, fg_color=teinte)
        badge.pack(side="left", fill="y")
        badge.pack_propagate(False)
        ctk.CTkLabel(
            badge, text="", image=icons.icone(nom_icone, 26, couleur)
        ).pack(expand=True)

        texte = ctk.CTkFrame(ligne, fg_color="transparent")
        texte.pack(side="left", padx=(14, 0), fill="both", expand=True)
        ctk.CTkLabel(
            texte, text=valeur, font=theme.POLICE_TITRE, text_color=theme.BLANC_CASSE
        ).pack(anchor="w")
        ctk.CTkLabel(
            texte, text=titre, font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE
        ).pack(anchor="w", pady=(2, 0))
