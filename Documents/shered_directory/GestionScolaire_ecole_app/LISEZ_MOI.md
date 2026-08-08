# Logiciel de Gestion Scolaire

Application de bureau, **100% hors ligne**, pour gérer une école :
élèves, notes, présences, paiements, emploi du temps, classes et matières.

Toutes les données sont enregistrées dans un fichier `ecole.db` créé
automatiquement à côté du programme (comme un fichier Excel), sur
l'ordinateur où l'application est installée.

Le logiciel est **protégé par une clé d'accès** : sans la clé remise par
le fournisseur, l'application ne démarre pas.

---

## 1. Structure du projet

```
ecole_app/
├── main.py                 → point d'entrée de l'application
├── database.py              → gestion de la base de données SQLite
├── theme.py                 → couleurs (blanc cassé, or, bleu foncé)
├── auth.py                  → écrans d'activation (clé) et de connexion (mot de passe)
├── activation.py            → calcul du code machine, des clés et du contact fournisseur
├── generer_cle.py            → OUTIL FOURNISSEUR : génère les clés clients
├── requirements.txt          → dépendances Python
├── build.bat                 → script pour générer le .exe (Windows)
└── views/
    ├── dashboard.py           → tableau de bord
    ├── eleves.py               → gestion des élèves
    ├── notes.py                → gestion des notes
    ├── presences.py            → gestion des présences
    ├── paiements.py             → gestion des paiements
    ├── classes_matieres.py      → gestion des classes et matières
    └── emploi_temps.py          → emploi du temps
```

## 2. Tester l'application (sans compiler)

Sur un PC Windows avec Python 3.10+ installé :

```bash
pip install -r requirements.txt
python main.py
```

Au premier lancement, l'écran d'activation s'affiche : notez le
**code d'installation** puis générez la clé (voir section 4).

## 3. Générer le fichier .exe (Windows uniquement)

La compilation en `.exe` doit se faire **depuis un PC Windows**
(PyInstaller compile pour le système sur lequel il est exécuté).

1. Copier tout le dossier `ecole_app` sur le PC Windows.
2. Installer Python (3.10 ou plus) si ce n'est pas déjà fait : https://www.python.org/downloads/
   → Cocher la case **"Add Python to PATH"** pendant l'installation.
3. Ouvrir une invite de commande (`cmd`) dans le dossier `ecole_app`.
4. Double-cliquer sur `build.bat` (ou taper `build.bat` dans le terminal).
5. Le fichier **GestionScolaire.exe** apparaît dans le dossier `dist/`.
6. Distribuer **uniquement ce fichier .exe** à vos clients (jamais le code source).

### Générer un installeur avec raccourcis (optionnel)

Pour installer le logiciel proprement avec des **raccourcis Bureau et
Menu Démarrer** :

1. Installer Inno Setup 6 (gratuit) : https://jrsoftware.org/isinfo.php
2. Relancer `build.bat` : il crée automatiquement l'installeur
   `installeur\GestionScolaire_Setup.exe` (sinon, compiler `GestionScolaire.iss`
   par clic droit → **Compile**).
3. Distribuer ce `GestionScolaire_Setup.exe` à vos clients : il installe le
   logiciel, crée les raccourcis et le désinstalleur.

Le dossier installé est accessible en écriture afin que le fichier
`ecole.db` (les données) puisse être créé à côté du programme.

## 4. Clé d'accès (protection du logiciel)

Le logiciel est verrouillé tant que le client n'a pas entré la clé d'accès.
Chaque clé est **unique et liée à l'ordinateur** du client : une clé ne
fonctionne pas sur un autre ordinateur. Elle est valable **12 mois**
par défaut, puis le logiciel se verrouille à nouveau : le client doit
recontacter le fournisseur pour renouveler sa clé.

### Comment ça marche

1. Le client installe le logiciel et l'ouvre : il voit un écran
   "Activation requise" avec un **code d'installation** et vos coordonnées.
2. Le client vous envoie ce code (par WhatsApp, téléphone...).
3. Vous vérifiez qu'il a payé, puis vous générez sa clé (voir ci-dessous).
4. Vous lui renvoyez la clé : il la saisit, l'application se déverrouille
   pour 12 mois.
5. L'activation est enregistrée **pour cet ordinateur uniquement**.
   Même si le client copie ses fichiers sur un autre PC, le logiciel
   y restera verrouillé sans une nouvelle clé.
6. Après 12 mois, l'écran "Licence expirée" s'affiche. Le client paie
   et vous lui envoyez une **nouvelle clé** (toujours via `generer_cle.py`).

### Générer une clé (outil réservé au fournisseur)

⚠️ **Ne jamais distribuer le dossier source ni `generer_cle.py` à un
client.** Gardez-les uniquement sur votre ordinateur.

```bash
python generer_cle.py
```

Entre le code d'installation du client et la durée souhaitée (12 mois par
défaut) : le programme affiche la clé et sa date de fin de validité.

### Vos coordonnées (téléphone / email)

Ouvrez `activation.py` et modifiez en haut du fichier :

```python
CONTACT_TELEPHONE = "+221 77 000 00 00"
CONTACT_EMAIL = "votre@email.com"
```

Ces coordonnées s'affichent automatiquement sur l'écran d'activation
(au cas où le client doit vous contacter) et dans le logiciel via le
bouton **« Contact support »** en bas de la barre latérale.

### Cas particulier : votre propre ordinateur

Pour tester le logiciel chez vous, lancez `python main.py`, notez le code
d'installation affiché, puis générez la clé avec `python generer_cle.py`.

## 5. Mot de passe de l'école (sécurité des données)

En plus de la clé du fournisseur, le logiciel protège les données par un
**mot de passe choisi par l'école** (comme un coffre-fort local).

- **Au premier accès** : l'école doit créer son mot de passe.
- **Ensuite** : ce mot de passe est demandé à chaque démarrage pour
  accéder aux données.
- Pour le modifier : bouton **« Changer le mot de passe »** en bas de la
  barre latérale (l'ancien mot de passe est demandé).

Ce mot de passe est stocké de façon sécurisée (jamais en clair) dans le
fichier `ecole.db`. Si l'école l'oublie, il n'existe aucun moyen de le
retrouver : les données restent verrouillées (prévoyez de le noter
dans un endroit sûr).

## 6. Utilisation

1. **Classes & Matières** : commencez par créer vos classes (ex: CP1, CM2...)
   et vos matières (Mathématiques, Français...) avec leur coefficient.
2. **Élèves** : ajoutez vos élèves et affectez-les à une classe.
3. **Notes** : sélectionnez un élève, ajoutez ses notes par matière et
   trimestre. La moyenne pondérée est calculée automatiquement.
4. **Présences** : choisissez une classe et une date, sélectionnez les
   élèves puis cliquez sur Présent / Absent / Retard / Justifié.
5. **Paiements** : suivez les paiements de chaque élève et le solde
   restant dû par rapport aux frais scolaires de sa classe.
6. **Emploi du temps** : ajoutez les créneaux horaires par classe et par jour.

## 7. Sauvegarde des données

Le fichier `ecole.db` contient TOUTES les données. Pour ne rien perdre :
- Faites une copie régulière de ce fichier sur une clé USB ou un cloud
  (Google Drive, OneDrive...).
- La centralisation en ligne (multi-ordinateurs) pourra être ajoutée plus
  tard, comme prévu.

## 8. Personnalisation des couleurs

Toutes les couleurs sont centralisées dans `theme.py` :
- `NOIR_CASSE` → fond principal
- `OR` → boutons et accents principaux
- `BLEU_FONCE` → barre latérale et panneaux

Modifiez simplement ces valeurs (codes hexadécimaux) pour ajuster la charte
graphique.
