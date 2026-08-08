"""
theme.py
Palette de couleurs et constantes de style pour toute l'application.
Thème bleu & blanc, design moderne et épuré (mode clair).
"""

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter

# ---------- PALETTE PRINCIPALE ----------
NOIR_CASSE      = "#F4F6FB"   # fond principal (blanc légèrement bleuté)
NOIR_CASSE_2    = "#FFFFFF"   # cartes, panneaux (blanc pur)
BLEU_FONCE      = "#1D4ED8"   # barre latérale, en-têtes (bleu vif)
BLEU_FONCE_2    = "#1E40AF"   # survol / éléments actifs (bleu profond)
OR              = "#2563EB"   # accent principal (titres, icônes, boutons)
OR_CLAIR        = "#3B82F6"   # survol des éléments d'accent
OR_SOMBRE       = "#BFDBFE"   # bordures / teintes secondaires bleues

BLANC_CASSE     = "#111827"   # texte principal (presque noir)
GRIS_TEXTE      = "#6B7280"   # texte secondaire / placeholders

TEXTE_SIDEBAR   = "#FFFFFF"   # texte et icônes de la barre latérale

SUCCES          = "#16A34A"   # confirmations (paiement OK, présent)
DANGER          = "#DC2626"   # alertes (retard, impayé, absent)
AVERTISSEMENT   = "#F59E0B"   # avertissements

# ---------- TYPOGRAPHIE ----------
POLICE_TITRE       = ("TkDefaultFont", 24, "bold")
POLICE_SOUS_TITRE  = ("TkDefaultFont", 16, "bold")
POLICE_TEXTE       = ("TkDefaultFont", 13)
POLICE_PETITE      = ("TkDefaultFont", 11)
POLICE_BOUTON      = ("TkDefaultFont", 13, "bold")
POLICE_LOGO        = ("TkDefaultFont", 20, "bold")

_FAMILLE_POLICE = None


def _famille_police():
    """Choisit la meilleure police disponible (Segoe UI sur Windows, DejaVu/Noto sous Linux)."""
    global _FAMILLE_POLICE
    if _FAMILLE_POLICE is not None:
        return _FAMILLE_POLICE
    familles = set()
    try:
        import tkinter.font as tkfont
        familles = set(tkfont.families())
    except Exception:
        familles = set()
    for nom in ("Segoe UI", "Noto Sans", "DejaVu Sans", "Liberation Sans",
                "Helvetica Neue", "Arial"):
        if nom in familles:
            _FAMILLE_POLICE = nom
            return nom
    _FAMILLE_POLICE = "TkDefaultFont"
    return _FAMILLE_POLICE


def appliquer_theme():
    """A appeler une seule fois au démarrage de l'application."""
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")  # base, on surcharge ensuite par widget
    famille = _famille_police()
    g = globals()
    g["POLICE_TITRE"] = (famille, 24, "bold")
    g["POLICE_SOUS_TITRE"] = (famille, 16, "bold")
    g["POLICE_TEXTE"] = (famille, 13)
    g["POLICE_PETITE"] = (famille, 11)
    g["POLICE_BOUTON"] = (famille, 13, "bold")
    g["POLICE_LOGO"] = (famille, 20, "bold")


# ---------- STYLES REUTILISABLES (dictionnaires d'options) ----------

def centrer_fenetre(fenetre, largeur_min, hauteur_min, marge=40):
    """Centre une fenêtre et la plie aux dimensions de l'écran afin
    qu'aucun élément (bouton...) ne reste hors écran, même sur petit écran."""
    fenetre.update_idletasks()
    largeur = max(fenetre.winfo_reqwidth(), largeur_min)
    hauteur = max(fenetre.winfo_reqheight(), hauteur_min)
    largeur = min(largeur, fenetre.winfo_screenwidth() - marge)
    hauteur = min(hauteur, fenetre.winfo_screenheight() - marge)
    x = max((fenetre.winfo_screenwidth() - largeur) // 2, 0)
    y = max((fenetre.winfo_screenheight() - hauteur) // 2 - 20, 0)
    fenetre.geometry(f"{largeur}x{hauteur}+{x}+{y}")


def style_bouton_principal():
    return dict(
        fg_color=OR,
        hover_color=OR_CLAIR,
        text_color=TEXTE_SIDEBAR,
        font=POLICE_BOUTON,
        corner_radius=10,
        height=38,
        cursor="hand2",
    )


def style_bouton_secondaire():
    return dict(
        fg_color=NOIR_CASSE_2,
        hover_color="#EFF6FF",
        text_color=BLANC_CASSE,
        font=POLICE_BOUTON,
        corner_radius=10,
        height=38,
        border_width=1,
        border_color=OR_SOMBRE,
        cursor="hand2",
    )


def style_bouton_danger():
    return dict(
        fg_color=DANGER,
        hover_color="#B91C1C",
        text_color=TEXTE_SIDEBAR,
        font=POLICE_BOUTON,
        corner_radius=10,
        height=38,
        cursor="hand2",
    )


def style_champ_texte():
    return dict(
        fg_color=NOIR_CASSE_2,
        text_color=BLANC_CASSE,
        placeholder_text_color=GRIS_TEXTE,
        border_color=OR_SOMBRE,
        border_width=1,
        corner_radius=6,
        font=POLICE_TEXTE,
        height=36,
    )


def en_tete(conteneur, titre, sous_titre=None, padx=30, pady=(25, 20)):
    """En-tête homogène : titre principal + sous-titre descriptif."""
    cadre = ctk.CTkFrame(conteneur, fg_color="transparent")
    cadre.pack(fill="x", padx=padx, pady=pady)
    ctk.CTkLabel(
        cadre, text=titre, font=POLICE_TITRE, text_color=OR
    ).pack(anchor="w")
    if sous_titre:
        ctk.CTkLabel(
            cadre, text=sous_titre, font=POLICE_TEXTE, text_color=GRIS_TEXTE
        ).pack(anchor="w", pady=(2, 0))


def style_carte():
    return dict(
        fg_color=NOIR_CASSE_2,
        corner_radius=16,
        border_width=1,
        border_color="#E5E7EB",
    )


# ---------- CARTE AVEC OMBRE PORTÉE ----------

class CarteOmbre(ctk.CTkFrame):
    """Carte blanche avec une ombre portée douce (dégradé flou).

    Les widgets sont à placer dans ``.carte`` ; le conteneur ``CarteOmbre``
    gère lui-même l'ombre et les marges nécessaires.
    """

    _MARGE = 14
    _DECALAGE = 6
    _FLOU = 12

    def __init__(self, parent, corner_radius=16, **style):
        super().__init__(parent, fg_color="transparent")
        self.corner_radius = corner_radius

        self.carte = ctk.CTkFrame(
            self,
            fg_color=style.get("fg_color", NOIR_CASSE_2),
            corner_radius=corner_radius,
            border_width=style.get("border_width", 1),
            border_color=style.get("border_color", "#E5E7EB"),
        )
        m = self._MARGE
        self.carte.pack(
            fill="both", expand=True,
            padx=(m, m + self._DECALAGE),
            pady=(m, m + self._DECALAGE),
        )

        self._fond = ctk.CTkLabel(self, text="")
        self._fond.place(x=0, y=0)
        self._fond.lower()
        self.carte.bind("<Configure>", self._maj_ombre)
        self._maj_ombre()

    def _maj_ombre(self, *_):
        w = self.carte.winfo_width()
        h = self.carte.winfo_height()
        if w <= 4 or h <= 4:
            return
        m = self._MARGE
        img_w, img_h = w + 2 * m, h + 2 * m
        masque = Image.new("L", (img_w, img_h), 0)
        d = ImageDraw.Draw(masque)
        d.rounded_rectangle(
            [m, m, m + w, m + h], radius=self.corner_radius, fill=255
        )
        masque = masque.filter(ImageFilter.GaussianBlur(self._FLOU))
        ombre = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
        ombre.paste((80, 96, 160, 118), (0, 0), masque)
        self._image_ombre = ctk.CTkImage(
            light_image=ombre, dark_image=ombre, size=(img_w, img_h)
        )
        self._fond.configure(image=self._image_ombre)
