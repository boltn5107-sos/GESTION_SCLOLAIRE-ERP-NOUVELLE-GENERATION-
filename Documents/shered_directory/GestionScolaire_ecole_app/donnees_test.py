"""
donnees_test.py
Insère des données de test cohérentes dans ecole.db via l'API Database
(la structure des tables et les clés étrangères sont respectées).
Peut être relancé sans créer de doublons.
"""

from datetime import date, timedelta

from database import Database


def ajouter_donnees_test(db=None):
    db = db or Database()
    db.conn.execute("PRAGMA synchronous=OFF")
    db.conn.execute("PRAGMA journal_mode=MEMORY")
    aujourd_hui = date.today()
    hier = aujourd_hui - timedelta(days=1)

    # ------------------------------------------------------------------
    # CLASSES
    # ------------------------------------------------------------------
    classes = [
        ("CP1", "2025-2026"),
        ("CE1", "2025-2026"),
        ("CE2", "2025-2026"),
        ("CM1", "2025-2026"),
        ("CM2", "2025-2026"),
    ]
    classes_existantes = {c["nom"] for c in db.lister_classes()}
    for nom, annee in classes:
        if nom not in classes_existantes:
            db.ajouter_classe(nom, annee)
    ids_classes = {c["nom"]: c["id"] for c in db.lister_classes()}
    print(f"Classes : {len(classes)}")

    # ------------------------------------------------------------------
    # MATIERES
    # ------------------------------------------------------------------
    matieres = [
        ("Mathématiques", 3),
        ("Français", 3),
        ("Anglais", 1),
        ("Sciences", 2),
        ("Histoire-Géographie", 1),
        ("Éducation physique", 1),
    ]
    matieres_existantes = {m["nom"] for m in db.lister_matieres()}
    for nom, coef in matieres:
        if nom not in matieres_existantes:
            db.ajouter_matiere(nom, coef)
    ids_matieres = {m["nom"]: m["id"] for m in db.lister_matieres()}
    print(f"Matières : {len(matieres)}")

    # ------------------------------------------------------------------
    # FRAIS SCOLAIRES PAR CLASSE
    # ------------------------------------------------------------------
    frais = {"CP1": 20000, "CE1": 22000, "CE2": 22000, "CM1": 25000, "CM2": 25000}
    for nom, montant in frais.items():
        db.definir_frais_classe(ids_classes[nom], montant, "2025-2026")
    print("Frais scolaires : définis pour chaque classe")

    # ------------------------------------------------------------------
    # ELEVES
    # ------------------------------------------------------------------
    eleves = [
        # (matricule, nom, prenom, naissance, sexe, classe, parent, tel, adresse)
        ("T-101", "NDIAYE", "Awa", "2019-03-12", "F", "CP1", "Mme Ndiaye", "77 100 01 01", "Dakar, Médina"),
        ("T-102", "DIOP", "Moussa", "2019-07-25", "M", "CP1", "M. Diop", "77 100 02 02", "Dakar, Grand Yoff"),
        ("T-103", "SOW", "Fatou", "2019-11-02", "F", "CP1", "M. Sow", "78 100 03 03", "Pikine"),
        ("T-104", "BA", "Ousmane", "2018-01-18", "M", "CE1", "Mme Ba", "77 100 04 04", "Dakar, Parcelles"),
        ("T-105", "GUEYE", "Mariama", "2018-05-30", "F", "CE1", "M. Gueye", "76 100 05 05", "Dakar, Ouakam"),
        ("T-106", "FALL", "Ibrahima", "2018-09-14", "M", "CE1", "Mme Fall", "77 100 06 06", "Rufisque"),
        ("T-107", "SARR", "Khadija", "2017-02-09", "F", "CE2", "M. Sarr", "77 100 07 07", "Dakar, Sacré-Cœur"),
        ("T-108", "CAMARA", "Aliou", "2017-06-21", "M", "CE2", "Mme Camara", "78 100 08 08", "Guédiawaye"),
        ("T-109", "MBAYE", "Adama", "2017-10-03", "F", "CE2", "M. Mbaye", "77 100 09 09", "Dakar, Fann"),
        ("T-110", "SY", "Cheikh", "2016-03-27", "M", "CM1", "Mme Sy", "77 100 10 10", "Thiès"),
        ("T-111", "THIAM", "Ndeye", "2016-08-15", "F", "CM1", "M. Thiam", "70 100 11 11", "Dakar, Mermoz"),
        ("T-112", "DIAGNE", "Modou", "2016-12-08", "M", "CM1", "Mme Diagne", "77 100 12 12", "Dakar, Hann"),
        ("T-113", "KANE", "Sokhna", "2015-04-19", "F", "CM2", "M. Kane", "77 100 13 13", "Dakar, Liberté 6"),
        ("T-114", "NDOUR", "Pape", "2015-09-01", "M", "CM2", "Mme Ndiour", "78 100 14 14", "Yeumbeul"),
        ("T-115", "SECK", "Bineta", "2015-01-23", "F", "CM2", "M. Seck", "77 100 15 15", "Dakar, Point E"),
    ]
    matricules_existants = {e["matricule"] for e in db.lister_eleves(actif=None) if e["matricule"]}
    eleves_creees = []
    for matricule, nom, prenom, naissance, sexe, classe, parent, tel, adresse in eleves:
        if matricule in matricules_existants:
            continue
        db.ajouter_eleve({
            "matricule": matricule,
            "nom": nom,
            "prenom": prenom,
            "date_naissance": naissance,
            "sexe": sexe,
            "classe_id": ids_classes[classe],
            "nom_parent": parent,
            "telephone_parent": tel,
            "adresse": adresse,
            "date_inscription": aujourd_hui.isoformat(),
        })
        eleves_creees.append((matricule, nom, prenom, ids_classes[classe], classe))
    print(f"Élèves ajoutés : {len(eleves_creees)} / déjà présents : {len(eleves) - len(eleves_creees)}")

    # Élèves concernés par les données liées (créés ici + existants)
    eleves_concernes = list(eleves_creees)
    if not eleves_concernes:
        for e in db.lister_eleves(actif=None):
            eleves_concernes.append((e["matricule"], e["nom"], e["prenom"], e["classe_id"], None))

    def _id_eleve(matricule):
        for e in db.lister_eleves(actif=None):
            if e["matricule"] == matricule:
                return e["id"]
        return None

    # ------------------------------------------------------------------
    # NOTES (moyennes pondérées cohérentes par matière et trimestre)
    # ------------------------------------------------------------------
    notes_par_matiere = {
        "Mathématiques": [("Trimestre 1", "Devoir", 14.0), ("Trimestre 1", "Composition", 16.5),
                          ("Trimestre 2", "Devoir", 12.0)],
        "Français": [("Trimestre 1", "Devoir", 13.5), ("Trimestre 1", "Composition", 15.0),
                     ("Trimestre 2", "Devoir", 11.5)],
        "Anglais": [("Trimestre 1", "Devoir", 16.0), ("Trimestre 1", "Composition", 17.0)],
        "Sciences": [("Trimestre 1", "Devoir", 12.5), ("Trimestre 1", "Composition", 14.0)],
        "Histoire-Géographie": [("Trimestre 1", "Devoir", 15.0), ("Trimestre 2", "Devoir", 12.5)],
    }
    nb_notes = 0
    for matricule, nom, prenom, classe_id, nom_classe in eleves_concernes:
        eleve_id = _id_eleve(matricule)
        if eleve_id is None:
            continue
        for matiere_nom, evaluations in notes_par_matiere.items():
            for trimestre, type_eval, note in evaluations:
                existe = db.conn.execute(
                    "SELECT 1 FROM notes WHERE eleve_id=? AND matiere_id=? AND trimestre=? AND type_evaluation=?",
                    (eleve_id, ids_matieres[matiere_nom], trimestre, type_eval),
                ).fetchone()
                if existe:
                    continue
                db.ajouter_note({
                    "eleve_id": eleve_id,
                    "matiere_id": ids_matieres[matiere_nom],
                    "trimestre": trimestre,
                    "type_evaluation": type_eval,
                    "note": note,
                    "note_sur": 20,
                    "date_evaluation": aujourd_hui.isoformat(),
                })
                nb_notes += 1
    print(f"Notes ajoutées : {nb_notes}")

    # ------------------------------------------------------------------
    # PRESENCES (aujourd'hui + hier) — upsert, sans doublon
    # ------------------------------------------------------------------
    statuts_cycle = ["Present", "Absent", "Retard", "Justifie"]
    nb_presences = 0
    for i, (matricule, nom, prenom, classe_id, nom_classe) in enumerate(eleves_concernes):
        eleve_id = _id_eleve(matricule)
        if eleve_id is None:
            continue
        statut = statuts_cycle[i % len(statuts_cycle)]
        remarque = "Certificat médical" if statut == "Justifie" else ""
        db.enregistrer_presence(eleve_id, aujourd_hui.isoformat(), statut, remarque)
        db.enregistrer_presence(eleve_id, hier.isoformat(), "Present")
        nb_presences += 2
    print(f"Présences enregistrées : {nb_presences}")

    # ------------------------------------------------------------------
    # PAIEMENTS + SOLDE
    # ------------------------------------------------------------------
    nb_paiements = 0
    for i, (matricule, nom, prenom, classe_id, nom_classe) in enumerate(eleves_concernes):
        eleve_id = _id_eleve(matricule)
        if eleve_id is None:
            continue
        if db.conn.execute("SELECT 1 FROM paiements WHERE eleve_id=?", (eleve_id,)).fetchone():
            continue  # paiement déjà enregistré pour cet élève
        montant = frais.get(nom_classe, 20000) if nom_classe else 20000
        db.ajouter_paiement({
            "eleve_id": eleve_id,
            "montant": montant if i % 2 == 0 else montant // 2,
            "type_paiement": "Scolarité",
            "date_paiement": hier.isoformat(),
            "mode_paiement": ["Espèces", "Mobile Money", "Virement", "Chèque"][i % 4],
            "remarque": "",
        })
        nb_paiements += 1
    print(f"Paiements ajoutés : {nb_paiements}")

    # ------------------------------------------------------------------
    # EMPLOI DU TEMPS (CM2 + CP1)
    # ------------------------------------------------------------------
    emplois = {
        "CM2": [
            ("Lundi", "08:00", "09:00", "Mathématiques", "M. Sarr"),
            ("Lundi", "09:00", "10:00", "Français", "Mme Kane"),
            ("Lundi", "10:15", "11:15", "Sciences", "M. Diop"),
            ("Mardi", "08:00", "09:00", "Français", "Mme Kane"),
            ("Mardi", "09:00", "10:00", "Mathématiques", "M. Sarr"),
            ("Mardi", "10:15", "11:15", "Anglais", "M. Ndiaye"),
            ("Mercredi", "08:00", "09:00", "Histoire-Géographie", "M. Fall"),
            ("Mercredi", "09:00", "10:00", "Éducation physique", "M. Gueye"),
            ("Jeudi", "08:00", "09:00", "Mathématiques", "M. Sarr"),
            ("Jeudi", "09:00", "10:00", "Sciences", "M. Diop"),
            ("Vendredi", "08:00", "09:00", "Français", "Mme Kane"),
            ("Vendredi", "09:00", "10:00", "Anglais", "M. Ndiaye"),
        ],
        "CP1": [
            ("Lundi", "08:00", "09:00", "Français", "Mme Ba"),
            ("Lundi", "09:00", "10:00", "Mathématiques", "M. Sow"),
            ("Mardi", "08:00", "09:00", "Français", "Mme Ba"),
            ("Mercredi", "08:00", "09:00", "Mathématiques", "M. Sow"),
            ("Jeudi", "08:00", "09:00", "Français", "Mme Ba"),
            ("Vendredi", "08:00", "09:00", "Éducation physique", "M. Gueye"),
        ],
    }
    nb_creneaux = 0
    for nom_classe, creneaux in emplois.items():
        classe_id = ids_classes.get(nom_classe)
        if classe_id is None:
            continue
        if db.lister_creneaux_classe(classe_id):
            continue  # déjà rempli par une exécution précédente
        for jour, debut, fin, matiere, enseignant in creneaux:
            db.ajouter_creneau({
                "classe_id": classe_id,
                "jour": jour,
                "heure_debut": debut,
                "heure_fin": fin,
                "matiere_id": ids_matieres[matiere],
                "enseignant": enseignant,
            })
            nb_creneaux += 1
    print(f"Créneaux d'emploi du temps ajoutés : {nb_creneaux}")

    return db


if __name__ == "__main__":
    ajouter_donnees_test()
    print("Terminé. Vous pouvez relancer le script sans risque de doublons.")
