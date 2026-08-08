"""
auth.py
Fenêtres de sécurité de l'application (fenêtres enfants de la fenêtre
principale) :
- FenetreActivation       : clé d'accès du fournisseur (premier lancement
                            ou licence expirée) ;
- FenetreAuthentification : mot de passe de l'école, demandé à chaque
                            démarrage (création au premier accès) ;
- FenetreChangerMotDePasse : modification du mot de passe de l'école.
"""

import sys

import customtkinter as ctk

import theme
import icons
import activation


def _appliquer_transient(fenetre, maitre):
    # Sous Wayland/GNOME, une Toplevel marquée "transient" dont le parent
    # est masqué (withdraw) n'est jamais affichée à l'écran. La fenêtre
    # principale étant masquée pendant la sécurité, on ne pose l'attribut
    # transient que sous Windows, où ce comportement n'existe pas.
    if sys.platform == "win32":
        fenetre.transient(maitre)


class FenetreActivation(ctk.CTkToplevel):
    """Fenêtre de protection affichée au premier lancement ou en cas
    de licence expirée (fenêtre enfant de l'application)."""

    def __init__(self, maitre, db, code_installation, expiree=False,
                 callback_reussite=None, callback_echec=None):
        super().__init__(maitre)
        self.db = db
        self.code_installation = code_installation
        self.expiree = expiree
        self.reussie = False
        self._callback_reussite = callback_reussite
        self._callback_echec = callback_echec
        self._id_erreur = None

        self.title("Gestion Scolaire — Activation")
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)
        _appliquer_transient(self, maitre)
        self.grab_set()

        self._construire()
        self._centrer()
        self.entry_cle.focus_set()
        self.protocol("WM_DELETE_WINDOW", self._fermer)
        self.bind("<Escape>", lambda _: self._fermer())

    # ------------------------------------------------------------------
    def _construire(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        carte = ctk.CTkFrame(
            self, fg_color=theme.NOIR_CASSE_2, corner_radius=16,
            border_width=1, border_color="#E5E7EB",
        )
        carte.grid(row=0, column=0, padx=28, pady=20, sticky="nsew")
        carte.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            carte, text="", image=icons.icone("cadenas", 44, theme.OR)
        ).grid(row=0, column=0, pady=(16, 6))
        ctk.CTkLabel(
            carte, text="ECOLE +", font=theme.POLICE_LOGO, text_color=theme.OR
        ).grid(row=1, column=0)
        ctk.CTkLabel(
            carte, text="Gestion scolaire hors-ligne",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).grid(row=2, column=0, pady=(2, 12))

        if self.expiree:
            titre = "Licence expirée"
            sous_titre = (
                "Votre licence de 12 mois a expiré.\n"
                "Contactez votre fournisseur pour obtenir une nouvelle clé."
            )
        else:
            titre = "Activation requise"
            sous_titre = (
                "Ce logiciel est protégé par une clé d'accès.\n"
                "Communiquez le code ci-dessous à votre fournisseur ;\n"
                "il vous remettra la clé qui déverrouille l'application."
            )

        ctk.CTkLabel(
            carte, text=titre, font=theme.POLICE_SOUS_TITRE,
            text_color=theme.BLANC_CASSE,
        ).grid(row=3, column=0)
        ctk.CTkLabel(
            carte,
            text=sous_titre,
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE,
            justify="center",
        ).grid(row=4, column=0, pady=(4, 12))

        # Code d'installation de cet ordinateur
        ctk.CTkLabel(
            carte, text="Code d'installation (à envoyer au fournisseur)",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).grid(row=5, column=0)

        cadre_code = ctk.CTkFrame(carte, fg_color="transparent")
        cadre_code.grid(row=6, column=0, pady=(4, 10))

        self.entry_code = ctk.CTkEntry(
            cadre_code, width=230, justify="center",
            font=(theme._famille_police(), 15, "bold"),
            text_color=theme.BLANC_CASSE,
            fg_color=theme.NOIR_CASSE, border_color=theme.OR_SOMBRE,
            border_width=1, corner_radius=6,
        )
        self.entry_code.insert(0, self.code_installation)
        self.entry_code.configure(state="readonly")
        self.entry_code.pack(side="left")

        ctk.CTkButton(
            cadre_code, text="Copier", width=70,
            command=self._copier_code, **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(8, 0))

        self.label_copie = ctk.CTkLabel(
            carte, text="", font=theme.POLICE_PETITE,
            text_color=theme.SUCCES,
        )
        self.label_copie.grid(row=7, column=0, pady=(0, 6))

        self.entry_cle = ctk.CTkEntry(
            carte, placeholder_text="Clé d'accès fournie par le fournisseur",
            **theme.style_champ_texte()
        )
        self.entry_cle.grid(row=8, column=0, sticky="ew", padx=28, pady=(0, 10))
        self.entry_cle.bind("<Return>", self._activer)

        ctk.CTkButton(
            carte, text="Déverrouiller l'application", command=self._activer,
            **theme.style_bouton_principal()
        ).grid(row=9, column=0, sticky="ew", padx=28, pady=(0, 2))

        self.label_erreur = ctk.CTkLabel(
            carte, text="", font=theme.POLICE_PETITE, text_color=theme.DANGER
        )
        self.label_erreur.grid(row=10, column=0, padx=28, pady=(2, 0))

        contact = activation.texte_contact()
        if contact:
            separateur = ctk.CTkFrame(carte, height=1, fg_color="#E5E7EB")
            separateur.grid(row=11, column=0, sticky="ew", padx=28, pady=(10, 8))
            ctk.CTkLabel(
                carte, text="Pour obtenir ou renouveler votre clé :",
                font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
            ).grid(row=12, column=0)
            ctk.CTkLabel(
                carte, text=contact, font=theme.POLICE_PETITE,
                text_color=theme.BLANC_CASSE,
            ).grid(row=13, column=0, pady=(2, 12))

    def _centrer(self):
        theme.centrer_fenetre(self, 520, 540)

    # ------------------------------------------------------------------
    def _copier_code(self):
        self.clipboard_clear()
        self.clipboard_append(self.code_installation)
        self.label_copie.configure(text="Code copié, envoyez-le à votre fournisseur.")
        if getattr(self, "_id_copie", None):
            self.after_cancel(self._id_copie)
        self._id_copie = self.after(3000, self._effacer_copie)

    def _effacer_copie(self):
        self._id_copie = None
        self.label_copie.configure(text="")

    def _afficher_erreur(self, texte):
        if self._id_erreur:
            self.after_cancel(self._id_erreur)
        self.label_erreur.configure(text=texte)
        self._id_erreur = self.after(3000, self._effacer_erreur)

    def _effacer_erreur(self):
        self._id_erreur = None
        self.label_erreur.configure(text="")

    def _reussir(self):
        self._annuler_after()
        self.reussie = True
        if self._callback_reussite:
            self._callback_reussite()
        self.after(300, self.destroy)

    def _annuler_after(self):
        for attr in ("_id_erreur", "_id_copie"):
            identifiant = getattr(self, attr, None)
            if identifiant:
                try:
                    self.after_cancel(identifiant)
                except Exception:
                    pass
                setattr(self, attr, None)

    def _activer(self, _=None):
        cle = self.entry_cle.get()
        if not cle:
            self._afficher_erreur("Veuillez saisir votre clé d'accès.")
            return
        fin = activation.verifier_cle(self.code_installation, cle)
        if fin is not None:
            self.db.enregistrer_activation(self.code_installation, fin.isoformat())
            self._reussir()
        else:
            self._afficher_erreur("Clé incorrecte. Vérifiez-la avec votre fournisseur.")
            self.entry_cle.delete(0, "end")
            self.entry_cle.focus_set()

    def _fermer(self):
        self._annuler_after()
        self.reussie = False
        if self._callback_echec:
            self._callback_echec()
        self.destroy()


class FenetreAuthentification(ctk.CTkToplevel):
    """Écran de protection des données de l'école : création du mot de
    passe au premier accès, puis connexion obligatoire à chaque démarrage."""

    def __init__(self, maitre, db, callback_reussite=None, callback_echec=None):
        super().__init__(maitre)
        self.db = db
        self.reussie = False
        self._callback_reussite = callback_reussite
        self._callback_echec = callback_echec
        self._mode_creation = not db.mot_de_passe_est_defini()
        self._id_erreur = None

        self.title("Gestion Scolaire — Sécurité")
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)
        _appliquer_transient(self, maitre)
        self.grab_set()

        self._construire()
        self._centrer()

        self.entry_mot_de_passe.focus_set()
        self.protocol("WM_DELETE_WINDOW", self._fermer)
        self.bind("<Escape>", lambda _: self._fermer())

    # ------------------------------------------------------------------
    def _construire(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        carte = ctk.CTkFrame(
            self, fg_color=theme.NOIR_CASSE_2, corner_radius=16,
            border_width=1, border_color="#E5E7EB",
        )
        carte.grid(row=0, column=0, padx=36, pady=36)
        carte.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            carte, text="", image=icons.icone("cadenas", 56, theme.OR)
        ).grid(row=0, column=0, pady=(28, 8))
        ctk.CTkLabel(
            carte, text="ECOLE +", font=theme.POLICE_LOGO, text_color=theme.OR
        ).grid(row=1, column=0)
        ctk.CTkLabel(
            carte, text="Gestion scolaire hors-ligne",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).grid(row=2, column=0, pady=(2, 18))

        if self._mode_creation:
            titre, sous_titre = (
                "Créer un mot de passe",
                "Protégez vos données scolaires dès maintenant.",
            )
        else:
            titre, sous_titre = (
                "Connexion",
                "Entrez votre mot de passe pour accéder aux données.",
            )

        ctk.CTkLabel(
            carte, text=titre, font=theme.POLICE_SOUS_TITRE,
            text_color=theme.BLANC_CASSE,
        ).grid(row=3, column=0)
        ctk.CTkLabel(
            carte, text=sous_titre, font=theme.POLICE_PETITE,
            text_color=theme.GRIS_TEXTE,
        ).grid(row=4, column=0, pady=(2, 18))

        self.entry_mot_de_passe = ctk.CTkEntry(
            carte, placeholder_text="Mot de passe", show="●",
            **theme.style_champ_texte()
        )
        self.entry_mot_de_passe.grid(row=5, column=0, sticky="ew", padx=34, pady=(0, 10))
        self.entry_mot_de_passe.bind("<Return>", self._valider)

        self.entry_confirmation = None
        if self._mode_creation:
            self.entry_confirmation = ctk.CTkEntry(
                carte, placeholder_text="Confirmer le mot de passe", show="●",
                **theme.style_champ_texte()
            )
            self.entry_confirmation.grid(row=6, column=0, sticky="ew", padx=34, pady=(0, 10))
            self.entry_confirmation.bind("<Return>", self._valider)

        self.var_afficher = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            carte, text="Afficher le mot de passe", variable=self.var_afficher,
            command=self._basculer_affichage, font=theme.POLICE_PETITE,
            text_color=theme.GRIS_TEXTE, fg_color=theme.OR,
            hover_color=theme.OR_CLAIR, checkmark_color=theme.TEXTE_SIDEBAR,
        ).grid(row=7, column=0, pady=(0, 16))

        self.bouton = ctk.CTkButton(
            carte,
            text="Créer et continuer" if self._mode_creation else "Se connecter",
            command=self._valider, **theme.style_bouton_principal()
        )
        self.bouton.grid(row=8, column=0, sticky="ew", padx=34, pady=(0, 4))

        self.label_erreur = ctk.CTkLabel(
            carte, text="", font=theme.POLICE_PETITE, text_color=theme.DANGER
        )
        self.label_erreur.grid(row=9, column=0, padx=34, pady=(4, 0))

    def _centrer(self):
        theme.centrer_fenetre(self, 500, 480)

    # ------------------------------------------------------------------
    def _basculer_affichage(self):
        afficher = "" if self.var_afficher.get() else "●"
        self.entry_mot_de_passe.configure(show=afficher)
        if self.entry_confirmation:
            self.entry_confirmation.configure(show=afficher)

    def _afficher_erreur(self, texte):
        if self._id_erreur:
            self.after_cancel(self._id_erreur)
        self.label_erreur.configure(text=texte)
        self._id_erreur = self.after(3000, self._effacer_erreur)

    def _effacer_erreur(self):
        self._id_erreur = None
        self.label_erreur.configure(text="")

    def _annuler_after(self):
        if self._id_erreur:
            try:
                self.after_cancel(self._id_erreur)
            except Exception:
                pass
            self._id_erreur = None

    def _reussir(self):
        self._annuler_after()
        self.reussie = True
        if self._callback_reussite:
            self._callback_reussite()
        self.after(300, self.destroy)

    def _valider(self, _=None):
        mot_de_passe = self.entry_mot_de_passe.get()

        if self._mode_creation:
            if len(mot_de_passe) < 4:
                self._afficher_erreur("Le mot de passe doit contenir au moins 4 caractères.")
                return
            if mot_de_passe != self.entry_confirmation.get():
                self._afficher_erreur("Les deux mots de passe ne correspondent pas.")
                return
            self.db.definir_mot_de_passe(mot_de_passe)
            self._reussir()
        else:
            if self.db.verifier_mot_de_passe(mot_de_passe):
                self._reussir()
            else:
                self._afficher_erreur("Mot de passe incorrect. Réessayez.")
                self.entry_mot_de_passe.delete(0, "end")
                self.entry_mot_de_passe.focus_set()

    def _fermer(self):
        self._annuler_after()
        self.reussie = False
        if self._callback_echec:
            self._callback_echec()
        self.destroy()


class FenetreChangerMotDePasse(ctk.CTkToplevel):
    """Modale pour modifier le mot de passe (ancien requis)."""

    def __init__(self, maitre, db):
        super().__init__(maitre)
        self.db = db
        self.title("Changer le mot de passe")
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)
        self.transient(maitre)
        self.grab_set()

        self._construire()
        self._centrer()
        self.entry_ancien.focus_set()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.bind("<Escape>", lambda _: self.destroy())

    def _construire(self):
        conteneur = ctk.CTkFrame(self, fg_color="transparent")
        conteneur.pack(padx=30, pady=25)

        ctk.CTkLabel(
            conteneur, text="Changer le mot de passe",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            conteneur, text="Saisissez votre ancien mot de passe puis le nouveau.",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).pack(anchor="w", pady=(2, 16))

        self.entry_ancien = ctk.CTkEntry(
            conteneur, placeholder_text="Ancien mot de passe", show="●",
            **theme.style_champ_texte()
        )
        self.entry_ancien.pack(fill="x", pady=(0, 10))
        self.entry_ancien.bind("<Return>", lambda _: self.entry_nouveau.focus_set())

        self.entry_nouveau = ctk.CTkEntry(
            conteneur, placeholder_text="Nouveau mot de passe", show="●",
            **theme.style_champ_texte()
        )
        self.entry_nouveau.pack(fill="x", pady=(0, 10))
        self.entry_nouveau.bind("<Return>", lambda _: self.entry_confirmation.focus_set())

        self.entry_confirmation = ctk.CTkEntry(
            conteneur, placeholder_text="Confirmer le nouveau mot de passe", show="●",
            **theme.style_champ_texte()
        )
        self.entry_confirmation.pack(fill="x", pady=(0, 16))
        self.entry_confirmation.bind("<Return>", lambda _: self._valider())

        ctk.CTkButton(
            conteneur, text="Enregistrer", command=self._valider,
            **theme.style_bouton_principal()
        ).pack(fill="x")

        self.label_erreur = ctk.CTkLabel(
            conteneur, text="", font=theme.POLICE_PETITE, text_color=theme.DANGER
        )
        self.label_erreur.pack(anchor="w", pady=(8, 0))

    def _centrer(self):
        theme.centrer_fenetre(self, 380, 300)

    def _afficher_erreur(self, texte):
        self.label_erreur.configure(text=texte)

    def _valider(self):
        ancien = self.entry_ancien.get()
        nouveau = self.entry_nouveau.get()
        confirmation = self.entry_confirmation.get()

        if not self.db.verifier_mot_de_passe(ancien):
            self._afficher_erreur("L'ancien mot de passe est incorrect.")
            return
        if len(nouveau) < 4:
            self._afficher_erreur("Le nouveau mot de passe doit contenir au moins 4 caractères.")
            return
        if nouveau != confirmation:
            self._afficher_erreur("Les deux mots de passe ne correspondent pas.")
            return

        self.db.definir_mot_de_passe(nouveau)
        self.after(300, self.destroy)
