"""
generer_cle.py
OUTIL RESERVE AU FOURNISSEUR — interface graphique permettant de générer
la clé d'accès d'un client à partir de son code d'installation.
Ne jamais distribuer cet outil avec le logiciel.
"""

import customtkinter as ctk

import theme
import icons
import activation


class GenerateurCles(ctk.CTk):
    """Fenêtre du fournisseur pour créer les clés d'accès des clients."""

    def __init__(self):
        super().__init__()
        self.title("Générateur de clés d'accès — ECOLE +")
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)

        self._construire()
        self._centrer()
        self.entry_code.focus_set()
        self.bind("<Escape>", lambda _: self.destroy())

    # ------------------------------------------------------------------
    def _construire(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        carte = ctk.CTkFrame(
            self, fg_color=theme.NOIR_CASSE_2, corner_radius=16,
            border_width=1, border_color="#E5E7EB",
        )
        carte.grid(row=0, column=0, padx=24, pady=12, sticky="nsew")
        carte.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            carte, text="", image=icons.icone("cadenas", 32, theme.OR)
        ).grid(row=0, column=0, pady=(8, 4))
        ctk.CTkLabel(
            carte, text="ECOLE +", font=theme.POLICE_LOGO, text_color=theme.OR
        ).grid(row=1, column=0)
        ctk.CTkLabel(
            carte, text="Générateur de clés d'accès",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE,
        ).grid(row=2, column=0, pady=(6, 2))
        ctk.CTkLabel(
            carte,
            text=("Outil réservé au fournisseur.\n"
                  "Entrez le code d'installation communiqué par le client."),
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE,
            justify="center",
        ).grid(row=3, column=0, pady=(2, 8))

        ctk.CTkLabel(
            carte, text="Code d'installation du client",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).grid(row=4, column=0)

        style_code = theme.style_champ_texte()
        style_code["font"] = (theme._famille_police(), 15, "bold")
        style_code["justify"] = "center"
        self.entry_code = ctk.CTkEntry(
            carte, placeholder_text="Ex : ABCDE-FGHIJ-KLMNO-PQRST",
            **style_code
        )
        self.entry_code.grid(row=5, column=0, sticky="ew", padx=24, pady=(3, 5))
        self.entry_code.bind("<Return>", lambda _: self._generer())

        ctk.CTkLabel(
            carte, text="Durée de validité (en mois)",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).grid(row=6, column=0, pady=(2, 0))

        self.entry_mois = ctk.CTkEntry(
            carte, placeholder_text="12", width=90,
            justify="center",
            **theme.style_champ_texte()
        )
        self.entry_mois.insert(0, "12")
        self.entry_mois.grid(row=7, column=0, pady=(3, 5))
        self.entry_mois.bind("<Return>", lambda _: self._generer())

        ctk.CTkButton(
            carte, text="Générer la clé", command=self._generer,
            **theme.style_bouton_principal()
        ).grid(row=8, column=0, sticky="ew", padx=24, pady=(0, 0))

        self.label_erreur = ctk.CTkLabel(
            carte, text="", font=theme.POLICE_PETITE, text_color=theme.DANGER
        )
        self.label_erreur.grid(row=9, column=0, padx=24, pady=(0, 0))

        # Cadre résultat (masqué tant qu'aucune clé n'est générée)
        self.cadre_resultat = ctk.CTkFrame(
            carte, fg_color=theme.NOIR_CASSE, corner_radius=12,
            border_width=1, border_color=theme.OR_SOMBRE,
        )

        ctk.CTkLabel(
            self.cadre_resultat, text="Clé d'accès à envoyer au client :",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).pack(pady=(8, 2))

        self.label_cle = ctk.CTkLabel(
            self.cadre_resultat, text="",
            font=(theme._famille_police(), 14, "bold"),
            text_color=theme.OR,
        )
        self.label_cle.pack(pady=(0, 2))

        self.label_validite = ctk.CTkLabel(
            self.cadre_resultat, text="",
            font=theme.POLICE_TEXTE, text_color=theme.SUCCES,
        )
        self.label_validite.pack(pady=(0, 6))

        ctk.CTkButton(
            self.cadre_resultat, text="Copier la clé", command=self._copier_cle,
            **theme.style_bouton_secondaire()
        ).pack(pady=(0, 8))

    def _centrer(self):
        theme.centrer_fenetre(self, 440, 560)

    # ------------------------------------------------------------------
    def _nettoyer(self):
        return activation.nettoyer(self.entry_code.get())

    def _afficher_erreur(self, texte):
        self.label_erreur.configure(text=texte)
        self.after(3000, lambda: self.label_erreur.configure(text=""))

    def _generer(self):
        code = self._nettoyer()
        if not code:
            self._afficher_erreur("Veuillez saisir le code d'installation du client.")
            return
        if len(code) != 20:
            self._afficher_erreur("Code d'installation invalide (20 caractères attendus).")
            return

        try:
            mois = int(self.entry_mois.get())
            if mois < 1 or mois > 120:
                raise ValueError
        except ValueError:
            self._afficher_erreur("Durée invalide (1 à 120 mois).")
            return

        fin = activation.date_fin_licence(mois)
        self._cle = activation.cle_activation(code, fin)
        self._fin = fin
        self.label_cle.configure(text=activation.formater(self._cle))
        self.label_validite.configure(
            text=f"Valable jusqu'au {fin.strftime('%d/%m/%Y')}"
        )
        self.cadre_resultat.grid(row=10, column=0, sticky="ew", padx=40, pady=(16, 6))
        self._centrer()

    def _copier_cle(self):
        if not getattr(self, "_cle", None):
            return
        self.clipboard_clear()
        self.clipboard_append(activation.formater(self._cle))


def principal():
    theme.appliquer_theme()
    app = GenerateurCles()
    app.mainloop()


if __name__ == "__main__":
    principal()
