"""
views/classes_matieres.py
Gestion des classes et des matières (référentiels de base).
"""

import customtkinter as ctk
from tkinter import ttk
import theme
import dialogs
from views.eleves import styliser_treeview


class VueClassesMatieres(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self._construire()

    def _construire(self):
        theme.en_tete(
            self, "Classes & Matières",
            "Organisation des classes et des matières enseignées.",
        )

        conteneur = ctk.CTkFrame(self, fg_color="transparent")
        conteneur.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        conteneur.grid_columnconfigure(0, weight=1)
        conteneur.grid_columnconfigure(1, weight=1)
        conteneur.grid_rowconfigure(0, weight=1)

        self._bloc_classes(conteneur)
        self._bloc_matieres(conteneur)
        self._bloc_frais(conteneur)

    # ------------------------------------------------------------------
    def _bloc_frais(self, parent):
        cadre = theme.CarteOmbre(parent)
        cadre.grid(row=1, column=0, columnspan=2, sticky="nswe", pady=(12, 0))
        cadre = cadre.carte

        ctk.CTkLabel(cadre, text="Frais de scolarité par classe", font=theme.POLICE_SOUS_TITRE,
                     text_color=theme.BLANC_CASSE).pack(anchor="w", padx=15, pady=(15, 8))

        ligne = ctk.CTkFrame(cadre, fg_color="transparent")
        ligne.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkLabel(ligne, text="Classe :", font=theme.POLICE_TEXTE,
                     text_color=theme.BLANC_CASSE).pack(side="left", padx=(0, 8))
        noms_classes = [c["nom"] for c in self.db.lister_classes()]
        self.combo_frais_classe = ctk.CTkComboBox(
            ligne, values=noms_classes or ["Aucune classe créée"], width=180,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
            command=lambda v: self._afficher_frais_classe(),
        )
        if noms_classes:
            self.combo_frais_classe.set(noms_classes[0])
        self.combo_frais_classe.pack(side="left", padx=(0, 15))

        self.champ_montant_frais = ctk.CTkEntry(
            ligne, placeholder_text="Montant (FCFA)", width=150, **theme.style_champ_texte()
        )
        self.champ_montant_frais.pack(side="left", padx=(0, 15))

        ctk.CTkButton(
            ligne, text="Enregistrer le montant", width=180, command=self._enregistrer_frais,
            **theme.style_bouton_principal()
        ).pack(side="left")

        self.label_frais_actuel = ctk.CTkLabel(
            ligne, text="", font=theme.POLICE_TEXTE, text_color=theme.OR
        )
        self.label_frais_actuel.pack(side="left", padx=(15, 0))

        self._afficher_frais_classe()

    def _classe_frais_id(self):
        nom = self.combo_frais_classe.get()
        for c in self.db.lister_classes():
            if c["nom"] == nom:
                return c["id"]
        return None

    def _afficher_frais_classe(self):
        if not hasattr(self, "label_frais_actuel"):
            return
        classe_id = self._classe_frais_id()
        montant = self.db.frais_classe(classe_id) if classe_id else 0
        self.label_frais_actuel.configure(
            text=f"Montant actuel : {montant:,.0f}" if montant else "Aucun montant défini"
        )

    def _enregistrer_frais(self):
        classe_id = self._classe_frais_id()
        if not classe_id:
            dialogs.avertir("Classe manquante", "Créez d'abord une classe.")
            return
        try:
            montant = float(self.champ_montant_frais.get().replace(",", "."))
        except ValueError:
            dialogs.avertir("Montant invalide", "Veuillez entrer un montant numérique.")
            return
        self.db.definir_frais_classe(classe_id, montant)
        self.champ_montant_frais.delete(0, "end")
        self._afficher_frais_classe()
        dialogs.informer("Enregistré", "Le montant des frais a été enregistré.")

    # ------------------------------------------------------------------
    def _bloc_classes(self, parent):
        self.classe_en_edition = None
        cadre = theme.CarteOmbre(parent)
        cadre.grid(row=0, column=0, sticky="nswe", padx=(0, 12))
        cadre = cadre.carte

        ctk.CTkLabel(cadre, text="Classes", font=theme.POLICE_SOUS_TITRE,
                     text_color=theme.BLANC_CASSE).pack(anchor="w", padx=15, pady=(15, 8))

        ligne_ajout = ctk.CTkFrame(cadre, fg_color="transparent")
        ligne_ajout.pack(fill="x", padx=15, pady=(0, 10))
        self.champ_nom_classe = ctk.CTkEntry(
            ligne_ajout, placeholder_text="Nom de la classe (ex: CM2)",
            **theme.style_champ_texte()
        )
        self.champ_nom_classe.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.champ_annee_classe = ctk.CTkEntry(
            ligne_ajout, placeholder_text="Année scolaire", width=110,
            **theme.style_champ_texte()
        )
        self.champ_annee_classe.pack(side="left", padx=(0, 8))
        self.bouton_ajouter_classe = ctk.CTkButton(
            ligne_ajout, text="Ajouter", width=90, command=self._ajouter_classe,
            **theme.style_bouton_principal()
        )
        self.bouton_ajouter_classe.pack(side="left", padx=(0, 6))
        self.bouton_annuler_classe = ctk.CTkButton(
            ligne_ajout, text="Annuler", width=80, command=self._annuler_edition_classe,
            **theme.style_bouton_secondaire()
        )

        self.table_classes = ttk.Treeview(
            cadre, columns=("nom", "annee"), show="headings",
            style="Perso.Treeview", height=10
        )
        self.table_classes.heading("nom", text="Classe")
        self.table_classes.heading("annee", text="Année scolaire")
        self.table_classes.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.table_classes.bind("<Double-1>", lambda e: self._modifier_classe())

        boutons = ctk.CTkFrame(cadre, fg_color="transparent")
        boutons.pack(fill="x", padx=15, pady=(0, 15))
        ctk.CTkButton(
            boutons, text="Modifier la sélection", command=self._modifier_classe,
            **theme.style_bouton_secondaire()
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(
            boutons, text="Supprimer", command=self._supprimer_classe,
            **theme.style_bouton_danger()
        ).pack(side="left", fill="x", expand=True)

        self._rafraichir_classes()

    def _modifier_classe(self):
        selection = self.table_classes.selection()
        if not selection:
            if self.classe_en_edition:
                self._annuler_edition_classe()
            return
        classe_id = int(selection[0])
        for c in self.db.lister_classes():
            if c["id"] == classe_id:
                self.champ_nom_classe.delete(0, "end")
                self.champ_nom_classe.insert(0, c["nom"])
                self.champ_annee_classe.delete(0, "end")
                self.champ_annee_classe.insert(0, c["annee_scolaire"] or "")
        self.classe_en_edition = classe_id
        self.bouton_ajouter_classe.configure(text="Enregistrer")
        self.bouton_annuler_classe.pack(side="left")
        self.champ_nom_classe.focus_set()

    def _annuler_edition_classe(self):
        self.classe_en_edition = None
        self.champ_nom_classe.delete(0, "end")
        self.champ_annee_classe.delete(0, "end")
        self.bouton_ajouter_classe.configure(text="Ajouter")
        self.bouton_annuler_classe.pack_forget()

    def _ajouter_classe(self):
        nom = self.champ_nom_classe.get().strip()
        if not nom:
            return
        try:
            if self.classe_en_edition:
                self.db.modifier_classe(self.classe_en_edition, nom, self.champ_annee_classe.get().strip())
            else:
                self.db.ajouter_classe(nom, self.champ_annee_classe.get().strip())
        except Exception:
            dialogs.avertir("Doublon", "Cette classe existe déjà.")
            return
        self._annuler_edition_classe()
        self._rafraichir_classes()

    def _supprimer_classe(self):
        selection = self.table_classes.selection()
        if not selection:
            return
        if dialogs.confirmer("Confirmation", "Supprimer cette classe ?"):
            self.db.supprimer_classe(int(selection[0]))
            self._rafraichir_classes()

    def _rafraichir_classes(self):
        for item in self.table_classes.get_children():
            self.table_classes.delete(item)
        for c in self.db.lister_classes():
            self.table_classes.insert(
                "", "end", iid=c["id"], values=(c["nom"], c["annee_scolaire"] or "")
            )

    # ------------------------------------------------------------------
    def _bloc_matieres(self, parent):
        self.matiere_en_edition = None
        cadre = theme.CarteOmbre(parent)
        cadre.grid(row=0, column=1, sticky="nswe", padx=(12, 0))
        cadre = cadre.carte

        ctk.CTkLabel(cadre, text="Matières", font=theme.POLICE_SOUS_TITRE,
                     text_color=theme.BLANC_CASSE).pack(anchor="w", padx=15, pady=(15, 8))

        ligne_ajout = ctk.CTkFrame(cadre, fg_color="transparent")
        ligne_ajout.pack(fill="x", padx=15, pady=(0, 10))
        self.champ_nom_matiere = ctk.CTkEntry(
            ligne_ajout, placeholder_text="Nom de la matière", **theme.style_champ_texte()
        )
        self.champ_nom_matiere.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.champ_coefficient = ctk.CTkEntry(
            ligne_ajout, placeholder_text="Coef", width=60, **theme.style_champ_texte()
        )
        self.champ_coefficient.pack(side="left", padx=(0, 8))
        self.bouton_ajouter_matiere = ctk.CTkButton(
            ligne_ajout, text="Ajouter", width=90, command=self._ajouter_matiere,
            **theme.style_bouton_principal()
        )
        self.bouton_ajouter_matiere.pack(side="left", padx=(0, 6))
        self.bouton_annuler_matiere = ctk.CTkButton(
            ligne_ajout, text="Annuler", width=80, command=self._annuler_edition_matiere,
            **theme.style_bouton_secondaire()
        )

        self.table_matieres = ttk.Treeview(
            cadre, columns=("nom", "coef"), show="headings",
            style="Perso.Treeview", height=10
        )
        self.table_matieres.heading("nom", text="Matière")
        self.table_matieres.heading("coef", text="Coefficient")
        self.table_matieres.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.table_matieres.bind("<Double-1>", lambda e: self._modifier_matiere())

        boutons = ctk.CTkFrame(cadre, fg_color="transparent")
        boutons.pack(fill="x", padx=15, pady=(0, 15))
        ctk.CTkButton(
            boutons, text="Modifier la sélection", command=self._modifier_matiere,
            **theme.style_bouton_secondaire()
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(
            boutons, text="Supprimer", command=self._supprimer_matiere,
            **theme.style_bouton_danger()
        ).pack(side="left", fill="x", expand=True)

        self._rafraichir_matieres()

    def _modifier_matiere(self):
        selection = self.table_matieres.selection()
        if not selection:
            if self.matiere_en_edition:
                self._annuler_edition_matiere()
            return
        matiere_id = int(selection[0])
        for m in self.db.lister_matieres():
            if m["id"] == matiere_id:
                self.champ_nom_matiere.delete(0, "end")
                self.champ_nom_matiere.insert(0, m["nom"])
                self.champ_coefficient.delete(0, "end")
                self.champ_coefficient.insert(0, str(m["coefficient"]))
        self.matiere_en_edition = matiere_id
        self.bouton_ajouter_matiere.configure(text="Enregistrer")
        self.bouton_annuler_matiere.pack(side="left")
        self.champ_nom_matiere.focus_set()

    def _annuler_edition_matiere(self):
        self.matiere_en_edition = None
        self.champ_nom_matiere.delete(0, "end")
        self.champ_coefficient.delete(0, "end")
        self.bouton_ajouter_matiere.configure(text="Ajouter")
        self.bouton_annuler_matiere.pack_forget()

    def _ajouter_matiere(self):
        nom = self.champ_nom_matiere.get().strip()
        if not nom:
            return
        try:
            coef = float(self.champ_coefficient.get().strip() or 1)
        except ValueError:
            coef = 1
        try:
            if self.matiere_en_edition:
                self.db.modifier_matiere(self.matiere_en_edition, nom, coef)
            else:
                self.db.ajouter_matiere(nom, coef)
        except Exception:
            dialogs.avertir("Doublon", "Cette matière existe déjà.")
            return
        self._annuler_edition_matiere()
        self._rafraichir_matieres()

    def _supprimer_matiere(self):
        selection = self.table_matieres.selection()
        if not selection:
            return
        if dialogs.confirmer("Confirmation", "Supprimer cette matière ?"):
            self.db.supprimer_matiere(int(selection[0]))
            self._rafraichir_matieres()

    def _rafraichir_matieres(self):
        for item in self.table_matieres.get_children():
            self.table_matieres.delete(item)
        for m in self.db.lister_matieres():
            self.table_matieres.insert(
                "", "end", iid=m["id"], values=(m["nom"], m["coefficient"])
            )
