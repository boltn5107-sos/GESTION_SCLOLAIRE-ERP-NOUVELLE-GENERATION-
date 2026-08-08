"""
dialogs.py
Boîtes de dialogue thématiques (remplacement des messagebox tkinter).
Fenêtres modales au style de l'application : icône, titre, message
et boutons homogènes. Les fonctions publiques bloquent jusqu'à la
fermeture, comme messagebox.*.
"""

import os
import sys
import traceback
import tkinter
import tkinter.messagebox
import customtkinter as ctk

import icons
import theme


def _racine(maitre):
    """Renvoie (fenêtre_parent, temporaire). Utilise la racine par défaut
    de Tk, sinon la fenêtre maître, sinon crée une racine cachée temporaire."""
    if maitre is not None:
        try:
            toplevel = maitre.winfo_toplevel()
            if toplevel.winfo_exists():
                return toplevel, False
        except Exception:
            pass
    racine = tkinter._get_default_root(create=False)
    if racine is not None:
        try:
            if racine.winfo_exists():
                return racine, False
        except Exception:
            pass
    racine = ctk.CTk()
    racine.withdraw()
    return racine, True


# ---------- FENÊTRE DE DIALOGUE ----------

_TYPES = {
    "info": ("info", theme.OR),
    "succes": ("valider", theme.SUCCES),
    "avertir": ("alerte", theme.AVERTISSEMENT),
    "erreur": ("erreur", theme.DANGER),
    "question": ("question", theme.OR),
}


class BoiteDialogue(ctk.CTkToplevel):
    """Fenêtre modale : icône + titre + message + boutons."""

    def __init__(self, maitre, titre, message, type_="info",
                 bouton_ok="OK", bouton_annuler=None):
        super().__init__(maitre)
        self._resultat = False
        self.title(titre)
        self.resizable(False, False)
        self.configure(fg_color=theme.NOIR_CASSE)
        if maitre is not None:
            try:
                self.transient(maitre)
            except Exception:
                pass
        try:
            self.grab_set()
        except Exception:
            self.after(1, self._tenter_grab)
        self._construire(titre, message, type_, bouton_ok, bouton_annuler)
        self._centrer()
        self.protocol("WM_DELETE_WINDOW", self._fermer)
        self.bind("<Escape>", lambda _: self._fermer())

    def _tenter_grab(self):
        try:
            self.grab_set()
        except Exception:
            pass

    def _construire(self, titre, message, type_, bouton_ok, bouton_annuler):
        icone_nom, couleur = _TYPES.get(type_, _TYPES["info"])

        carte = ctk.CTkFrame(
            self, fg_color=theme.NOIR_CASSE_2, corner_radius=16,
            border_width=1, border_color="#E5E7EB",
        )
        carte.pack(padx=24, pady=24)

        ligne = ctk.CTkFrame(carte, fg_color="transparent")
        ligne.pack(fill="x", padx=24, pady=(20, 10))

        ctk.CTkLabel(
            ligne, text="", image=icons.icone(icone_nom, 46, couleur)
        ).pack(side="left", padx=(0, 16))

        cadre_texte = ctk.CTkFrame(ligne, fg_color="transparent")
        cadre_texte.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            cadre_texte, text=titre, font=theme.POLICE_SOUS_TITRE,
            text_color=theme.BLANC_CASSE, justify="left", anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            cadre_texte, text=message, font=theme.POLICE_TEXTE,
            text_color=theme.GRIS_TEXTE, justify="left", anchor="w",
            wraplength=300,
        ).pack(anchor="w", pady=(4, 0))

        boutons = ctk.CTkFrame(carte, fg_color="transparent")
        boutons.pack(fill="x", padx=24, pady=(6, 20))

        if bouton_ok:
            ctk.CTkButton(
                boutons, text=bouton_ok, command=self._valider,
                **theme.style_bouton_principal()
            ).pack(side="right")
        if bouton_annuler:
            ctk.CTkButton(
                boutons, text=bouton_annuler, command=self._fermer,
                **theme.style_bouton_secondaire()
            ).pack(side="right", padx=(8, 0))

        self.bind("<Return>", lambda _: self._valider())

    def _centrer(self):
        theme.centrer_fenetre(self, 460, 200)

    def _valider(self):
        try:
            self._resultat = True
            self.destroy()
        except Exception:
            pass

    def _fermer(self):
        try:
            self._resultat = False
            self.destroy()
        except Exception:
            pass


# ---------- FONCTIONS PUBLIQUES ----------

def _log_erreur():
    """Écrit la trace de l'erreur à côté du programme (diagnostic)."""
    try:
        base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.getcwd()
        with open(os.path.join(base, "erreur_dialogue.log"), "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
    except Exception:
        pass


def _montrer(titre, message, maitre, type_, bouton_ok, bouton_annuler):
    try:
        racine, temporaire = _racine(maitre)
        dlg = BoiteDialogue(racine, titre, message, type_=type_,
                            bouton_ok=bouton_ok, bouton_annuler=bouton_annuler)
        try:
            dlg.lift()
            dlg.focus_force()
        except Exception:
            pass
        dlg.wait_window()
        return dlg._resultat
    except Exception:
        _log_erreur()
        if bouton_annuler:
            return tkinter.messagebox.askyesno(titre, message)
        if type_ == "avertir":
            tkinter.messagebox.showwarning(titre, message)
        elif type_ == "erreur":
            tkinter.messagebox.showerror(titre, message)
        else:
            tkinter.messagebox.showinfo(titre, message)
        return False
    finally:
        if "temporaire" in locals() and temporaire:
            try:
                racine.destroy()
            except Exception:
                pass


def informer(titre, message, maitre=None):
    """Information simple (remplace messagebox.showinfo)."""
    _montrer(titre, message, maitre, "info", "OK", None)


def succes(titre, message, maitre=None):
    """Confirmation d'opération réussie."""
    _montrer(titre, message, maitre, "succes", "OK", None)


def avertir(titre, message, maitre=None):
    """Avertissement (remplace messagebox.showwarning)."""
    _montrer(titre, message, maitre, "avertir", "OK", None)


def erreur(titre, message, maitre=None):
    """Erreur (remplace messagebox.showerror)."""
    _montrer(titre, message, maitre, "erreur", "OK", None)


def confirmer(titre, message, maitre=None, bouton_ok="Confirmer",
              bouton_annuler="Annuler"):
    """Confirmation oui/non (remplace messagebox.askyesno)."""
    return _montrer(titre, message, maitre, "question",
                    bouton_ok, bouton_annuler)
