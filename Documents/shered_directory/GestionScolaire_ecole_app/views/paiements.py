"""
views/paiements.py
Suivi des paiements de frais scolaires, avec solde restant dû par élève.
"""

import customtkinter as ctk
from tkinter import ttk
from datetime import date
import theme
import dialogs
from views.eleves import styliser_treeview

MODES_PAIEMENT = ["Espèces", "Virement", "Mobile Money", "Chèque"]
TYPES_PAIEMENT = ["Inscription", "Scolarité", "Cantine", "Transport", "Autre"]


class VuePaiements(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent, fg_color=theme.NOIR_CASSE)
        self.db = db
        self.app = app
        styliser_treeview()
        self.eleve_selectionne_id = None
        self.paiement_en_edition = None
        self._construire()

    def _construire(self):
        theme.en_tete(
            self, "Paiements & frais scolaires",
            "Suivi des paiements et des frais par élève.",
        )

        corps = ctk.CTkFrame(self, fg_color="transparent")
        corps.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        corps.grid_columnconfigure(0, weight=1)
        corps.grid_columnconfigure(1, weight=2)
        corps.grid_rowconfigure(0, weight=1)

        # Colonne gauche : liste des élèves
        cadre_gauche = theme.CarteOmbre(corps)
        cadre_gauche.grid(row=0, column=0, sticky="nswe", padx=(0, 12))
        cadre_gauche = cadre_gauche.carte

        ctk.CTkLabel(cadre_gauche, text="Choisir un élève", font=theme.POLICE_SOUS_TITRE,
                     text_color=theme.BLANC_CASSE).pack(anchor="w", padx=15, pady=(15, 8))

        self.champ_recherche = ctk.CTkEntry(
            cadre_gauche, placeholder_text="Rechercher...", **theme.style_champ_texte()
        )
        self.champ_recherche.pack(fill="x", padx=15, pady=(0, 10))
        self.champ_recherche.bind("<KeyRelease>", lambda e: self._rafraichir_eleves())

        self.liste_eleves = ttk.Treeview(
            cadre_gauche, columns=("nom",), show="headings", style="Perso.Treeview", height=18
        )
        self.liste_eleves.heading("nom", text="Nom complet")
        self.liste_eleves.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.liste_eleves.bind("<<TreeviewSelect>>", lambda e: self._selectionner_eleve())

        # Colonne droite : détail paiements
        self.cadre_droit = theme.CarteOmbre(corps)
        self.cadre_droit.grid(row=0, column=1, sticky="nswe", padx=(12, 0))
        self.cadre_droit = self.cadre_droit.carte
        self._construire_zone_vide()

        self._rafraichir_eleves()

    def _rafraichir_eleves(self):
        for item in self.liste_eleves.get_children():
            self.liste_eleves.delete(item)
        recherche = self.champ_recherche.get()
        for e in self.db.lister_eleves(recherche):
            self.liste_eleves.insert("", "end", iid=e["id"], values=(f"{e['nom']} {e['prenom']}",))

    def _selectionner_eleve(self):
        selection = self.liste_eleves.selection()
        if not selection:
            return
        self.eleve_selectionne_id = int(selection[0])
        self._construire_zone_paiements()

    def _construire_zone_vide(self):
        for w in self.cadre_droit.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.cadre_droit, text="Sélectionnez un élève à gauche pour voir ou enregistrer ses paiements.",
            font=theme.POLICE_TEXTE, text_color=theme.GRIS_TEXTE
        ).pack(expand=True, padx=30, pady=30)

    def _construire_zone_paiements(self):
        for w in self.cadre_droit.winfo_children():
            w.destroy()
        self.paiement_en_edition = None

        eleve = self.db.obtenir_eleve(self.eleve_selectionne_id)
        ctk.CTkLabel(
            self.cadre_droit, text=f"Paiements de {eleve['nom']} {eleve['prenom']}",
            font=theme.POLICE_SOUS_TITRE, text_color=theme.BLANC_CASSE
        ).pack(anchor="w", padx=15, pady=(15, 5))

        # Résumé frais / payé / solde / avance
        s = self.db.solde_eleve(self.eleve_selectionne_id)

        resume = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        resume.pack(fill="x", padx=15, pady=(0, 10))
        self._mini_stat(
            resume, "Frais total",
            f"{s['frais']:,.0f}" if s["frais_definis"] else "Non défini",
        )
        self._mini_stat(resume, "Total payé", f"{s['paye']:,.0f}")
        if s["frais_definis"]:
            self._mini_stat(
                resume, "Solde restant", f"{s['reste']:,.0f}",
                couleur=theme.DANGER if s["reste"] > 0 else theme.SUCCES,
            )
            if s["avance"] > 0:
                self._mini_stat(resume, "Avance", f"{s['avance']:,.0f}", couleur=theme.OR)
        else:
            self._mini_stat(
                resume, "Solde restant", "Non défini", couleur=theme.GRIS_TEXTE,
            )

        # Formulaire d'ajout de paiement
        formulaire = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        formulaire.pack(fill="x", padx=15, pady=(5, 15))

        self.champ_montant = ctk.CTkEntry(formulaire, placeholder_text="Montant", width=110,
                                           **theme.style_champ_texte())
        self.champ_montant.grid(row=0, column=0, padx=(0, 8), pady=4)

        self.combo_type_paiement = ctk.CTkComboBox(
            formulaire, values=TYPES_PAIEMENT, width=140,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_type_paiement.set(TYPES_PAIEMENT[1])
        self.combo_type_paiement.grid(row=0, column=1, padx=8, pady=4)

        self.combo_mode = ctk.CTkComboBox(
            formulaire, values=MODES_PAIEMENT, width=140,
            fg_color=theme.NOIR_CASSE_2, border_color=theme.OR_SOMBRE,
            button_color=theme.BLEU_FONCE, text_color=theme.BLANC_CASSE,
            dropdown_fg_color=theme.NOIR_CASSE_2,
        )
        self.combo_mode.set(MODES_PAIEMENT[0])
        self.combo_mode.grid(row=0, column=2, padx=8, pady=4)

        self.bouton_enregistrer_paiement = ctk.CTkButton(
            formulaire, text="Enregistrer", command=self._ajouter_paiement, width=110,
            **theme.style_bouton_principal()
        )
        self.bouton_enregistrer_paiement.grid(row=0, column=3, padx=(8, 0), pady=4)

        self.champ_date_paiement = ctk.CTkEntry(
            formulaire, placeholder_text="AAAA-MM-JJ", width=120, **theme.style_champ_texte()
        )
        self.champ_date_paiement.insert(0, date.today().isoformat())
        self.champ_date_paiement.grid(row=1, column=0, padx=(0, 8), pady=4)

        self.champ_remarque = ctk.CTkEntry(
            formulaire, placeholder_text="Remarque (optionnelle)", width=270,
            **theme.style_champ_texte()
        )
        self.champ_remarque.grid(row=1, column=1, columnspan=2, padx=8, pady=4)

        # Historique
        self.table = ttk.Treeview(
            self.cadre_droit, columns=("date", "type", "montant", "mode", "remarque"),
            show="headings", style="Perso.Treeview", height=11
        )
        for col, texte in [("date", "Date"), ("type", "Type"),
                           ("montant", "Montant"), ("mode", "Mode"), ("remarque", "Remarque")]:
            self.table.heading(col, text=texte)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        barre_boutons = ctk.CTkFrame(self.cadre_droit, fg_color="transparent")
        barre_boutons.pack(fill="x", padx=15, pady=(0, 15))
        ctk.CTkButton(
            barre_boutons, text="Supprimer le paiement sélectionné",
            command=self._supprimer_paiement, **theme.style_bouton_danger()
        ).pack(side="right")
        ctk.CTkButton(
            barre_boutons, text="Modifier", command=self._modifier_paiement,
            **theme.style_bouton_secondaire()
        ).pack(side="right", padx=(0, 8))

        self._rafraichir_paiements()

    def _mini_stat(self, parent, titre, valeur, couleur=None):
        cadre = ctk.CTkFrame(parent, fg_color=theme.NOIR_CASSE, corner_radius=8)
        cadre.pack(side="left", padx=(0, 10), fill="x", expand=True)
        ctk.CTkLabel(cadre, text=valeur, font=theme.POLICE_SOUS_TITRE,
                     text_color=couleur or theme.OR).pack(pady=(10, 0), padx=12)
        ctk.CTkLabel(cadre, text=titre, font=theme.POLICE_PETITE,
                     text_color=theme.GRIS_TEXTE).pack(pady=(0, 10), padx=12)

    def _ajouter_paiement(self):
        try:
            montant = float(self.champ_montant.get().replace(",", "."))
        except ValueError:
            dialogs.avertir("Montant invalide", "Veuillez entrer un montant numérique.")
            return
        if montant <= 0:
            dialogs.avertir("Montant invalide", "Le montant doit être supérieur à zéro.")
            return
        data = {
            "eleve_id": self.eleve_selectionne_id,
            "montant": montant,
            "type_paiement": self.combo_type_paiement.get(),
            "date_paiement": self.champ_date_paiement.get().strip() or date.today().isoformat(),
            "mode_paiement": self.combo_mode.get(),
            "remarque": self.champ_remarque.get().strip(),
        }
        if self.paiement_en_edition:
            self.db.modifier_paiement(self.paiement_en_edition, data)
        else:
            self.db.ajouter_paiement(data)
        self._construire_zone_paiements()  # recharge pour mettre à jour le solde

    def _modifier_paiement(self):
        selection = self.table.selection()
        if not selection:
            if self.paiement_en_edition:
                self._annuler_edition_paiement()
            return
        paiement_id = int(selection[0])
        for p in self.db.lister_paiements_eleve(self.eleve_selectionne_id):
            if p["id"] == paiement_id:
                self.champ_montant.delete(0, "end")
                self.champ_montant.insert(0, str(p["montant"]))
                self.combo_type_paiement.set(p["type_paiement"])
                self.combo_mode.set(p["mode_paiement"])
                self.champ_date_paiement.delete(0, "end")
                self.champ_date_paiement.insert(0, p["date_paiement"])
                self.champ_remarque.delete(0, "end")
                self.champ_remarque.insert(0, p["remarque"] or "")
        self.paiement_en_edition = paiement_id
        self.bouton_enregistrer_paiement.configure(text="Enregistrer les modifications")
        self.champ_montant.focus_set()

    def _annuler_edition_paiement(self):
        self.paiement_en_edition = None
        self.bouton_enregistrer_paiement.configure(text="Enregistrer")
        self.champ_montant.delete(0, "end")
        self.combo_type_paiement.set(TYPES_PAIEMENT[1])
        self.combo_mode.set(MODES_PAIEMENT[0])
        self.champ_date_paiement.delete(0, "end")
        self.champ_date_paiement.insert(0, date.today().isoformat())
        self.champ_remarque.delete(0, "end")

    def _rafraichir_paiements(self):
        for item in self.table.get_children():
            self.table.delete(item)
        for p in self.db.lister_paiements_eleve(self.eleve_selectionne_id):
            self.table.insert(
                "", "end", iid=p["id"],
                values=(p["date_paiement"], p["type_paiement"], f"{p['montant']:,.0f}",
                        p["mode_paiement"], p["remarque"] or ""),
            )

    def _supprimer_paiement(self):
        selection = self.table.selection()
        if not selection:
            return
        if dialogs.confirmer("Confirmation", "Supprimer ce paiement ?"):
            self.db.supprimer_paiement(int(selection[0]))
            self._construire_zone_paiements()
