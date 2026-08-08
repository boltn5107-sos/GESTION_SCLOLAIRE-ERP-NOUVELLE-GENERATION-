"""
generateur_cles.py
Interface graphique RESERVEE AU FOURNISSEUR : saisie du code
d'installation du client, generation de la licence signee.
NE PAS distribuer avec l'application (contient la cle privee).

Usage :  python generateur_cles.py
Dépendances : customtkinter + cryptography
"""

import os
import customtkinter as ctk

import licence
import licence_outils

NOIR_CASSE = "#F4F6FB"
NOIR_CASSE_2 = "#FFFFFF"
BLEU_FONCE = "#1D4ED8"
BLEU_FONCE_2 = "#1E40AF"
OR = "#2563EB"
OR_CLAIR = "#3B82F6"
OR_SOMBRE = "#BFDBFE"
BLANC_CASSE = "#111827"
GRIS_TEXTE = "#6B7280"
SUCCES = "#16A34A"
DANGER = "#DC2626"
BLANC = "#FFFFFF"


class GenerateurLicences(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Générateur de licences — Fournisseur")
        self.resizable(False, False)
        self.configure(fg_color=NOIR_CASSE)
        self._construire()
        self._centrer()
        self.entry_code.focus_set()
        self.bind("<Escape>", lambda _: self.destroy())

    def _construire(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        carte = ctk.CTkFrame(self, fg_color=NOIR_CASSE_2, corner_radius=16,
                             border_width=1, border_color="#E5E7EB")
        carte.grid(row=0, column=0, padx=36, pady=30, sticky="nsew")
        carte.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(carte, text="Générateur de licences",
                     font=("Segoe UI", 20, "bold"), text_color=OR
                     ).grid(row=0, column=0, pady=(24, 2))
        ctk.CTkLabel(carte, text="Outil réservé au fournisseur.\n"
                                 "Clé privée chargée localement, jamais distribuée.",
                     font=("Segoe UI", 12), text_color=GRIS_TEXTE, justify="center"
                     ).grid(row=1, column=0, pady=(2, 18))

        # Fichier de clé privée
        ctk.CTkLabel(carte, text="Fichier de clé privée",
                     font=("Segoe UI", 11), text_color=GRIS_TEXTE
                     ).grid(row=2, column=0, pady=(0, 4))
        cadre_chemin = ctk.CTkFrame(carte, fg_color="transparent")
        cadre_chemin.grid(row=3, column=0, sticky="ew", padx=40, pady=(0, 4))
        cadre_chemin.grid_columnconfigure(0, weight=1)
        self.entry_chemin_privee = ctk.CTkEntry(
            cadre_chemin, textvariable=ctk.StringVar(value=licence_outils.FICHIER_PRIVEE),
            fg_color=NOIR_CASSE, text_color=BLANC_CASSE,
            border_color=OR_SOMBRE, border_width=1, corner_radius=6,
            font=("Segoe UI", 11), height=34)
        self.entry_chemin_privee.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(cadre_chemin, text="Parcourir", width=92,
                      command=self._parcourir_chemin, fg_color=NOIR_CASSE_2,
                      hover_color="#EFF6FF", text_color=BLANC_CASSE,
                      border_color=OR_SOMBRE, border_width=1,
                      font=("Segoe UI", 11, "bold"), corner_radius=6,
                      height=34, cursor="hand2"
                      ).grid(row=0, column=1, padx=(8, 0))
        self.label_cle_privee = ctk.CTkLabel(
            carte, text="", font=("Segoe UI", 11, "bold"), text_color=DANGER)
        self.label_cle_privee.grid(row=4, column=0, pady=(2, 6))
        ctk.CTkButton(carte, text="Générer la paire de clés",
                      command=self._generer_paire, fg_color=BLEU_FONCE,
                      hover_color=BLEU_FONCE_2, text_color=BLANC,
                      corner_radius=10, height=38, cursor="hand2"
                      ).grid(row=5, column=0, padx=40, pady=(0, 6), sticky="ew")
        ctk.CTkLabel(carte, text="Après génération, collez cle_publique.pem "
                                 "dans PUBLIC_KEY_PEM de licence.py.",
                     font=("Segoe UI", 10), text_color=GRIS_TEXTE, justify="center"
                     ).grid(row=6, column=0, pady=(0, 14))

        # Code + durée
        ctk.CTkLabel(carte, text="Code d'installation du client",
                     font=("Segoe UI", 11), text_color=GRIS_TEXTE
                     ).grid(row=7, column=0)
        self.entry_code = ctk.CTkEntry(
            carte, placeholder_text="ABCDE-FGHIJ-KLMNO-PQRST",
            fg_color=NOIR_CASSE, text_color=BLANC_CASSE,
            border_color=OR_SOMBRE, border_width=1, corner_radius=6,
            font=("Segoe UI", 14, "bold"), justify="center", height=38)
        self.entry_code.grid(row=8, column=0, sticky="ew", padx=40, pady=(6, 10))
        self.entry_code.bind("<Return>", lambda _: self.entry_mois.focus_set())

        ctk.CTkLabel(carte, text="Durée de validité (en mois)",
                     font=("Segoe UI", 11), text_color=GRIS_TEXTE
                     ).grid(row=9, column=0, pady=(4, 0))
        self.entry_mois = ctk.CTkEntry(
            carte, width=90, justify="center",
            fg_color=NOIR_CASSE, text_color=BLANC_CASSE,
            border_color=OR_SOMBRE, border_width=1, corner_radius=6,
            font=("Segoe UI", 13), height=36)
        self.entry_mois.insert(0, "12")
        self.entry_mois.grid(row=10, column=0, pady=(6, 10))
        self.entry_mois.bind("<Return>", lambda _: self._generer())

        ctk.CTkButton(carte, text="Générer la licence", command=self._generer,
                      fg_color=OR, hover_color=OR_CLAIR, text_color=BLANC,
                      font=("Segoe UI", 13, "bold"), corner_radius=10,
                      height=40, cursor="hand2"
                      ).grid(row=11, column=0, sticky="ew", padx=40, pady=(0, 4))

        self.label_erreur = ctk.CTkLabel(carte, text="", font=("Segoe UI", 11),
                                         text_color=DANGER)
        self.label_erreur.grid(row=12, column=0, padx=40, pady=(4, 0))

        # Résultat
        self.cadre_resultat = ctk.CTkFrame(carte, fg_color=NOIR_CASSE,
                                           corner_radius=12,
                                           border_width=1, border_color=OR_SOMBRE)
        ctk.CTkLabel(self.cadre_resultat, text="Licence à envoyer au client :",
                     font=("Segoe UI", 11), text_color=GRIS_TEXTE
                     ).pack(pady=(12, 2))
        self.label_licence = ctk.CTkLabel(
            self.cadre_resultat, text="", font=("Segoe UI", 17, "bold"),
            text_color=OR, wraplength=640)
        self.label_licence.pack(pady=(0, 4), padx=20)
        self.label_validite = ctk.CTkLabel(self.cadre_resultat, text="",
                                           font=("Segoe UI", 12), text_color=SUCCES)
        self.label_validite.pack(pady=(0, 6))
        ctk.CTkButton(self.cadre_resultat, text="Copier la licence",
                      command=self._copier, fg_color=NOIR_CASSE_2,
                      hover_color="#EFF6FF", text_color=BLANC_CASSE,
                      border_color=OR_SOMBRE, border_width=1,
                      font=("Segoe UI", 12, "bold"), corner_radius=10,
                      height=34, cursor="hand2"
                      ).pack(pady=(0, 12))

    def _centrer(self):
        self.update_idletasks()
        largeur = max(self.winfo_reqwidth(), 640)
        hauteur = max(self.winfo_reqheight(), 640)
        x = (self.winfo_screenwidth() - largeur) // 2
        y = (self.winfo_screenheight() - hauteur) // 2 - 20
        self.geometry(f"{largeur}x{hauteur}+{x}+{y}")

    # ------------------------------------------------------------------
    def _chemin_privee(self):
        return self.entry_chemin_privee.get().strip() or licence_outils.FICHIER_PRIVEE

    def _parcourir_chemin(self):
        from tkinter import filedialog
        chemin = filedialog.askopenfilename(
            title="Choisir la clé privée",
            filetypes=[("Fichier PEM", "*.pem"), ("Tous les fichiers", "*.*")],
            initialfile=licence_outils.FICHIER_PRIVEE,
        )
        if chemin:
            self.entry_chemin_privee.delete(0, "end")
            self.entry_chemin_privee.insert(0, chemin)
            self._cle_privee_chargee()

    def _cle_privee_chargee(self):
        chemin = self._chemin_privee()
        try:
            self.cle_privee = licence_outils._charger_cle_privee(chemin)
            self.label_cle_privee.configure(
                text=f"{chemin} — clé chargée", text_color=SUCCES)
            return True
        except FileNotFoundError:
            self.label_cle_privee.configure(
                text=f"{chemin} introuvable — générez la paire", text_color=DANGER)
            return False
        except Exception as e:
            self.label_cle_privee.configure(
                text=f"{chemin} — clé invalide ({e})", text_color=DANGER)
            return False

    def _generer_paire(self):
        chemin_privee = self._chemin_privee()
        chemin_publique = licence_outils._chemin_publique(chemin_privee)
        licence_outils.generer_paire(chemin_privee, chemin_publique)
        self._cle_privee_chargee()
        self.label_erreur.configure(
            text=f"Paire créée : collez {chemin_publique} dans PUBLIC_KEY_PEM de licence.py.")

    def _generer(self):
        if not getattr(self, "cle_privee", None):
            if not self._cle_privee_chargee():
                self.label_erreur.configure(
                    text="Clé privée absente : cliquez d'abord sur « Générer la paire de clés ».")
                return
        code = licence.nettoyer(self.entry_code.get())
        if len(code) != 20:
            self.label_erreur.configure(
                text="Code d'installation invalide (20 caractères attendus).")
            return
        try:
            mois = int(self.entry_mois.get())
            if not 1 <= mois <= 120:
                raise ValueError
        except ValueError:
            self.label_erreur.configure(text="Durée invalide (1 à 120 mois).")
            return

        fin = licence_outils.date_fin_licence(mois)
        code_licence = licence_outils.generer_licence(self.cle_privee, code, fin)

        valide = licence_outils.verifier_localement(code, code_licence,
                                                    cle_privee=self.cle_privee)
        self.label_licence.configure(text=licence.formater(code_licence))
        self.label_validite.configure(
            text=(f"Valable jusqu'au {fin.strftime('%d/%m/%Y')}"
                  + (" — autovérifiée ✔" if valide else "")))
        self.label_erreur.configure(text="")
        self.cadre_resultat.grid(row=13, column=0, sticky="ew", padx=40, pady=(16, 6))
        self._centrer()

    def _copier(self):
        texte = self.label_licence.cget("text")
        if texte:
            self.clipboard_clear()
            self.clipboard_append(texte)


def principal():
    ctk.set_appearance_mode("light")
    app = GenerateurLicences()
    app.after(200, app._cle_privee_chargee)
    app.mainloop()


if __name__ == "__main__":
    principal()
