"""
views/emploi_temps.py
Emploi du temps hebdomadaire par classe.
"""

import customtkinter as ctk
from tkinter import ttk
import theme
import dialogs
from views.eleves import styliser_treeview

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]


class VueEmploiDuTemps(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self.creneau_en_edition = None
        self._construire()

    def _construire(self):
        entete = ctk.CTkFrame(self, fg_color="transparent")
        entete.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(
            entete, text="Emploi du temps", font=theme.POLICE_TITRE, text_color=theme.OR
        ).pack(side="left")
        ctk.CTkLabel(
            entete, text="Planning hebdomadaire des cours par classe.",
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE
        ).pack(side="left", padx=(14, 0))

        barre = ctk.CTkFrame(self, fg_color="transparent")
        barre.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(barre, text="Classe :", font=theme.POLICE_TEXTE,
                     text_color=theme.BLANC_CASSE).pack(side="left", padx=(0, 8))
        noms_classes = [c["nom"] for c in self.db.lister_classes()]
        self.combo_classe = ctk.CTkComboBox(
            barre, values=noms_classes or ["Aucune classe créée"], width=180,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
            command=lambda v: self._changer_classe(),
        )
        if noms_classes:
            self.combo_classe.set(noms_classes[0])
        self.combo_classe.pack(side="left")

        # Formulaire d'ajout de créneau
        formulaire = ctk.CTkFrame(self, fg_color=theme.NOIR_CASSE_2, corner_radius=10)
        formulaire.pack(fill="x", padx=30, pady=(0, 15))

        interieur = ctk.CTkFrame(formulaire, fg_color="transparent")
        interieur.pack(padx=15, pady=15)

        self.combo_jour = ctk.CTkComboBox(
            interieur, values=JOURS, width=110,
            fg_color=theme.NOIR_CASSE, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE,
        )
        self.combo_jour.set(JOURS[0])
        self.combo_jour.grid(row=0, column=0, padx=(0, 8))

        self.champ_debut = ctk.CTkEntry(interieur, placeholder_text="08:00", width=70,
                                         **theme.style_champ_texte())
        self.champ_debut.grid(row=0, column=1, padx=8)

        self.champ_fin = ctk.CTkEntry(interieur, placeholder_text="09:00", width=70,
                                       **theme.style_champ_texte())
        self.champ_fin.grid(row=0, column=2, padx=8)

        noms_matieres = [m["nom"] for m in self.db.lister_matieres()]
        self.combo_matiere = ctk.CTkComboBox(
            interieur, values=noms_matieres or ["Aucune matière"], width=150,
            fg_color=theme.NOIR_CASSE, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE,
        )
        self.combo_matiere.grid(row=0, column=3, padx=8)

        self.champ_enseignant = ctk.CTkEntry(interieur, placeholder_text="Enseignant", width=140,
                                              **theme.style_champ_texte())
        self.champ_enseignant.grid(row=0, column=4, padx=8)

        self.bouton_ajouter_creneau = ctk.CTkButton(
            interieur, text="Ajouter le créneau", command=self._ajouter_creneau,
            **theme.style_bouton_principal()
        )
        self.bouton_ajouter_creneau.grid(row=0, column=5, padx=(8, 0))

        # Tableau
        conteneur_table = ctk.CTkFrame(self, fg_color=theme.NOIR_CASSE_2, corner_radius=10)
        conteneur_table.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        self.table = ttk.Treeview(
            conteneur_table, columns=("jour", "debut", "fin", "matiere", "enseignant"),
            show="headings", style="Perso.Treeview"
        )
        for col, texte in [("jour", "Jour"), ("debut", "Début"), ("fin", "Fin"),
                           ("matiere", "Matière"), ("enseignant", "Enseignant")]:
            self.table.heading(col, text=texte)
        self.table.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

        scrollbar = ttk.Scrollbar(conteneur_table, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10)

        barre_boutons = ctk.CTkFrame(self, fg_color="transparent")
        barre_boutons.pack(fill="x", padx=30, pady=(0, 20))
        ctk.CTkButton(
            barre_boutons, text="Supprimer le créneau sélectionné",
            command=self._supprimer_creneau, **theme.style_bouton_danger()
        ).pack(side="right")
        ctk.CTkButton(
            barre_boutons, text="Modifier", command=self._modifier_creneau,
            **theme.style_bouton_secondaire()
        ).pack(side="right", padx=(0, 8))

        self._rafraichir_table()

    def _classe_id_selectionnee(self):
        nom = self.combo_classe.get()
        for c in self.db.lister_classes():
            if c["nom"] == nom:
                return c["id"]
        return None

    def _changer_classe(self):
        self._annuler_edition_creneau()
        self._rafraichir_table()

    def _matiere_id_selectionnee(self):
        nom = self.combo_matiere.get()
        for m in self.db.lister_matieres():
            if m["nom"] == nom:
                return m["id"]
        return None

    def _ajouter_creneau(self):
        classe_id = self._classe_id_selectionnee()
        if not classe_id:
            dialogs.avertir("Classe manquante", "Créez d'abord une classe.")
            return
        if not self.champ_debut.get().strip() or not self.champ_fin.get().strip():
            dialogs.avertir("Champs manquants", "Veuillez renseigner l'heure de début et de fin.")
            return
        data = {
            "classe_id": classe_id,
            "jour": self.combo_jour.get(),
            "heure_debut": self.champ_debut.get().strip(),
            "heure_fin": self.champ_fin.get().strip(),
            "matiere_id": self._matiere_id_selectionnee(),
            "enseignant": self.champ_enseignant.get().strip(),
        }
        if self.creneau_en_edition:
            self.db.modifier_creneau(self.creneau_en_edition, data)
        else:
            self.db.ajouter_creneau(data)
        self._annuler_edition_creneau()
        self._rafraichir_table()

    def _modifier_creneau(self):
        selection = self.table.selection()
        if not selection:
            if self.creneau_en_edition:
                self._annuler_edition_creneau()
            return
        creneau_id = int(selection[0])
        classe_id = self._classe_id_selectionnee()
        for c in self.db.lister_creneaux_classe(classe_id):
            if c["id"] == creneau_id:
                self.combo_jour.set(c["jour"])
                self.champ_debut.delete(0, "end")
                self.champ_debut.insert(0, c["heure_debut"])
                self.champ_fin.delete(0, "end")
                self.champ_fin.insert(0, c["heure_fin"])
                for m in self.db.lister_matieres():
                    if m["id"] == c["matiere_id"]:
                        self.combo_matiere.set(m["nom"])
                self.champ_enseignant.delete(0, "end")
                self.champ_enseignant.insert(0, c["enseignant"] or "")
        self.creneau_en_edition = creneau_id
        self.bouton_ajouter_creneau.configure(text="Enregistrer")
        self.champ_debut.focus_set()

    def _annuler_edition_creneau(self):
        self.creneau_en_edition = None
        self.bouton_ajouter_creneau.configure(text="Ajouter le créneau")
        self.combo_jour.set(JOURS[0])
        self.champ_debut.delete(0, "end")
        self.champ_fin.delete(0, "end")
        self.champ_enseignant.delete(0, "end")

    def _rafraichir_table(self):
        for item in self.table.get_children():
            self.table.delete(item)
        classe_id = self._classe_id_selectionnee()
        if not classe_id:
            return
        for c in self.db.lister_creneaux_classe(classe_id):
            self.table.insert(
                "", "end", iid=c["id"],
                values=(c["jour"], c["heure_debut"], c["heure_fin"],
                        c["matiere_nom"] or "—", c["enseignant"] or ""),
            )

    def _supprimer_creneau(self):
        selection = self.table.selection()
        if not selection:
            return
        self.db.supprimer_creneau(int(selection[0]))
        self._rafraichir_table()
