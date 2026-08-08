"""
views/presences.py
Appel journalier par classe : Présent / Absent / Retard / Justifié.
"""

import customtkinter as ctk
from tkinter import ttk
from datetime import date
import theme
import dialogs
from views.eleves import styliser_treeview

STATUTS = ["Present", "Absent", "Retard", "Justifie"]
COULEUR_STATUT = {
    "Present": theme.SUCCES,
    "Absent": theme.DANGER,
    "Retard": theme.OR,
    "Justifie": theme.BLEU_FONCE_2,
}


class VuePresences(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self._construire()

    def _construire(self):
        entete = ctk.CTkFrame(self, fg_color="transparent")
        entete.pack(fill="x", padx=30, pady=(25, 15))

        ctk.CTkLabel(
            entete, text="Présences", font=theme.POLICE_TITRE, text_color=theme.OR
        ).pack(side="left")
        ctk.CTkLabel(
            entete, text="Marquage des présences et absences par classe.",
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE
        ).pack(side="left", padx=(14, 0))

        barre = ctk.CTkFrame(self, fg_color="transparent")
        barre.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(barre, text="Date (AAAA-MM-JJ) :", font=theme.POLICE_TEXTE,
                     text_color=theme.BLANC_CASSE).pack(side="left", padx=(0, 8))
        self.champ_date = ctk.CTkEntry(barre, width=140, **theme.style_champ_texte())
        self.champ_date.insert(0, date.today().isoformat())
        self.champ_date.pack(side="left", padx=(0, 15))

        noms_classes = [c["nom"] for c in self.db.lister_classes()]
        self.combo_classe = ctk.CTkComboBox(
            barre, values=noms_classes or ["Aucune classe créée"], width=180,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
            command=lambda v: self._rafraichir_liste(),
        )
        if noms_classes:
            self.combo_classe.set(noms_classes[0])
        self.combo_classe.pack(side="left", padx=(0, 15))

        ctk.CTkButton(
            barre, text="Charger", command=self._rafraichir_liste, width=100,
            **theme.style_bouton_secondaire()
        ).pack(side="left")

        # Tableau d'appel
        conteneur_table = ctk.CTkFrame(self, fg_color=theme.NOIR_CASSE_2, corner_radius=10)
        conteneur_table.pack(fill="both", expand=True, padx=30, pady=(0, 15))

        self.table = ttk.Treeview(
            conteneur_table, columns=("nom", "statut", "remarque"),
            show="headings", style="Perso.Treeview"
        )
        self.table.heading("nom", text="Élève")
        self.table.heading("statut", text="Statut")
        self.table.heading("remarque", text="Remarque")
        self.table.column("nom", width=250)
        self.table.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        self.table.bind("<<TreeviewSelect>>", lambda e: self._charger_remarque_selection())

        scrollbar = ttk.Scrollbar(conteneur_table, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10)

        # Boutons de marquage rapide
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=30, pady=(0, 25))

        ctk.CTkLabel(actions, text="Marquer la sélection comme :", font=theme.POLICE_TEXTE,
                     text_color=theme.BLANC_CASSE).pack(side="left", padx=(0, 12))

        for statut in STATUTS:
            ctk.CTkButton(
                actions, text=statut, width=100,
                fg_color=COULEUR_STATUT[statut], hover_color=theme.OR_CLAIR,
                text_color=theme.TEXTE_SIDEBAR,
                font=theme.POLICE_BOUTON, corner_radius=8, height=36,
                command=lambda s=statut: self._marquer(s),
            ).pack(side="left", padx=4)

        ctk.CTkLabel(actions, text="Remarque :", font=theme.POLICE_TEXTE,
                     text_color=theme.BLANC_CASSE).pack(side="left", padx=(20, 8))
        self.champ_remarque = ctk.CTkEntry(
            actions, placeholder_text="Ex: certificat médical", width=200,
            **theme.style_champ_texte()
        )
        self.champ_remarque.pack(side="left")

        self._rafraichir_liste()

    def _classe_id_selectionnee(self):
        nom = self.combo_classe.get()
        for c in self.db.lister_classes():
            if c["nom"] == nom:
                return c["id"]
        return None

    def _rafraichir_liste(self):
        for item in self.table.get_children():
            self.table.delete(item)
        classe_id = self._classe_id_selectionnee()
        date_jour = self.champ_date.get().strip()
        if not classe_id:
            return
        for ligne in self.db.lister_presences_jour(date_jour, classe_id):
            statut = ligne["statut"] or "—"
            self.table.insert(
                "", "end", iid=ligne["eleve_id"],
                values=(f"{ligne['nom']} {ligne['prenom']}", statut, ligne["remarque"] or ""),
            )

    def _marquer(self, statut):
        selection = self.table.selection()
        if not selection:
            dialogs.informer("Sélection requise", "Sélectionnez un ou plusieurs élèves dans la liste.")
            return
        date_jour = self.champ_date.get().strip()
        remarque = self.champ_remarque.get().strip()
        for eleve_id in selection:
            self.db.enregistrer_presence(int(eleve_id), date_jour, statut, remarque)
        self._rafraichir_liste()

    def _charger_remarque_selection(self):
        selection = self.table.selection()
        if not selection:
            return
        valeurs = self.table.item(selection[0])["values"]
        remarque = valeurs[2] if len(valeurs) > 2 else ""
        if remarque and remarque != "—":
            self.champ_remarque.delete(0, "end")
            self.champ_remarque.insert(0, remarque)
