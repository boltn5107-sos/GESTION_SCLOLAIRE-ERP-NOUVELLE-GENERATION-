"""
database.py
Couche d'accès aux données (SQLite) de l'application de gestion scolaire.
Toutes les méthodes renvoient des lignes sqlite3.Row (accès par nom : r["col"]).

Réglages et sécurité (config) :
  - nom_ecole                : nom de l'établissement affiché (défaut "ECOLE +").
  - mot_de_passe             : empreinte sha256 du mot de passe de l'école.
  - activation_<CODE_MACHINE>: date de fin de licence (format AAAA-MM-JJ).
"""

import hashlib
import hmac
import os
import sqlite3
from datetime import date

NOM_ECOLE_DEFAUT = "ECOLE +"


class Database:
    def __init__(self, chemin="ecole.db"):
        self.conn = sqlite3.connect(chemin)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._creer_schema()

    # ------------------------------------------------------------------
    def _creer_schema(self):
        instructions = [
            """
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE,
                annee_scolaire TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS matieres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE,
                coefficient REAL DEFAULT 1
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS eleves (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule TEXT UNIQUE,
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                date_naissance TEXT,
                sexe TEXT,
                classe_id INTEGER,
                nom_parent TEXT,
                telephone_parent TEXT,
                adresse TEXT,
                date_inscription TEXT,
                actif INTEGER DEFAULT 1,
                FOREIGN KEY (classe_id) REFERENCES classes(id) ON DELETE SET NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                eleve_id INTEGER NOT NULL,
                matiere_id INTEGER NOT NULL,
                trimestre TEXT,
                type_evaluation TEXT,
                note REAL,
                note_sur REAL DEFAULT 20,
                date_evaluation TEXT,
                FOREIGN KEY (eleve_id) REFERENCES eleves(id) ON DELETE CASCADE,
                FOREIGN KEY (matiere_id) REFERENCES matieres(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS presences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                eleve_id INTEGER NOT NULL,
                date_jour TEXT NOT NULL,
                statut TEXT NOT NULL,
                remarque TEXT,
                FOREIGN KEY (eleve_id) REFERENCES eleves(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS paiements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                eleve_id INTEGER NOT NULL,
                montant REAL NOT NULL,
                type_paiement TEXT,
                date_paiement TEXT,
                mode_paiement TEXT,
                remarque TEXT,
                FOREIGN KEY (eleve_id) REFERENCES eleves(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS frais_scolaires (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                classe_id INTEGER NOT NULL,
                montant_total REAL NOT NULL,
                annee_scolaire TEXT,
                FOREIGN KEY (classe_id) REFERENCES classes(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS emploi_du_temps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                classe_id INTEGER NOT NULL,
                jour TEXT NOT NULL,
                heure_debut TEXT NOT NULL,
                heure_fin TEXT NOT NULL,
                matiere_id INTEGER,
                enseignant TEXT,
                FOREIGN KEY (classe_id) REFERENCES classes(id) ON DELETE CASCADE,
                FOREIGN KEY (matiere_id) REFERENCES matieres(id) ON DELETE SET NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS config (
                cle TEXT PRIMARY KEY,
                valeur TEXT
            )
            """,
        ]
        for sql in instructions:
            self.conn.execute(sql)
        self.conn.commit()

    def _executer(self, sql, params=()):
        curseur = self.conn.execute(sql, params)
        self.conn.commit()
        return curseur

    def fermer(self):
        try:
            self.conn.close()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Réglages (table config)
    # ------------------------------------------------------------------
    def _config_lire(self, cle, defaut=None):
        ligne = self.conn.execute(
            "SELECT valeur FROM config WHERE cle=?", (cle,)
        ).fetchone()
        return ligne[0] if ligne else defaut

    def _config_ecrire(self, cle, valeur):
        self._executer(
            "INSERT OR REPLACE INTO config(cle, valeur) VALUES (?, ?)",
            (cle, valeur),
        )

    def obtenir_ecole(self):
        return self._config_lire("nom_ecole") or NOM_ECOLE_DEFAUT

    def definir_ecole(self, nom):
        self._config_ecrire("nom_ecole", nom.strip() or NOM_ECOLE_DEFAUT)

    # --- Mot de passe -------------------------------------------------
    def _nouveau_sel(self):
        return os.urandom(16).hex()

    def _hasher(self, mot_de_passe, sel_hex):
        sel = bytes.fromhex(sel_hex) if sel_hex else b""
        return hashlib.sha256(sel + (mot_de_passe or "").encode("utf-8")).hexdigest()

    def mot_de_passe_est_defini(self):
        return bool(self._config_lire("mot_de_passe"))

    def definir_mot_de_passe(self, mot_de_passe):
        sel = self._nouveau_sel()
        self._config_ecrire("sel_mot_de_passe", sel)
        self._config_ecrire("mot_de_passe", self._hasher(mot_de_passe, sel))

    def verifier_mot_de_passe(self, mot_de_passe):
        enregistre = self._config_lire("mot_de_passe")
        if not enregistre:
            return False
        sel = self._config_lire("sel_mot_de_passe")
        candidats = []
        if sel:
            sel_bytes = bytes.fromhex(sel)
            candidats.append(hashlib.sha256(
                sel_bytes + (mot_de_passe or "").encode("utf-8")).hexdigest())
            candidats.append(hashlib.sha256(
                (mot_de_passe or "").encode("utf-8") + sel_bytes).hexdigest())
        candidats.append(hashlib.sha256(
            (mot_de_passe or "").encode("utf-8")).hexdigest())
        return any(hmac.compare_digest(enregistre, c) for c in candidats)

    # --- Activation (licence) -----------------------------------------
    def _cle_activation(self, code_installation):
        return "activation_" + (code_installation or "").upper().replace("-", "")

    def enregistrer_activation(self, code_installation, fin_isoformat):
        self._config_ecrire(self._cle_activation(code_installation), fin_isoformat)

    def activation_info(self, code_installation):
        fin = self._config_lire(self._cle_activation(code_installation))
        if not fin:
            # Ancien format : activation_machine + activation_fin
            machine = self._config_lire("activation_machine")
            if machine and (machine.upper().replace("-", "") ==
                            (code_installation or "").upper().replace("-", "")):
                fin = self._config_lire("activation_fin")
        if not fin:
            return None
        return {"fin": fin}

    def activation_valide(self, code_installation):
        info = self.activation_info(code_installation)
        if not info:
            return False
        try:
            return date.fromisoformat(info["fin"]) >= date.today()
        except ValueError:
            return False

    # ------------------------------------------------------------------
    # Classes
    # ------------------------------------------------------------------
    def lister_classes(self):
        return self.conn.execute(
            "SELECT * FROM classes ORDER BY nom"
        ).fetchall()

    def obtenir_classe(self, classe_id):
        return self.conn.execute(
            "SELECT * FROM classes WHERE id=?", (classe_id,)
        ).fetchone()

    def ajouter_classe(self, nom, annee_scolaire=""):
        self._executer(
            "INSERT INTO classes(nom, annee_scolaire) VALUES (?, ?)",
            (nom.strip(), annee_scolaire.strip() or None),
        )

    def modifier_classe(self, classe_id, nom, annee_scolaire=""):
        self._executer(
            "UPDATE classes SET nom=?, annee_scolaire=? WHERE id=?",
            (nom.strip(), annee_scolaire.strip() or None, classe_id),
        )

    def supprimer_classe(self, classe_id):
        self._executer("DELETE FROM classes WHERE id=?", (classe_id,))

    # ------------------------------------------------------------------
    # Matières
    # ------------------------------------------------------------------
    def lister_matieres(self):
        return self.conn.execute(
            "SELECT * FROM matieres ORDER BY nom"
        ).fetchall()

    def ajouter_matiere(self, nom, coefficient=1.0):
        self._executer(
            "INSERT INTO matieres(nom, coefficient) VALUES (?, ?)",
            (nom.strip(), coefficient or 1.0),
        )

    def modifier_matiere(self, matiere_id, nom, coefficient=1.0):
        self._executer(
            "UPDATE matieres SET nom=?, coefficient=? WHERE id=?",
            (nom.strip(), coefficient or 1.0, matiere_id),
        )

    def supprimer_matiere(self, matiere_id):
        self._executer("DELETE FROM matieres WHERE id=?", (matiere_id,))

    # ------------------------------------------------------------------
    # Frais de scolarité
    # ------------------------------------------------------------------
    def definir_frais_classe(self, classe_id, montant, annee_scolaire=None):
        montant = float(montant or 0)
        ligne = self.conn.execute(
            "SELECT id FROM frais_scolaires WHERE classe_id=?", (classe_id,)
        ).fetchone()
        if ligne:
            self._executer(
                "UPDATE frais_scolaires SET montant_total=?, "
                "annee_scolaire=COALESCE(?, annee_scolaire) WHERE id=?",
                (montant, annee_scolaire, ligne["id"]),
            )
        else:
            self._executer(
                "INSERT INTO frais_scolaires(classe_id, montant_total, annee_scolaire) "
                "VALUES (?, ?, ?)",
                (classe_id, montant, annee_scolaire),
            )

    def frais_classe(self, classe_id):
        ligne = self.conn.execute(
            "SELECT montant_total FROM frais_scolaires WHERE classe_id=? "
            "ORDER BY id DESC LIMIT 1",
            (classe_id,),
        ).fetchone()
        return ligne["montant_total"] if ligne else 0

    # ------------------------------------------------------------------
    # Élèves
    # ------------------------------------------------------------------
    def lister_eleves(self, recherche="", classe_id=None, actif=1):
        conditions, parametres = [], []
        if recherche:
            conditions.append(
                "(e.nom LIKE ? OR e.prenom LIKE ? OR e.matricule LIKE ?)"
            )
            motif = f"%{recherche.strip()}%"
            parametres += [motif, motif, motif]
        if classe_id is not None:
            conditions.append("e.classe_id = ?")
            parametres.append(classe_id)
        if actif is not None:
            conditions.append("e.actif = ?")
            parametres.append(actif)
        sql = """
            SELECT e.*, c.nom AS classe_nom
            FROM eleves e
            LEFT JOIN classes c ON c.id = e.classe_id
        """
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        sql += " ORDER BY e.nom, e.prenom"
        return self.conn.execute(sql, parametres).fetchall()

    def obtenir_eleve(self, eleve_id):
        return self.conn.execute(
            "SELECT * FROM eleves WHERE id=?", (eleve_id,)
        ).fetchone()

    def _normaliser_matricule(self, valeur):
        matricule = (valeur or "").strip()
        return matricule or None

    def ajouter_eleve(self, d):
        self._executer(
            """INSERT INTO eleves
               (matricule, nom, prenom, date_naissance, sexe, classe_id,
                nom_parent, telephone_parent, adresse, date_inscription)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                self._normaliser_matricule(d.get("matricule")),
                d.get("nom", "").strip(),
                d.get("prenom", "").strip(),
                d.get("date_naissance") or None,
                d.get("sexe") or None,
                d.get("classe_id"),
                d.get("nom_parent") or None,
                d.get("telephone_parent") or None,
                d.get("adresse") or None,
                d.get("date_inscription") or None,
            ),
        )

    def modifier_eleve(self, eleve_id, d):
        self._executer(
            """UPDATE eleves SET
               matricule=?, nom=?, prenom=?, date_naissance=?, sexe=?,
               classe_id=?, nom_parent=?, telephone_parent=?, adresse=?,
               date_inscription=?
               WHERE id=?""",
            (
                self._normaliser_matricule(d.get("matricule")),
                d.get("nom", "").strip(),
                d.get("prenom", "").strip(),
                d.get("date_naissance") or None,
                d.get("sexe") or None,
                d.get("classe_id"),
                d.get("nom_parent") or None,
                d.get("telephone_parent") or None,
                d.get("adresse") or None,
                d.get("date_inscription") or None,
                eleve_id,
            ),
        )

    def supprimer_eleve(self, eleve_id):
        self._executer("DELETE FROM eleves WHERE id=?", (eleve_id,))

    def desactiver_eleve(self, eleve_id):
        self._executer("UPDATE eleves SET actif=0 WHERE id=?", (eleve_id,))

    def reactiver_eleve(self, eleve_id):
        self._executer("UPDATE eleves SET actif=1 WHERE id=?", (eleve_id,))

    # ------------------------------------------------------------------
    # Notes
    # ------------------------------------------------------------------
    def ajouter_note(self, d):
        self._executer(
            """INSERT INTO notes
               (eleve_id, matiere_id, trimestre, type_evaluation, note,
                note_sur, date_evaluation)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                d.get("eleve_id"),
                d.get("matiere_id"),
                d.get("trimestre"),
                d.get("type_evaluation"),
                d.get("note"),
                d.get("note_sur", 20),
                d.get("date_evaluation") or None,
            ),
        )

    def modifier_note(self, note_id, d):
        self._executer(
            """UPDATE notes SET eleve_id=?, matiere_id=?, trimestre=?,
               type_evaluation=?, note=?, note_sur=?, date_evaluation=?
               WHERE id=?""",
            (
                d.get("eleve_id"),
                d.get("matiere_id"),
                d.get("trimestre"),
                d.get("type_evaluation"),
                d.get("note"),
                d.get("note_sur", 20),
                d.get("date_evaluation") or None,
                note_id,
            ),
        )

    def supprimer_note(self, note_id):
        self._executer("DELETE FROM notes WHERE id=?", (note_id,))

    def lister_notes_eleve(self, eleve_id):
        return self.conn.execute(
            """SELECT n.*, m.nom AS matiere_nom, m.coefficient
               FROM notes n
               LEFT JOIN matieres m ON m.id = n.matiere_id
               WHERE n.eleve_id = ?
               ORDER BY m.nom, n.id""",
            (eleve_id,),
        ).fetchall()

    def moyenne_eleve(self, eleve_id):
        """Moyenne pondérée /20 (coefficients des matières)."""
        notes = self.lister_notes_eleve(eleve_id)
        total_moy_coef = 0.0
        total_coef = 0.0
        for n in notes:
            note = n["note"] or 0
            sur = n["note_sur"] or 20
            coef = n["coefficient"] or 1
            total_moy_coef += (note / sur) * 20 * coef
            total_coef += coef
        if total_coef <= 0:
            return None
        return round(total_moy_coef / total_coef, 2)

    def moyennes_eleves_classe(self, classe_id):
        """Dictionnaire {eleve_id: moyenne} pour les élèves actifs de la classe."""
        resultat = {}
        for e in self.lister_eleves(classe_id=classe_id):
            moyenne = self.moyenne_eleve(e["id"])
            if moyenne is not None:
                resultat[e["id"]] = moyenne
        return resultat

    # ------------------------------------------------------------------
    # Présences
    # ------------------------------------------------------------------
    def enregistrer_presence(self, eleve_id, date_jour, statut, remarque=""):
        ligne = self.conn.execute(
            "SELECT id FROM presences WHERE eleve_id=? AND date_jour=?",
            (eleve_id, date_jour),
        ).fetchone()
        if ligne:
            self._executer(
                "UPDATE presences SET statut=?, remarque=? WHERE id=?",
                (statut, remarque or None, ligne["id"]),
            )
        else:
            self._executer(
                "INSERT INTO presences(eleve_id, date_jour, statut, remarque) "
                "VALUES (?, ?, ?, ?)",
                (eleve_id, date_jour, statut, remarque or None),
            )

    def lister_presences_jour(self, date_jour, classe_id):
        return self.conn.execute(
            """SELECT e.id AS eleve_id, e.nom, e.prenom, p.statut, p.remarque
               FROM eleves e
               LEFT JOIN presences p
                 ON p.eleve_id = e.id AND p.date_jour = ?
               WHERE e.classe_id = ? AND e.actif = 1
               ORDER BY e.nom, e.prenom""",
            (date_jour, classe_id),
        ).fetchall()

    def stats_presence_eleve(self, eleve_id):
        ligne = self.conn.execute(
            """SELECT
                   SUM(CASE WHEN statut='Absent' THEN 1 ELSE 0 END) AS absences,
                   SUM(CASE WHEN statut='Justifie' THEN 1 ELSE 0 END) AS absences_justifiees,
                   SUM(CASE WHEN statut='Retard' THEN 1 ELSE 0 END) AS retards
               FROM presences WHERE eleve_id=?""",
            (eleve_id,),
        ).fetchone()
        return {
            "absences": ligne["absences"] or 0,
            "absences_justifiees": ligne["absences_justifiees"] or 0,
            "retards": ligne["retards"] or 0,
        }

    # ------------------------------------------------------------------
    # Paiements
    # ------------------------------------------------------------------
    def ajouter_paiement(self, d):
        self._executer(
            """INSERT INTO paiements
               (eleve_id, montant, type_paiement, date_paiement,
                mode_paiement, remarque)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                d.get("eleve_id"),
                d.get("montant"),
                d.get("type_paiement") or None,
                d.get("date_paiement") or None,
                d.get("mode_paiement") or None,
                d.get("remarque") or None,
            ),
        )

    def modifier_paiement(self, paiement_id, d):
        self._executer(
            """UPDATE paiements SET eleve_id=?, montant=?, type_paiement=?,
               date_paiement=?, mode_paiement=?, remarque=? WHERE id=?""",
            (
                d.get("eleve_id"),
                d.get("montant"),
                d.get("type_paiement") or None,
                d.get("date_paiement") or None,
                d.get("mode_paiement") or None,
                d.get("remarque") or None,
                paiement_id,
            ),
        )

    def supprimer_paiement(self, paiement_id):
        self._executer("DELETE FROM paiements WHERE id=?", (paiement_id,))

    def lister_paiements_eleve(self, eleve_id):
        return self.conn.execute(
            "SELECT * FROM paiements WHERE eleve_id=? "
            "ORDER BY date_paiement DESC, id DESC",
            (eleve_id,),
        ).fetchall()

    def solde_eleve(self, eleve_id):
        eleve = self.obtenir_eleve(eleve_id)
        frais = 0
        if eleve and eleve["classe_id"]:
            frais = self.frais_classe(eleve["classe_id"])
        ligne = self.conn.execute(
            "SELECT COALESCE(SUM(montant), 0) AS paye "
            "FROM paiements WHERE eleve_id=?",
            (eleve_id,),
        ).fetchone()
        paye = ligne["paye"] or 0
        frais_definis = bool(frais)
        return {
            "frais": frais,
            "paye": paye,
            "reste": max(0, frais - paye) if frais_definis else 0,
            "avance": max(0, paye - frais) if frais_definis else 0,
            "frais_definis": frais_definis,
        }

    # ------------------------------------------------------------------
    # Emploi du temps
    # ------------------------------------------------------------------
    def ajouter_creneau(self, d):
        self._executer(
            """INSERT INTO emploi_du_temps
               (classe_id, jour, heure_debut, heure_fin, matiere_id, enseignant)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                d.get("classe_id"),
                d.get("jour"),
                d.get("heure_debut"),
                d.get("heure_fin"),
                d.get("matiere_id"),
                d.get("enseignant") or None,
            ),
        )

    def modifier_creneau(self, creneau_id, d):
        self._executer(
            """UPDATE emploi_du_temps SET classe_id=?, jour=?, heure_debut=?,
               heure_fin=?, matiere_id=?, enseignant=? WHERE id=?""",
            (
                d.get("classe_id"),
                d.get("jour"),
                d.get("heure_debut"),
                d.get("heure_fin"),
                d.get("matiere_id"),
                d.get("enseignant") or None,
                creneau_id,
            ),
        )

    def supprimer_creneau(self, creneau_id):
        self._executer("DELETE FROM emploi_du_temps WHERE id=?", (creneau_id,))

    def lister_creneaux_classe(self, classe_id):
        return self.conn.execute(
            """SELECT e.*, m.nom AS matiere_nom
               FROM emploi_du_temps e
               LEFT JOIN matieres m ON m.id = e.matiere_id
               WHERE e.classe_id = ?
               ORDER BY e.jour, e.heure_debut""",
            (classe_id,),
        ).fetchall()

    # ------------------------------------------------------------------
    # Statistiques (tableau de bord)
    # ------------------------------------------------------------------
    def statistiques_globales(self):
        nb_eleves = self.conn.execute(
            "SELECT COUNT(*) FROM eleves WHERE actif=1"
        ).fetchone()[0]
        nb_classes = self.conn.execute("SELECT COUNT(*) FROM classes").fetchone()[0]
        nb_absents_jour = self.conn.execute(
            "SELECT COUNT(*) FROM presences WHERE date_jour=? AND statut='Absent'",
            (date.today().isoformat(),),
        ).fetchone()[0]
        total_recettes = self.conn.execute(
            "SELECT COALESCE(SUM(montant), 0) FROM paiements"
        ).fetchone()[0]
        return {
            "nb_eleves": nb_eleves,
            "nb_classes": nb_classes,
            "nb_absents_jour": nb_absents_jour,
            "total_recettes": total_recettes,
        }
