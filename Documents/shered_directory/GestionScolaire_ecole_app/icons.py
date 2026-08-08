"""
icons.py
Icônes vectorielles dessinées avec Pillow : aucun emoji, aucune ressource
externe. Chaque icône est rendue en haute résolution avec des dégradés
verticaux et des détails épurés, puis redimensionnée pour un rendu net
(anti-aliasing).
"""

import customtkinter as ctk
import math
from PIL import Image, ImageDraw, ImageFont

import theme

# ---------- CONSTANTES ----------
_TAILLE_RENDU = 256    # résolution du rendu (anti-aliasing)
_TAILLE_BASE  = 64.0   # espace de dessin logique

_cache_pil = {}
_cache_ctk = {}


# ---------- OUTILS DE COULEUR ----------

def _couleur_hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def _clair(c, facteur=1.25):
    r, g, b, _ = _couleur_hex(c)
    return "#%02X%02X%02X" % (
        min(255, int(r * facteur)),
        min(255, int(g * facteur)),
        min(255, int(b * facteur)),
    )


def _est_clair(c):
    r, g, b, _ = _couleur_hex(c)
    return (r * 0.3 + g * 0.59 + b * 0.11) > 200


def _detail(c):
    """Couleur de détail : reflet bleu clair sur les teintes claires."""
    return "#BFDBFE" if _est_clair(c) else _clair(c, 1.2)


# ---------- RENDU DES ICÔNES ----------

def _degrade(ctx, forme, c):
    """Remplit la forme (masque) d'un dégradé vertical clair -> base."""
    masque = Image.new("L", (_TAILLE_RENDU, _TAILLE_RENDU), 0)
    ImageDraw.Draw(masque)
    forme(ImageDraw.Draw(masque), ctx.k)

    if _est_clair(c):
        haut = (255, 255, 255)
        bas = _couleur_hex("#BFDBFE")
    else:
        haut = _couleur_hex(_clair(c, 1.3))
        bas = _couleur_hex(c)

    grad = Image.new("RGBA", (_TAILLE_RENDU, _TAILLE_RENDU))
    gd = ImageDraw.Draw(grad)
    for y in range(_TAILLE_RENDU):
        t = y / (_TAILLE_RENDU - 1)
        ligne = tuple(int(haut[i] + (bas[i] - haut[i]) * t) for i in range(3)) + (255,)
        gd.line([(0, y), (_TAILLE_RENDU, y)], fill=ligne)
    ctx.img.paste(grad, (0, 0), masque)


# ---------- DESSIN DES ICÔNES ----------

def _dessiner_diplome(ctx, c):
    """Logo : badge (squircle) avec bonnet de diplômé à l'intérieur."""
    k = ctx.k
    def forme(md, k):
        # Badge arrondi (type icône d'application)
        md.rounded_rectangle([(4 * k, 4 * k), (60 * k, 60 * k)], radius=int(16 * k),
                             outline=255, width=int(3 * k))
        # Bonnet de diplômé (losange) avec sa bande
        md.polygon([(32 * k, 17 * k), (44 * k, 26 * k), (32 * k, 35 * k), (20 * k, 26 * k)], fill=255)
        md.rounded_rectangle([(23 * k, 35 * k), (41 * k, 41 * k)], radius=int(2.5 * k), fill=255)
    _degrade(ctx, forme, c)
    # Bouton du bonnet
    ctx.d.ellipse([(29.5 * k, 21.5 * k), (34.5 * k, 26.5 * k)], fill=_detail(c))
    # Gland (cordon + pompon)
    ctx.d.line([(32 * k, 41 * k), (32 * k, 48 * k)], fill=_detail(c), width=int(2 * k))
    ctx.d.ellipse([(29.5 * k, 48 * k), (34.5 * k, 53 * k)], fill=_detail(c))


def _dessiner_maison(ctx, c):
    """Maison (tableau de bord)."""
    k = ctx.k
    def forme(md, k):
        md.polygon([(4 * k, 30 * k), (32 * k, 10 * k), (60 * k, 30 * k)], fill=255)
        md.rectangle([(14 * k, 30 * k), (50 * k, 58 * k)], fill=255)
        md.rectangle([(26 * k, 42 * k), (38 * k, 58 * k)], fill=0)  # porte
    _degrade(ctx, forme, c)
    ctx.d.rounded_rectangle([(26 * k, 42 * k), (38 * k, 58 * k)], radius=int(2 * k),
                            outline=_detail(c), width=int(1.5 * k))


def _dessiner_eleve(ctx, c):
    """Élève (tête et épaules)."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(22 * k, 8 * k), (42 * k, 28 * k)], fill=255)
        md.pieslice([(6 * k, 30 * k), (58 * k, 64 * k)], 180, 360, fill=255)
    _degrade(ctx, forme, c)


def _dessiner_notes(ctx, c):
    """Page avec lignes (notes)."""
    k = ctx.k
    def forme(md, k):
        md.rounded_rectangle([(16 * k, 6 * k), (48 * k, 58 * k)], radius=int(4 * k), fill=255)
        for y in (22, 30, 38):
            md.rectangle([(22 * k, y * k), (42 * k, y * k + int(2 * k))], fill=0)
        md.rectangle([(22 * k, 46 * k), (34 * k, 46 * k + int(2 * k))], fill=0)
    _degrade(ctx, forme, c)


def _dessiner_calendrier(ctx, c):
    """Calendrier (présences)."""
    k = ctx.k
    def forme(md, k):
        md.rounded_rectangle([(10 * k, 18 * k), (54 * k, 58 * k)], radius=int(4 * k), fill=255)
        md.rectangle([(10 * k, 18 * k), (54 * k, 27 * k)], fill=0)  # bandeau
        for y in (32, 42, 52):
            md.rectangle([(12 * k, y * k), (52 * k, y * k + int(2 * k))], fill=0)
        for x in (26, 40):
            md.rectangle([(x * k, 30 * k), (x * k + int(2 * k), 58 * k)], fill=0)
    _degrade(ctx, forme, c)
    ctx.d.rounded_rectangle([(16 * k, 8 * k), (24 * k, 20 * k)], radius=int(3 * k),
                            outline=_detail(c), width=int(2.5 * k))
    ctx.d.rounded_rectangle([(40 * k, 8 * k), (48 * k, 20 * k)], radius=int(3 * k),
                            outline=_detail(c), width=int(2.5 * k))


def _dessiner_paiement(ctx, c):
    """Pièce de monnaie (paiements)."""
    k = ctx.k
    police = ImageFont.load_default(size=int(38 * k))
    def forme(md, k):
        md.ellipse([(6 * k, 6 * k), (58 * k, 58 * k)], fill=255)
        md.ellipse([(15 * k, 15 * k), (49 * k, 49 * k)], fill=0)  # anneau
        md.text((32 * k, 32 * k), "$", font=police, fill=255, anchor="mm")
    _degrade(ctx, forme, c)
    ctx.d.ellipse([(15 * k, 15 * k), (49 * k, 49 * k)], outline=_detail(c), width=int(2 * k))


def _dessiner_horloge(ctx, c):
    """Horloge (emploi du temps)."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(8 * k, 8 * k), (56 * k, 56 * k)], fill=255)
        md.rectangle([(30.5 * k, 20 * k), (33.5 * k, 33 * k)], fill=0)  # aiguille haute
        md.rectangle([(32 * k, 30 * k), (43 * k, 33 * k)], fill=0)      # aiguille droite
        md.ellipse([(29.5 * k, 29.5 * k), (34.5 * k, 34.5 * k)], fill=0)
    _degrade(ctx, forme, c)


def _dessiner_ecole(ctx, c):
    """École (classes & matières)."""
    k = ctx.k
    def forme(md, k):
        md.polygon([(6 * k, 32 * k), (32 * k, 16 * k), (58 * k, 32 * k)], fill=255)
        md.rectangle([(10 * k, 32 * k), (54 * k, 58 * k)], fill=255)
        md.rectangle([(26 * k, 44 * k), (38 * k, 58 * k)], fill=0)      # porte
        md.rectangle([(16 * k, 38 * k), (22 * k, 43 * k)], fill=0)      # fenêtre
        md.rectangle([(42 * k, 38 * k), (48 * k, 43 * k)], fill=0)      # fenêtre
        md.rectangle([(30 * k, 10 * k), (34 * k, 16 * k)], fill=0)      # mât (dans le toit)
    _degrade(ctx, forme, c)
    ctx.d.line([(32 * k, 16 * k), (32 * k, 8 * k)], fill=_detail(c), width=int(2.5 * k))
    ctx.d.polygon([(32 * k, 8 * k), (45 * k, 12 * k), (32 * k, 17 * k)], fill=_detail(c))


def _dessiner_croix(ctx, c):
    """Croix (absents) : pastille avec croix."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(8 * k, 8 * k), (56 * k, 56 * k)], fill=255)
        md.line([(22 * k, 22 * k), (42 * k, 42 * k)], fill=0, width=int(6 * k))
        md.line([(42 * k, 22 * k), (22 * k, 42 * k)], fill=0, width=int(6 * k))
    _degrade(ctx, forme, c)


def _dessiner_cadenas(ctx, c):
    """Cadenas (sécurité)."""
    k = ctx.k
    def forme(md, k):
        md.rounded_rectangle([(12 * k, 26 * k), (52 * k, 58 * k)],
                             radius=int(5 * k), fill=255)
        md.ellipse([(19 * k, 30 * k), (45 * k, 50 * k)], fill=0)  # trou de serrure
        md.rectangle([(29.5 * k, 36 * k), (34.5 * k, 46 * k)], fill=0)  # encoche clé
    _degrade(ctx, forme, c)
    ctx.d.arc([(16 * k, 8 * k), (48 * k, 40 * k)], start=180, end=360,
              fill=_detail(c), width=int(4 * k))


def _dessiner_email(ctx, c):
    """Enveloppe (contact)."""
    k = ctx.k
    def forme(md, k):
        md.rounded_rectangle([(6 * k, 18 * k), (58 * k, 46 * k)],
                             radius=int(4 * k), fill=255)
    _degrade(ctx, forme, c)
    ctx.d.polygon([(6 * k, 18 * k), (32 * k, 34 * k), (58 * k, 18 * k)],
                  outline=_detail(c), width=int(2 * k))


def _dessiner_parametres(ctx, c):
    """Engrenage (paramètres)."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(14 * k, 14 * k), (50 * k, 50 * k)], fill=255)
        cx = cy = 32.0 * k
        for i in range(8):
            angle = math.radians(i * 45)
            x = cx + 21.0 * k * math.cos(angle)
            y = cy + 21.0 * k * math.sin(angle)
            pts = []
            for dx, dy in ((-4.0 * k, -6.5 * k), (4.0 * k, -6.5 * k),
                           (4.0 * k, 6.5 * k), (-4.0 * k, 6.5 * k)):
                px = x + dx * math.cos(angle) - dy * math.sin(angle)
                py = y + dx * math.sin(angle) + dy * math.cos(angle)
                pts.append((px, py))
            md.polygon(pts, fill=255)
    _degrade(ctx, forme, c)
    ctx.d.ellipse([(26.5 * k, 26.5 * k), (37.5 * k, 37.5 * k)], fill=_detail(c))


def _dessiner_info(ctx, c):
    """Information : « i » dans un cercle."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(8 * k, 8 * k), (56 * k, 56 * k)], fill=255)
    _degrade(ctx, forme, c)
    ctx.d.ellipse([(29.5 * k, 14 * k), (34.5 * k, 19 * k)], fill=_detail(c))
    ctx.d.rounded_rectangle([(30.5 * k, 24 * k), (33.5 * k, 44 * k)],
                           radius=int(1.5 * k), fill=_detail(c))


def _dessiner_alerte(ctx, c):
    """Avertissement : triangle avec point d'exclamation."""
    k = ctx.k
    def forme(md, k):
        md.polygon([(32 * k, 8 * k), (58 * k, 54 * k), (6 * k, 54 * k)], fill=255)
    _degrade(ctx, forme, c)
    ctx.d.rounded_rectangle([(30 * k, 24 * k), (34 * k, 40 * k)],
                           radius=int(2 * k), fill=_detail(c))
    ctx.d.ellipse([(29.5 * k, 46 * k), (34.5 * k, 51 * k)], fill=_detail(c))


def _dessiner_question(ctx, c):
    """Question : point d'interrogation dans un cercle."""
    k = ctx.k
    police = ImageFont.load_default(size=int(38 * k))
    def forme(md, k):
        md.ellipse([(8 * k, 8 * k), (56 * k, 56 * k)], fill=255)
        md.text((32 * k, 32 * k), "?", font=police, fill=0, anchor="mm")
    _degrade(ctx, forme, c)


def _dessiner_valider(ctx, c):
    """Succès : coche dans un cercle."""
    k = ctx.k
    def forme(md, k):
        md.ellipse([(8 * k, 8 * k), (56 * k, 56 * k)], fill=255)
    _degrade(ctx, forme, c)
    ctx.d.line([(17 * k, 32 * k), (27 * k, 43 * k)], fill=_detail(c), width=int(5 * k))
    ctx.d.line([(27 * k, 43 * k), (47 * k, 20 * k)], fill=_detail(c), width=int(5 * k))


DESSINS = {
    "diplome": _dessiner_diplome,
    "maison": _dessiner_maison,
    "eleve": _dessiner_eleve,
    "notes": _dessiner_notes,
    "calendrier": _dessiner_calendrier,
    "paiement": _dessiner_paiement,
    "horloge": _dessiner_horloge,
    "ecole": _dessiner_ecole,
    "croix": _dessiner_croix,
    "cadenas": _dessiner_cadenas,
    "email": _dessiner_email,
    "parametres": _dessiner_parametres,
    "info": _dessiner_info,
    "alerte": _dessiner_alerte,
    "erreur": _dessiner_croix,
    "question": _dessiner_question,
    "valider": _dessiner_valider,
}


# ---------- ACCÈS PUBLIC ----------

class _Ctx:
    __slots__ = ("img", "d", "k")

    def __init__(self, img, d, k):
        self.img = img
        self.d = d
        self.k = k


def _obtenir_pil(nom, taille, couleur):
    cle = (nom, taille, couleur)
    if cle not in _cache_pil:
        img = Image.new("RGBA", (_TAILLE_RENDU, _TAILLE_RENDU), (0, 0, 0, 0))
        ctx = _Ctx(img, ImageDraw.Draw(img), _TAILLE_RENDU / _TAILLE_BASE)
        DESSINS[nom](ctx, couleur)
        _cache_pil[cle] = img.resize((taille, taille), Image.LANCZOS)
    return _cache_pil[cle]


def icone(nom, taille, couleur=None):
    """Renvoie une CTkImage utilisable dans CTkLabel / CTkButton."""
    couleur = couleur or theme.OR
    cle = (nom, taille, couleur)
    if cle not in _cache_ctk:
        img = _obtenir_pil(nom, taille, couleur)
        _cache_ctk[cle] = ctk.CTkImage(light_image=img, dark_image=img, size=(taille, taille))
    return _cache_ctk[cle]


def vider_cache():
    """Vide le cache d'icônes (à appeler après avoir fermé une fenêtre) :
    évite que des images liées à une ancienne fenêtre ne soient réutilisées."""
    _cache_pil.clear()
    _cache_ctk.clear()
