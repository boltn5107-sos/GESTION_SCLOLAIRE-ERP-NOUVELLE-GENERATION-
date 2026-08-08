"""
views/eleves.py
Gestion des élèves : liste, recherche, ajout, modification, suppression.
"""

import customtkinter as ctk
from tkinter import ttk, filedialog
from datetime import date
import theme
import dialogs


def styliser_treeview():
    style = ttk.Style()
    style.theme_use("default")
    style.configure(
        "Perso.Treeview",
        background=theme.NOIR_CASSE,
        foreground=theme.BLANC_CASSE,
        fieldbackground=theme.NOIR_CASSE,
        rowheight=32,
        borderwidth=0,
        font=theme.POLICE_TEXTE,
    )
    style.configure(
        "Perso.Treeview.Heading",
        background=theme.OR,
        foreground=theme.TEXTE_SIDEBAR,
        font=theme.POLICE_BOUTON,
        borderwidth=0,
        padding=(10, 7),
    )
    style.map(
        "Perso.Treeview",
        background=[("selected", theme.BLEU_FONCE_2)],
        foreground=[("selected", theme.TEXTE_SIDEBAR)],
    )
    style.map("Perso.Treeview.Heading", background=[("active", theme.OR)])


class VueEleves(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self._construire()
        self._rafraichir_liste()

    def _construire(self):
        entete = ctk.CTkFrame(self, fg_color="transparent")
        entete.pack(fill="x", padx=30, pady=(20, 8))

        titre_bloc = ctk.CTkFrame(entete, fg_color="transparent")
        titre_bloc.pack(side="left")
        ctk.CTkLabel(
            titre_bloc, text="Gestion des élèves",
            font=theme.POLICE_TITRE, text_color=theme.OR
        ).pack(anchor="w")
        ctk.CTkLabel(
            titre_bloc, text="Annuaire des élèves inscrits dans l'établissement.",
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkButton(
            entete, text="+ Ajouter un élève",
            command=self._ouvrir_formulaire_ajout,
            **theme.style_bouton_principal()
        ).pack(side="right")

        # Barre de recherche + filtre classe
        barre = ctk.CTkFrame(self, fg_color="transparent")
        barre.pack(fill="x", padx=30, pady=(0, 12))

        self.champ_recherche = ctk.CTkEntry(
            barre, placeholder_text="Rechercher par nom, prénom ou matricule...",
            width=320, **theme.style_champ_texte()
        )
        self.champ_recherche.pack(side="left", padx=(0, 10))
        self.champ_recherche.bind("<KeyRelease>", lambda e: self._rafraichir_liste())

        noms_classes = ["Toutes les classes"] + [c["nom"] for c in self.db.lister_classes()]
        self.combo_classe = ctk.CTkComboBox(
            barre, values=noms_classes, width=200,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
            command=lambda v: self._rafraichir_liste(),
        )
        self.combo_classe.set("Toutes les classes")
        self.combo_classe.pack(side="left")

        ctk.CTkLabel(
            barre, text="État :", font=theme.POLICE_TEXTE, text_color=theme.BLANC_CASSE
        ).pack(side="left", padx=(16, 6))
        self.combo_etat = ctk.CTkComboBox(
            barre, values=["Actifs", "Archivés", "Tous"], width=110,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
            command=lambda v: self._rafraichir_liste(),
        )
        self.combo_etat.set("Actifs")
        self.combo_etat.pack(side="left")

        # Boutons d'action sous le tableau
        # Packés avec side="bottom" AVANT la table : ils gardent toujours leur
        # hauteur, c'est la table qui se réduit si la fenêtre est peu haute.
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(side="bottom", fill="x", padx=30, pady=(0, 16))
        ctk.CTkButton(
            actions, text="Modifier la fiche", command=self._ouvrir_formulaire_modification,
            **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            actions, text="Archiver", command=self._archiver_selection,
            **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            actions, text="Réactiver", command=self._reactiver_selection,
            **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            actions, text="Exporter la liste (PDF)", command=self._exporter_pdf,
            **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            actions, text="Imprimer la liste", command=self._imprimer_pdf,
            **theme.style_bouton_secondaire()
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            actions, text="Supprimer", command=self._supprimer_selection,
            **theme.style_bouton_danger()
        ).pack(side="left")

        # Tableau (se réduit en priorité quand la fenêtre est basse)
        conteneur_table = ctk.CTkFrame(self, fg_color=theme.NOIR_CASSE_2, corner_radius=10)
        conteneur_table.pack(fill="both", expand=True, padx=30, pady=(0, 10))

        colonnes = ("matricule", "nom", "prenom", "classe", "parent", "telephone", "etat")
        self.table = ttk.Treeview(
            conteneur_table, columns=colonnes, show="headings", style="Perso.Treeview"
        )
        entetes = {
            "matricule": "Matricule", "nom": "Nom", "prenom": "Prénom",
            "classe": "Classe", "parent": "Parent/Tuteur", "telephone": "Téléphone",
            "etat": "État",
        }
        for col in colonnes:
            self.table.heading(col, text=entetes[col])
            self.table.column(col, width=140, anchor="w")

        scrollbar = ttk.Scrollbar(conteneur_table, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=8)
        scrollbar.pack(side="right", fill="y", pady=8)

        self.table.bind("<Double-1>", lambda e: self._ouvrir_formulaire_modification())

    # ------------------------------------------------------------------
    def _classe_id_selectionnee(self):
        nom = self.combo_classe.get()
        if not nom or nom == "Toutes les classes":
            return None
        for c in self.db.lister_classes():
            if c["nom"] == nom:
                return c["id"]
        return None

    def _actif_param(self):
        etat = self.combo_etat.get() if hasattr(self, "combo_etat") else "Actifs"
        return {"Actifs": 1, "Archivés": 0, "Tous": None}.get(etat, 1)

    def _rafraichir_liste(self):
        for item in self.table.get_children():
            self.table.delete(item)
        recherche = self.champ_recherche.get() if hasattr(self, "champ_recherche") else ""
        eleves = self.db.lister_eleves(recherche, self._classe_id_selectionnee(), self._actif_param())
        for e in eleves:
            self.table.insert(
                "", "end", iid=e["id"],
                values=(
                    e["matricule"] or "", e["nom"], e["prenom"],
                    e["classe_nom"] or "—", e["nom_parent"] or "", e["telephone_parent"] or "",
                    "Actif" if e["actif"] else "Archivé",
                ),
            )

    def _eleve_selectionne_id(self):
        selection = self.table.selection()
        if not selection:
            dialogs.informer("Sélection requise", "Veuillez sélectionner un élève dans la liste.")
            return None
        return int(selection[0])

    def _supprimer_selection(self):
        eleve_id = self._eleve_selectionne_id()
        if eleve_id is None:
            return
        if dialogs.confirmer("Confirmation", "Supprimer définitivement cet élève et toutes ses données ?"):
            self.db.supprimer_eleve(eleve_id)
            self._rafraichir_liste()

    def _archiver_selection(self):
        eleve_id = self._eleve_selectionne_id()
        if eleve_id is None:
            return
        if dialogs.confirmer("Confirmation", "Archiver cet élève ? Ses données seront conservées."):
            self.db.desactiver_eleve(eleve_id)
            self._rafraichir_liste()

    def _reactiver_selection(self):
        eleve_id = self._eleve_selectionne_id()
        if eleve_id is None:
            return
        self.db.reactiver_eleve(eleve_id)
        self._rafraichir_liste()

    def _exporter_pdf(self):
        from export_pdf import exporter_tableau
        chemin = filedialog.asksaveasfilename(
            title="Exporter la liste des élèves",
            defaultextension=".pdf", filetypes=[("PDF", "*.pdf")],
            initialfile="liste_eleves.pdf",
        )
        if not chemin:
            return
        eleves = self.db.lister_eleves(
            self.champ_recherche.get(), self._classe_id_selectionnee(), self._actif_param()
        )
        lignes = [
            (e["matricule"] or "", e["nom"], e["prenom"], e["classe_nom"] or "—",
             e["nom_parent"] or "", e["telephone_parent"] or "")
            for e in eleves
        ]
        exporter_tableau(
            chemin, "Liste des élèves",
            ["Matricule", "Nom", "Prénom", "Classe", "Parent", "Téléphone"], lignes,
        )
        dialogs.informer("Export terminé", "La liste a été exportée en PDF.")

    def _imprimer_pdf(self):
        import os
        import tempfile
        from export_pdf import exporter_tableau, imprimer_pdf
        chemin = os.path.join(tempfile.gettempdir(), "liste_eleves.pdf")
        eleves = self.db.lister_eleves(
            self.champ_recherche.get(), self._classe_id_selectionnee(), self._actif_param()
        )
        lignes = [
            (e["matricule"] or "", e["nom"], e["prenom"], e["classe_nom"] or "—",
             e["nom_parent"] or "", e["telephone_parent"] or "")
            for e in eleves
        ]
        exporter_tableau(
            chemin, "Liste des élèves",
            ["Matricule", "Nom", "Prénom", "Classe", "Parent", "Téléphone"], lignes,
        )
        try:
            imprimer_pdf(chemin)
            dialogs.informer("Impression", "La liste a été envoyée à l'imprimante.")
        except Exception as e:
            dialogs.erreur("Impression impossible", str(e))

    # ------------------------------------------------------------------
    def _ouvrir_formulaire_ajout(self):
        FormulaireEleve(self, self.db, None, apres_sauvegarde=self._rafraichir_liste)

    def _ouvrir_formulaire_modification(self):
        eleve_id = self._eleve_selectionne_id()
        if eleve_id is None:
            return
        FormulaireEleve(self, self.db, eleve_id, apres_sauvegarde=self._rafraichir_liste)


class FormulaireEleve(ctk.CTkToplevel):
    """Fenêtre modale d'ajout / modification d'un élève."""

    def __init__(self, parent, db, eleve_id, apres_sauvegarde):
        super().__init__(parent)
        self.db = db
        self.eleve_id = eleve_id
        self.apres_sauvegarde = apres_sauvegarde

        self.title("Modifier l'élève" if eleve_id else "Ajouter un élève")
        self.geometry("480x620")
        self.configure(fg_color=theme.NOIR_CASSE)
        self.grab_set()  # rend la fenêtre modale
        self.resizable(False, False)

        self._construire()
        if eleve_id:
            self._charger_donnees()

    def _construire(self):
        conteneur = ctk.CTkScrollableFrame(self, fg_color="transparent")
        conteneur.pack(fill="both", expand=True, padx=25, pady=20)

        ctk.CTkLabel(
            conteneur, text="Fiche élève", font=theme.POLICE_SOUS_TITRE, text_color=theme.OR
        ).pack(anchor="w", pady=(0, 15))

        self.champs = {}
        specs = [
            ("matricule", "Matricule"),
            ("nom", "Nom *"),
            ("prenom", "Prénom *"),
            ("date_naissance", "Date de naissance (AAAA-MM-JJ)"),
            ("sexe", "Sexe (M/F)"),
            ("nom_parent", "Nom du parent / tuteur"),
            ("telephone_parent", "Téléphone du parent"),
            ("adresse", "Adresse"),
        ]
        for cle, libelle in specs:
            ctk.CTkLabel(conteneur, text=libelle, font=theme.POLICE_PETITE,
                         text_color=theme.GRIS_TEXTE).pack(anchor="w", pady=(8, 2))
            entree = ctk.CTkEntry(conteneur, **theme.style_champ_texte())
            entree.pack(fill="x")
            self.champs[cle] = entree

        ctk.CTkLabel(conteneur, text="Classe", font=theme.POLICE_PETITE,
                     text_color=theme.GRIS_TEXTE).pack(anchor="w", pady=(8, 2))
        noms_classes = [c["nom"] for c in self.db.lister_classes()]
        self.combo_classe = ctk.CTkComboBox(
            conteneur, values=noms_classes or ["Aucune classe créée"],
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_classe.pack(fill="x")

        ctk.CTkButton(
            conteneur, text="Enregistrer", command=self._sauvegarder,
            **theme.style_bouton_principal()
        ).pack(fill="x", pady=(25, 0))

    def _charger_donnees(self):
        e = self.db.obtenir_eleve(self.eleve_id)
        if not e:
            return
        for cle in ("matricule", "nom", "prenom", "date_naissance", "sexe",
                    "nom_parent", "telephone_parent", "adresse"):
            valeur = e[cle] or ""
            self.champs[cle].insert(0, valeur)
        if e["classe_id"]:
            for c in self.db.lister_classes():
                if c["id"] == e["classe_id"]:
                    self.combo_classe.set(c["nom"])

    def _sauvegarder(self):
        nom = self.champs["nom"].get().strip()
        prenom = self.champs["prenom"].get().strip()
        if not nom or not prenom:
            dialogs.avertir("Champs manquants", "Le nom et le prénom sont obligatoires.")
            return

        classe_id = None
        nom_classe = self.combo_classe.get()
        for c in self.db.lister_classes():
            if c["nom"] == nom_classe:
                classe_id = c["id"]

        data = {
            "matricule": self.champs["matricule"].get().strip(),
            "nom": nom,
            "prenom": prenom,
            "date_naissance": self.champs["date_naissance"].get().strip(),
            "sexe": self.champs["sexe"].get().strip(),
            "classe_id": classe_id,
            "nom_parent": self.champs["nom_parent"].get().strip(),
            "telephone_parent": self.champs["telephone_parent"].get().strip(),
            "adresse": self.champs["adresse"].get().strip(),
            "date_inscription": date.today().isoformat(),
        }

        if self.eleve_id:
            self.db.modifier_eleve(self.eleve_id, data)
        else:
            self.db.ajouter_eleve(data)

        self.apres_sauvegarde()
        self.destroy()
