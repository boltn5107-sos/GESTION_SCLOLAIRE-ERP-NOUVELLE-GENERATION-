"""
views/notes.py
Saisie et consultation des notes par élève / matière / trimestre.
"""

import customtkinter as ctk
from tkinter import ttk, filedialog
from datetime import date
import os
import theme
import dialogs
from views.eleves import styliser_treeview

TRIMESTRES = ["Trimestre 1", "Trimestre 2", "Trimestre 3"]
TYPES_EVAL = ["Devoir", "Composition", "Interrogation", "Examen"]


class VueNotes(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self.eleve_selectionne_id = None
        self.note_en_edition = None
        self._construire()

    def _construire(self):
        theme.en_tete(
            self, "Gestion des notes",
            "Saisie, consultation et impression des bulletins.",
        )

        corps = ctk.CTkFrame(self, fg_color="transparent")
        corps.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        corps.grid_columnconfigure(0, weight=1)
        corps.grid_columnconfigure(1, weight=2)
        corps.grid_rowconfigure(0, weight=1)

        # --- Colonne gauche : sélection élève ---
        cadre_gauche = theme.CarteOmbre(corps)
        cadre_gauche.grid(row=0, column=0, sticky="nswe", padx=(0, 12))
        cadre_gauche = cadre_gauche.carte

        ctk.CTkLabel(cadre_gauche, text="Choisir un élève", font=theme.POLICE_SOUS_TITRE,
                     text_color=theme.BLANC_CASSE).pack(anchor="w", padx=15, pady=(15, 8))

        classes = self.db.lister_classes()
        self._classe_filtre = {c["nom"]: c["id"] for c in classes}
        cadre_filtre = ctk.CTkFrame(cadre_gauche, fg_color="transparent")
        cadre_filtre.pack(fill="x", padx=15, pady=(0, 10))
        cadre_filtre.grid_columnconfigure(0, weight=1)

        self.combo_classe = ctk.CTkComboBox(
            cadre_filtre, values=["Toutes les classes"] + list(self._classe_filtre),
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_classe.set("Toutes les classes")
        self.combo_classe.grid(row=0, column=0, sticky="ew")
        self.combo_classe.bind("<<ComboboxSelected>>", lambda e: self._changer_filtre_classe())

        ctk.CTkButton(
            cadre_filtre, text="Charger", width=88,
            command=self._changer_filtre_classe, **theme.style_bouton_secondaire()
        ).grid(row=0, column=1, padx=(8, 0))

        self.champ_recherche = ctk.CTkEntry(
            cadre_gauche, placeholder_text="Rechercher...", **theme.style_champ_texte()
        )
        self.champ_recherche.pack(fill="x", padx=15, pady=(0, 10))
        self.champ_recherche.bind("<KeyRelease>", lambda e: self._rafraichir_eleves())

        ctk.CTkButton(
            cadre_gauche, text="Tous les bulletins (classe)",
            command=self._generer_bulletins_classe, **theme.style_bouton_secondaire()
        ).pack(fill="x", padx=15, pady=(0, 10))

        self.liste_eleves = ttk.Treeview(
            cadre_gauche, columns=("nom",), show="headings", style="Perso.Treeview", height=18
        )
        self.liste_eleves.heading("nom", text="Nom complet")
        self.liste_eleves.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.liste_eleves.bind("<<TreeviewSelect>>", lambda e: self._selectionner_eleve())

        # --- Colonne droite : notes de l'élève ---
        self.cadre_droit = theme.CarteOmbre(corps)
        self.cadre_droit.grid(row=0, column=1, sticky="nswe", padx=(12, 0))
        self.cadre_droit = self.cadre_droit.carte
        self._construire_zone_notes_vide()

        self._rafraichir_eleves()

    def _classe_id_filtre(self):
        """Renvoie l'id de la classe sélectionnée (None si toutes)."""
        return self._classe_filtre.get(self.combo_classe.get())

    def _changer_filtre_classe(self):
        self.eleve_selectionne_id = None
        self.note_en_edition = None
        self._construire_zone_notes_vide()
        self._rafraichir_eleves()

    def _rafraichir_eleves(self):
        for item in self.liste_eleves.get_children():
            self.liste_eleves.delete(item)
        recherche = self.champ_recherche.get()
        for e in self.db.lister_eleves(recherche, classe_id=self._classe_id_filtre()):
            self.liste_eleves.insert("", "end", iid=e["id"], values=(f"{e['nom']} {e['prenom']}",))

    def _selectionner_eleve(self):
        selection = self.liste_eleves.selection()
        if not selection:
            return
        self.eleve_selectionne_id = int(selection[0])
        self._construire_zone_notes()

    def _construire_zone_notes_vide(self):
        for w in self.cadre_droit.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.cadre_droit, text="Sélectionnez un élève à gauche pour voir ou saisir ses notes.",
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE
        ).pack(expand=True, padx=30, pady=30)

    def _construire_zone_notes(self):
        for w in self.cadre_droit.winfo_children():
            w.destroy()

        eleve = self.db.obtenir_eleve(self.eleve_selectionne_id)
        entete = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        entete.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(
            entete, text=f"Notes de {eleve['nom']} {eleve['prenom']}",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE
        ).pack(side="left")
        ctk.CTkButton(
            entete, text="Bulletin (PDF)", command=self._exporter_bulletin_pdf,
            **theme.style_bouton_secondaire()
        ).pack(side="right")
        ctk.CTkButton(
            entete, text="Imprimer", command=self._imprimer_bulletin_pdf,
            **theme.style_bouton_secondaire()
        ).pack(side="right", padx=(0, 8))

        # Formulaire d'ajout
        formulaire = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        formulaire.pack(fill="x", padx=15, pady=(0, 15))
        formulaire.grid_columnconfigure(0, weight=1)
        formulaire.grid_columnconfigure(1, weight=1)
        formulaire.grid_columnconfigure(2, weight=1)
        formulaire.grid_columnconfigure(3, weight=1)

        matieres = self.db.lister_matieres()
        noms_matieres = [m["nom"] for m in matieres] or ["Aucune matière créée"]
        self.combo_matiere = ctk.CTkComboBox(
            formulaire, values=noms_matieres,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_matiere.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 8), pady=4)

        self.combo_trimestre = ctk.CTkComboBox(
            formulaire, values=TRIMESTRES,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_trimestre.set(TRIMESTRES[0])
        self.combo_trimestre.grid(row=0, column=2, sticky="ew", padx=8, pady=4)

        self.combo_type = ctk.CTkComboBox(
            formulaire, values=TYPES_EVAL,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_type.set(TYPES_EVAL[0])
        self.combo_type.grid(row=0, column=3, sticky="ew", padx=8, pady=4)

        self.champ_note = ctk.CTkEntry(formulaire, placeholder_text="Note",
                                        **theme.style_champ_texte())
        self.champ_note.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=4)

        self.champ_note_sur = ctk.CTkEntry(formulaire, placeholder_text="/20",
                                            **theme.style_champ_texte())
        self.champ_note_sur.insert(0, "20")
        self.champ_note_sur.grid(row=1, column=1, sticky="ew", padx=8, pady=4)

        self.bouton_ajouter_note = ctk.CTkButton(
            formulaire, text="Ajouter", command=self._ajouter_note,
            **theme.style_bouton_principal()
        )
        self.bouton_ajouter_note.grid(row=1, column=2, columnspan=2, sticky="ew", padx=(8, 0), pady=4)

        # Barre basse : moyenne + actions (empaquetée en bas AVANT le tableau,
        # sinon le tableau avec expand=True accapare tout l'espace et la barre
        # devient invisible).
        bas = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        bas.pack(side="bottom", fill="x", padx=15, pady=(0, 15))
        self.label_moyenne = ctk.CTkLabel(
            bas, text="", font=theme.POLICE_SOUS_TITRE, text_color=theme.OR
        )
        self.label_moyenne.pack(side="left")
        ctk.CTkButton(
            bas, text="Modifier", command=self._modifier_note, width=100,
            **theme.style_bouton_secondaire()
        ).pack(side="right", padx=(0, 8))
        ctk.CTkButton(
            bas, text="Supprimer", command=self._supprimer_note,
            **theme.style_bouton_danger()
        ).pack(side="right")

        # Tableau des notes (occupe l'espace restant entre formulaire et barre)
        self.table_notes = ttk.Treeview(
            self.cadre_droit, columns=("matiere", "trimestre", "type", "note"),
            show="headings", style="Perso.Treeview", height=10
        )
        for col, texte in [("matiere", "Matière"), ("trimestre", "Trimestre"),
                           ("type", "Type"), ("note", "Note")]:
            self.table_notes.heading(col, text=texte)
            self.table_notes.column(col, width=120, anchor="w")
        self.table_notes.pack(fill="both", expand=True, padx=15, pady=(5, 10))
        self.table_notes.bind("<Double-1>", lambda e: self._modifier_note())

        self._rafraichir_notes()

    def _ajouter_note(self):
        matieres = {m["nom"]: m["id"] for m in self.db.lister_matieres()}
        nom_matiere = self.combo_matiere.get()
        if nom_matiere not in matieres:
            dialogs.avertir("Matière manquante", "Créez d'abord une matière dans l'onglet Classes & Matières.")
            return
        try:
            note = float(self.champ_note.get().replace(",", "."))
            note_sur = float(self.champ_note_sur.get().replace(",", "."))
        except ValueError:
            dialogs.avertir("Note invalide", "Veuillez entrer une note numérique valide.")
            return

        data = {
            "eleve_id": self.eleve_selectionne_id,
            "matiere_id": matieres[nom_matiere],
            "trimestre": self.combo_trimestre.get(),
            "type_evaluation": self.combo_type.get(),
            "note": note,
            "note_sur": note_sur,
            "date_evaluation": date.today().isoformat(),
        }
        if self.note_en_edition:
            self.db.modifier_note(self.note_en_edition, data)
        else:
            self.db.ajouter_note(data)
        self.champ_note.delete(0, "end")
        self._annuler_edition_note()
        self._rafraichir_notes()

    def _modifier_note(self):
        selection = self.table_notes.selection()
        if not selection:
            if self.note_en_edition:
                self._annuler_edition_note()
            return
        note_id = int(selection[0])
        for n in self.db.lister_notes_eleve(self.eleve_selectionne_id):
            if n["id"] == note_id:
                for m in self.db.lister_matieres():
                    if m["id"] == n["matiere_id"]:
                        self.combo_matiere.set(m["nom"])
                self.combo_trimestre.set(n["trimestre"])
                self.combo_type.set(n["type_evaluation"])
                self.champ_note.delete(0, "end")
                self.champ_note.insert(0, str(n["note"]))
                self.champ_note_sur.delete(0, "end")
                self.champ_note_sur.insert(0, f"{n['note_sur']:.0f}")
        self.note_en_edition = note_id
        self.bouton_ajouter_note.configure(text="Enregistrer")
        self.champ_note.focus_set()

    def _annuler_edition_note(self):
        self.note_en_edition = None
        self.bouton_ajouter_note.configure(text="Ajouter")
        self.champ_note.delete(0, "end")
        self.combo_trimestre.set(TRIMESTRES[0])
        self.combo_type.set(TYPES_EVAL[0])

    def _rafraichir_notes(self):
        for item in self.table_notes.get_children():
            self.table_notes.delete(item)
        notes = self.db.lister_notes_eleve(self.eleve_selectionne_id)
        for n in notes:
            self.table_notes.insert(
                "", "end", iid=n["id"],
                values=(n["matiere_nom"], n["trimestre"], n["type_evaluation"],
                        f"{n['note']}/{n['note_sur']:.0f}"),
            )
        moyenne = self.db.moyenne_eleve(self.eleve_selectionne_id)
        self.label_moyenne.configure(
            text=f"Moyenne générale : {moyenne}/20" if moyenne is not None else "Aucune note enregistrée"
        )

    def _supprimer_note(self):
        selection = self.table_notes.selection()
        if not selection:
            return
        self.db.supprimer_note(int(selection[0]))
        self._rafraichir_notes()

    def _infos_classe_eleve(self, eleve):
        """Renvoie (classe_nom, annee_scolaire) de la classe de l'élève."""
        if not eleve or not eleve["classe_id"]:
            return "—", ""
        c = self.db.obtenir_classe(eleve["classe_id"])
        if not c:
            return "—", ""
        return c["nom"] or "—", c["annee_scolaire"] or ""

    def _contexte_classe(self, classe_id):
        """Effectif, moyenne de classe et rangs (classement pondéré)."""
        eleves = self.db.lister_eleves(classe_id=classe_id)
        moyennes = self.db.moyennes_eleves_classe(classe_id)
        moyenne_classe = round(sum(moyennes.values()) / len(moyennes), 2) if moyennes else None
        rang_par = {}
        rang = rang_prec = None
        for i, (eid, m) in enumerate(
                sorted(moyennes.items(), key=lambda kv: kv[1], reverse=True), start=1):
            if rang_prec is None or m < rang_prec:
                rang = i
            rang_par[eid] = rang
            rang_prec = m
        return {
            "effectif": len(eleves),
            "moyenne_classe": moyenne_classe,
            "rang_par": rang_par,
        }

    def _infos_bulletin(self, eleve, contexte):
        """Données complémentaires du bulletin (standard bulletin sénégalais)."""
        return {
            "date_naissance": eleve["date_naissance"] or "",
            "effectif": contexte["effectif"],
            "moyenne_classe": contexte["moyenne_classe"],
            "rang": contexte["rang_par"].get(eleve["id"]),
            "stats_presences": self.db.stats_presence_eleve(eleve["id"]),
        }

    def _exporter_bulletin_pdf(self):
        if not self.eleve_selectionne_id:
            dialogs.informer("Sélection requise", "Sélectionnez un élève à gauche.")
            return
        from export_pdf import exporter_bulletin
        eleve = self.db.obtenir_eleve(self.eleve_selectionne_id)
        classe_nom, annee_scolaire = self._infos_classe_eleve(eleve)
        notes = self.db.lister_notes_eleve(self.eleve_selectionne_id)
        moyenne = self.db.moyenne_eleve(self.eleve_selectionne_id)
        contexte = (self._contexte_classe(eleve["classe_id"])
                    if eleve and eleve["classe_id"] else {"effectif": None,
                                                          "moyenne_classe": None,
                                                          "rang_par": {}})
        infos = self._infos_bulletin(eleve, contexte)
        chemin = filedialog.asksaveasfilename(
            title="Exporter le bulletin",
            defaultextension=".pdf", filetypes=[("PDF", "*.pdf")],
            initialfile=f"bulletin_{eleve['nom']}_{eleve['prenom']}.pdf",
        )
        if not chemin:
            return
        exporter_bulletin(
            chemin,
            f"{eleve['nom']} {eleve['prenom']}",
            eleve["matricule"] or "—",
            classe_nom,
            notes,
            moyenne,
            annee_scolaire=annee_scolaire,
            infos=infos,
            nom_ecole=self.db.obtenir_ecole(),
        )
        dialogs.informer("Export terminé", "Le bulletin a été exporté en PDF.")

    def _imprimer_bulletin_pdf(self):
        import tempfile
        from export_pdf import exporter_bulletin, imprimer_pdf
        if not self.eleve_selectionne_id:
            dialogs.informer("Sélection requise", "Sélectionnez un élève à gauche.")
            return
        eleve = self.db.obtenir_eleve(self.eleve_selectionne_id)
        classe_nom, annee_scolaire = self._infos_classe_eleve(eleve)
        notes = self.db.lister_notes_eleve(self.eleve_selectionne_id)
        moyenne = self.db.moyenne_eleve(self.eleve_selectionne_id)
        contexte = (self._contexte_classe(eleve["classe_id"])
                    if eleve and eleve["classe_id"] else {"effectif": None,
                                                          "moyenne_classe": None,
                                                          "rang_par": {}})
        infos = self._infos_bulletin(eleve, contexte)
        chemin = os.path.join(tempfile.gettempdir(), f"bulletin_{eleve['matricule']}.pdf")
        exporter_bulletin(
            chemin,
            f"{eleve['nom']} {eleve['prenom']}",
            eleve["matricule"] or "—",
            classe_nom,
            notes,
            moyenne,
            annee_scolaire=annee_scolaire,
            infos=infos,
            nom_ecole=self.db.obtenir_ecole(),
        )
        try:
            imprimer_pdf(chemin)
            dialogs.informer("Impression", "Le bulletin a été envoyé à l'imprimante.")
        except Exception as e:
            dialogs.erreur("Impression impossible", str(e))

    # ------------------------------------------------------------------
    # Génération de tous les bulletins d'une classe
    # ------------------------------------------------------------------
    def _generer_bulletins_classe(self):
        classes = self.db.lister_classes()
        if not classes:
            dialogs.avertir("Aucune classe", "Créez d'abord une classe.")
            return
        self._choisir_classe_dialog(classes)

    def _choisir_classe_dialog(self, classes):
        fenetre = ctk.CTkToplevel(self)
        fenetre.title("Générer les bulletins d'une classe")
        fenetre.resizable(False, False)
        fenetre.configure(fg_color=theme.NOIR_CASSE)
        fenetre.transient(self.winfo_toplevel())
        fenetre.grab_set()
        fenetre.geometry(f"+{self.winfo_screenwidth() // 2 - 150}+{self.winfo_screenheight() // 2 - 110}")

        conteneur = ctk.CTkFrame(fenetre, fg_color="transparent")
        conteneur.pack(padx=24, pady=20)
        ctk.CTkLabel(
            conteneur, text="Choisir une classe",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            conteneur, text="Tous les bulletins seront générés (PDF combiné + 1 PDF par élève).",
            font=theme.POLICE_PETITE, text_color=theme.GRIS_TEXTE,
        ).pack(anchor="w", pady=(2, 12))

        combo = ctk.CTkComboBox(
            conteneur, values=[c["nom"] for c in classes], width=280,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        combo.set(classes[0]["nom"])
        filtre_id = self._classe_id_filtre()
        if filtre_id is not None:
            nom_filtre = next((c["nom"] for c in classes if c["id"] == filtre_id), None)
            if nom_filtre:
                combo.set(nom_filtre)
        combo.pack(fill="x", pady=(0, 14))

        def _valider():
            nom = combo.get()
            classe = next((c for c in classes if c["nom"] == nom), None)
            fenetre.destroy()
            if classe is not None:
                self._generer_bulletins_dossier(classe)

        ctk.CTkButton(
            conteneur, text="Générer", command=_valider,
            **theme.style_bouton_principal()
        ).pack(fill="x")
        fenetre.bind("<Escape>", lambda _: fenetre.destroy())
        fenetre.protocol("WM_DELETE_WINDOW", fenetre.destroy)

    def _generer_bulletins_dossier(self, classe):
        eleves = self.db.lister_eleves(classe_id=classe["id"])
        if not eleves:
            dialogs.informer("Aucun élève", f"Aucun élève dans la classe {classe['nom']}.")
            return
        dossier = filedialog.askdirectory(title="Choisir le dossier des bulletins")
        if not dossier:
            return

        annee_scolaire = classe["annee_scolaire"] or ""
        contexte = self._contexte_classe(classe["id"])
        bulletins = []
        for e in eleves:
            bulletins.append({
                "nom_eleve": f"{e['nom']} {e['prenom']}",
                "matricule": e["matricule"] or "—",
                "classe_nom": classe["nom"],
                "notes": self.db.lister_notes_eleve(e["id"]),
                "moyenne": self.db.moyenne_eleve(e["id"]),
                "infos": self._infos_bulletin(e, contexte),
            })

        from export_pdf import exporter_bulletins_classe, exporter_bulletins_dossier, _nom_fichier_sur
        try:
            nom_classe = _nom_fichier_sur(classe["nom"])
            chemin_combine = os.path.join(dossier, f"bulletins_{nom_classe}.pdf")
            nom_ecole = self.db.obtenir_ecole()
            exporter_bulletins_classe(chemin_combine, bulletins, annee_scolaire, nom_ecole=nom_ecole)
            exporter_bulletins_dossier(dossier, bulletins, annee_scolaire, nom_ecole=nom_ecole)
        except Exception as ex:
            dialogs.erreur("Erreur d'export", str(ex))
            return

        dialogs.informer(
            "Export terminé",
            f"{len(bulletins)} bulletins générés dans :\n{dossier}\n\n"
            f"• PDF combiné : {os.path.basename(chemin_combine)}\n"
            f"• Un PDF par élève (bulletin_Nom_Prenom.pdf).",
        )
