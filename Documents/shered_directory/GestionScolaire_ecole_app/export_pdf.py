"""
export_pdf.py
Génération de fichiers PDF simples avec Pillow (aucune dépendance
supplémentaire). Les pages sont rendues en image haute résolution
puis enregistrées au format PDF multi-pages.
"""

import os
import subprocess
import sys
from datetime import date

from PIL import Image, ImageDraw, ImageFont

# A4 à ~200 ppp
PAGE_W = 1654
PAGE_H = 2339
MARGE = 120

COULEUR_ENTETE = "#1D4ED8"
COULEUR_ACCENT = "#2563EB"
COULEUR_ALT = "#F2F0EA"
COULEUR_TEXTE = "#1B1B1D"
COULEUR_LABEL = "#6B7280"

_POLICES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
]


def _police(taille):
    for chemin in _POLICES:
        try:
            return ImageFont.truetype(chemin, taille)
        except Exception:
            continue
    return ImageFont.load_default(size=taille)


def _nouvelle_page():
    img = Image.new("RGB", (PAGE_W, PAGE_H), "#FFFFFF")
    return img, ImageDraw.Draw(img)


def _largeur_texte(d, texte, police):
    boite = d.textbbox((0, 0), texte, font=police)
    return boite[2] - boite[0]


def _ecrire_cellule(d, texte, police, x, y, largeur_max):
    if _largeur_texte(d, texte, police) > largeur_max:
        while len(texte) > 1 and _largeur_texte(d, texte + "...", police) > largeur_max:
            texte = texte[:-1]
        texte += "..."
    d.text((x, y), texte, font=police, fill=COULEUR_TEXTE)


def exporter_tableau(chemin, titre, colonnes, lignes, sous_titre=""):
    """Génère un PDF avec un titre et un tableau simple."""
    nb_colonnes = len(colonnes)
    largeur_utile = PAGE_W - 2 * MARGE
    largeur_col = largeur_utile // nb_colonnes

    pages = []
    img, d = _nouvelle_page()
    y = MARGE

    d.text((MARGE, y), titre, font=_police(48), fill=COULEUR_ENTETE)
    y += 80
    if sous_titre:
        d.text((MARGE, y), sous_titre, font=_police(26), fill=COULEUR_TEXTE)
        y += 55
    y += 30

    d.rectangle([MARGE, y, PAGE_W - MARGE, y + 56], fill=COULEUR_ENTETE)
    x = MARGE + 12
    police_entete = _police(26)
    for col in colonnes:
        d.text((x, y + 10), str(col), font=police_entete, fill="#FFFFFF")
        x += largeur_col
    y += 56

    police_cellule = _police(22)
    for idx, ligne in enumerate(lignes):
        if y > PAGE_H - MARGE - 60:
            pages.append(img)
            img, d = _nouvelle_page()
            y = MARGE
        if idx % 2 == 0:
            d.rectangle([MARGE, y, PAGE_W - MARGE, y + 48], fill=COULEUR_ALT)
        x = MARGE + 12
        for cell in ligne:
            _ecrire_cellule(d, str(cell), police_cellule, x, y + 8, largeur_col - 24)
            x += largeur_col
        y += 48

    pages.append(img)
    pages[0].save(chemin, "PDF", save_all=True, append_images=pages[1:], resolution=200.0)


def _nom_fichier_sur(nom):
    """Nettoie un nom pour l'utiliser comme nom de fichier."""
    for c in '\\/:*?"<>|':
        nom = nom.replace(c, "_")
    return nom.strip() or "eleve"


def _appreciation(moyenne):
    """Traduit une moyenne /20 en appréciation (échelle sénégalaise)."""
    if moyenne is None:
        return ""
    if moyenne >= 18:
        return "Excellent"
    if moyenne >= 16:
        return "Très Bien"
    if moyenne >= 14:
        return "Bien"
    if moyenne >= 12:
        return "Assez Bien"
    if moyenne >= 10:
        return "Passable"
    if moyenne >= 8:
        return "Insuffisant"
    if moyenne >= 5:
        return "Très Insuffisant"
    if moyenne >= 3:
        return "Médiocre"
    return "Très Médiocre"


def _texte_centre(d, texte, y, police, remplissage):
    x = (PAGE_W - _largeur_texte(d, texte, police)) // 2
    d.text((x, y), texte, font=police, fill=remplissage)


def _moy_coef(n):
    """Renvoie note ramenée sur 20 multipliée par le coefficient."""
    note = n["note"] or 0
    sur = n["note_sur"] or 20
    coef = n["coefficient"] or 1
    return round((note / sur) * 20 * coef, 2)


def _pages_bulletin(nom_eleve, matricule, classe_nom, notes, moyenne,
                    annee_scolaire="", date_generation=None, infos=None,
                    nom_ecole="ECOLE +"):
    """Génère les pages (une ou plusieurs) du bulletin d'un élève, suivant
    la structure standard des bulletins de notes au Sénégal."""
    infos = infos or {}
    if date_generation is None:
        date_generation = date.today()
    date_texte = date_generation.strftime("%d/%m/%Y")

    date_naissance = infos.get("date_naissance", "")
    if date_naissance:
        try:
            date_naissance = date.fromisoformat(date_naissance).strftime("%d/%m/%Y")
        except ValueError:
            pass
    effectif = infos.get("effectif")
    moyenne_classe = infos.get("moyenne_classe")
    rang = infos.get("rang")
    stats_presences = infos.get("stats_presences") or {}

    pages = []
    img, d = _nouvelle_page()
    y = MARGE

    # --- En-tête officiel ---
    _texte_centre(d, "RÉPUBLIQUE DU SÉNÉGAL", y, _police(24), COULEUR_TEXTE)
    y += 38
    _texte_centre(d, nom_ecole, y, _police(42), COULEUR_ACCENT)
    y += 56
    _texte_centre(d, f"Année scolaire : {annee_scolaire or '—'}",
                  y, _police(30), COULEUR_TEXTE)
    y += 52
    _texte_centre(d, "BULLETIN DE NOTES", y, _police(52), COULEUR_ENTETE)
    y += 84
    d.line([MARGE, y, PAGE_W - MARGE, y], fill=COULEUR_ENTETE, width=3)
    y += 36

    # --- Identité de l'élève (deux colonnes) ---
    x_l1, x_v1 = MARGE, MARGE + 230
    x_l2, x_v2 = PAGE_W // 2 + 50, PAGE_W // 2 + 280
    police_label, police_valeur = _police(26), _police(28)

    def _paire(label1, valeur1, label2, valeur2):
        nonlocal y
        d.text((x_l1, y), label1, font=police_label, fill=COULEUR_LABEL)
        d.text((x_v1, y), valeur1, font=police_valeur, fill=COULEUR_TEXTE)
        if label2:
            d.text((x_l2, y), label2, font=police_label, fill=COULEUR_LABEL)
            d.text((x_v2, y), valeur2, font=police_valeur, fill=COULEUR_TEXTE)
        y += 42

    _paire("Élève :", nom_eleve, "Matricule :", matricule)
    _paire("Classe :", classe_nom, "Né(e) le :", date_naissance or "—")
    _paire("Effectif :", f"{effectif} élèves" if effectif else "—",
           "Moyenne classe :", f"{moyenne_classe}/20" if moyenne_classe is not None else "—")
    _paire("Date d'édition :", date_texte, "", "")
    y += 18

    # --- Tableau des notes ---
    colonnes = [("Matière", 360), ("Trimestre", 205), ("Type", 250),
                ("Note", 190), ("Coef.", 145), ("Moy×Coef.", 250)]

    def _entete_table(y_pos):
        d.rectangle([MARGE, y_pos, PAGE_W - MARGE, y_pos + 56], fill=COULEUR_ENTETE)
        x = MARGE + 12
        for nom, largeur in colonnes:
            d.text((x, y_pos + 10), nom, font=_police(26), fill="#FFFFFF")
            x += largeur
        return y_pos + 56

    y = _entete_table(y)

    police_cellule = _police(24)
    for idx, n in enumerate(notes):
        if y > PAGE_H - 220:
            pages.append(img)
            img, d = _nouvelle_page()
            y = MARGE
            y = _entete_table(y)
        if idx % 2 == 0:
            d.rectangle([MARGE, y, PAGE_W - MARGE, y + 50], fill=COULEUR_ALT)
        x = MARGE + 12
        cells = [n["matiere_nom"], n["trimestre"], n["type_evaluation"],
                 f"{n['note']}/{n['note_sur']:.0f}", f"x{n['coefficient']:g}",
                 f"{_moy_coef(n):.2f}"]
        for (nom, largeur), cell in zip(colonnes, cells):
            _ecrire_cellule(d, str(cell), police_cellule, x, y + 10, largeur - 24)
            x += largeur
        y += 50

    # --- Totaux ---
    if notes:
        if y > PAGE_H - 480:
            pages.append(img)
            img, d = _nouvelle_page()
            y = MARGE
        d.rectangle([MARGE, y, PAGE_W - MARGE, y + 50], fill=COULEUR_ALT)
        x = MARGE + 12
        total_coef = sum(float(n["coefficient"] or 1) for n in notes)
        total_moy_coef = sum(_moy_coef(n) for n in notes)
        cells_totaux = ["Totaux", "", "", "", f"{total_coef:g}", f"{total_moy_coef:.2f}"]
        for (nom, largeur), cell in zip(colonnes, cells_totaux):
            d.text((x, y + 10), cell, font=_police(26), fill=COULEUR_TEXTE)
            x += largeur
        y += 50

    y += 28
    if y > PAGE_H - 480:
        pages.append(img)
        img, d = _nouvelle_page()
        y = MARGE

    # --- Moyenne, rang, appréciation ---
    texte_moyenne = (f"Moyenne générale : {moyenne}/20" if moyenne is not None
                     else "Aucune note enregistrée")
    d.text((MARGE, y), texte_moyenne, font=_police(34), fill=COULEUR_ACCENT)
    if rang is not None:
        rang_texte = f"Rang : {rang}e sur {effectif or '—'} élèves"
        d.text((PAGE_W // 2 + 20, y), rang_texte, font=_police(34), fill=COULEUR_TEXTE)
    y += 48

    appreciation = _appreciation(moyenne)
    if appreciation:
        d.text((MARGE, y), f"Appréciation : {appreciation}",
               font=_police(30), fill=COULEUR_TEXTE)
        y += 44

    if stats_presences:
        texte_presences = (
            f"Absences : {stats_presences.get('absences', 0)} "
            f"dont {stats_presences.get('absences_justifiees', 0)} justifiée(s)   "
            f"   Retards : {stats_presences.get('retards', 0)}"
        )
        d.text((MARGE, y), texte_presences, font=_police(28), fill=COULEUR_TEXTE)
        y += 44

    # --- Signatures ---
    y += 24
    d.line([MARGE, y, PAGE_W - MARGE, y], fill=COULEUR_LABEL, width=2)
    y += 40
    largeur_sig = (PAGE_W - 2 * MARGE) // 3
    for i, label in enumerate(("Le Chef d'établissement", "Le Conseil de classe",
                               "Le Parent / Tuteur")):
        x = MARGE + i * largeur_sig
        d.text((x, y), label, font=_police(26), fill=COULEUR_TEXTE)
        d.line([x, y + 58, x + largeur_sig - 40, y + 58], fill=COULEUR_LABEL, width=2)
    y += 120

    pages.append(img)
    return pages


def exporter_bulletin(chemin, nom_eleve, matricule, classe_nom, notes, moyenne,
                      annee_scolaire="", date_generation=None, infos=None,
                      nom_ecole="ECOLE +"):
    """Génère le bulletin de notes d'un élève (une ou plusieurs pages)."""
    pages = _pages_bulletin(nom_eleve, matricule, classe_nom, notes, moyenne,
                            annee_scolaire, date_generation, infos, nom_ecole)
    pages[0].save(chemin, "PDF", save_all=True, append_images=pages[1:], resolution=200.0)


def exporter_bulletins_classe(chemin, bulletins, annee_scolaire="", date_generation=None,
                              nom_ecole="ECOLE +"):
    """Génère un PDF unique regroupant les bulletins de plusieurs élèves,
    un bulletin par page (ou plus si l'élève a beaucoup de notes)."""
    pages = []
    for b in bulletins:
        pages.extend(_pages_bulletin(
            b["nom_eleve"], b.get("matricule", "—"), b.get("classe_nom", "—"),
            b.get("notes", []), b.get("moyenne", None),
            annee_scolaire, date_generation, b.get("infos"), nom_ecole,
        ))
    if not pages:
        return
    pages[0].save(chemin, "PDF", save_all=True, append_images=pages[1:], resolution=200.0)


def exporter_bulletins_dossier(dossier, bulletins, annee_scolaire="", date_generation=None,
                               nom_ecole="ECOLE +"):
    """Génère un fichier PDF par élève dans le dossier indiqué."""
    chemins = []
    for b in bulletins:
        nom_fichier = _nom_fichier_sur(b["nom_eleve"])
        chemin = os.path.join(dossier, f"bulletin_{nom_fichier}.pdf")
        exporter_bulletin(
            chemin, b["nom_eleve"], b.get("matricule", "—"), b.get("classe_nom", "—"),
            b.get("notes", []), b.get("moyenne", None), annee_scolaire,
            date_generation, b.get("infos"), nom_ecole,
        )
        chemins.append(chemin)
    return chemins


def imprimer_pdf(chemin):
    """Envoie un fichier PDF à l'imprimante par défaut du système."""
    if sys.platform.startswith("win"):
        os.startfile(chemin, "print")  # type: ignore[attr-defined]
        return
    if sys.platform == "darwin":
        subprocess.run(["open", "-a", "Preview", "-W", chemin], check=False)
        return
    for commande in ("lp", "lpr"):
        if _commande_disponible(commande):
            subprocess.run([commande, chemin], check=True)
            return
    subprocess.run(["xdg-open", chemin], check=True)


def _commande_disponible(commande):
    import shutil
    return shutil.which(commande) is not None
