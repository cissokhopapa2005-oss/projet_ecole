# SCHOOL MANAGER

Application web développée avec Django pour la consultation, la gestion et la sécurisation des informations relatives aux étudiants et aux enseignants d'un établissement scolaire.

## Informations sur l'apprenant

- **Nom et prénom :** Ibrahima Cissokho
- **Établissement :** ISEP-AT — Institut Supérieur d'Enseignement Professionnel Amadou Trawaré de Diamniadio
- **Enseignant :** M. KONARE
- **Module :** Développement web avec Django
- **Année académique :** 2026-2027
- **Projet :** School Manager

## Travaux pratiques

- TP1 : Introduction à Django et création du projet.
- TP2 : Vues, templates et organisation du projet.
- TP3 : Modèles, base de données, migrations et ORM.
- TP4 : Formulaires, opérations CRUD et gestion des étudiants.
- TP5 : Modifications et sécurisation de l'application.

**État d'avancement :** TP1 à TP5 réalisés.

## Prérequis

- Python 3.12 ou supérieur
- pip
- Django

## Installation sous Windows (PowerShell)

Depuis le dossier `projet_ecole` :

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
```

## Créer un compte d'administration

```powershell
python manage.py createsuperuser
```

## Lancer le serveur

```powershell
# Facultatif : activer le mode debug uniquement en local.
$env:DJANGO_DEBUG = "True"
python manage.py runserver
```

Ouvrir ensuite http://127.0.0.1:8000/.

En local, SQLite reste la base par défaut et n'est pas remplacée par la base
de production. Si `DJANGO_SECRET_KEY` n'est pas définie, Django génère une clé
aléatoire pour ce processus; les sessions locales seront invalidées au prochain
redémarrage. Pour les conserver, définissez une clé locale dans l'environnement
du terminal. Ne réutilisez pas la clé de production.

## Déploiement Vercel

Le projet de production est `projet-ecole-48t2` et son domaine officiel est
`https://projet-ecole-48t2.vercel.app/`. Vercel utilise Python 3.12, indiqué
dans `.python-version`.

La production et les déploiements Vercel utilisent PostgreSQL via `DATABASE_URL`.
La base SQLite reste réservée au développement local. La clé `DJANGO_SECRET_KEY`
est une variable secrète Vercel; `DJANGO_ENV` vaut `production` en production et
`DJANGO_DEBUG` reste désactivée. Ne placez aucune valeur secrète dans Git.

Vercel collecte les fichiers statiques Django avec `STATIC_ROOT` et les sert
depuis son CDN.

## URLs disponibles

- `/` : accueil avec le nombre d'étudiants.
- `/about/` : présentation.
- `/students/` : liste et recherche des étudiants.
- `/students/new/` : création d'un étudiant.
- `/students/<id>/` : fiche d'un étudiant.
- `/students/<id>/edit/` : modification d'un étudiant.
- `/students/<id>/delete/` : confirmation puis suppression d'un étudiant.
- `/students/classe/<classe>/` : étudiants d'une classe.
- `/teachers/` : liste des enseignants.
- `/teachers/new/` : ajout d'un enseignant.
- `/teachers/<id>/edit/` : modification d'un enseignant.
- `/teachers/<id>/delete/` : confirmation puis suppression d'un enseignant.
- `/accounts/login/` : connexion.
- `/accounts/logout/` : déconnexion par requête POST.
- `/admin/` : administration Django.

## Authentification et permissions

Les pages d'accueil, étudiants et enseignants nécessitent une connexion. La page `/about/`
reste publique. La déconnexion se fait par POST depuis le menu.

Les groupes Django disposent des permissions suivantes :

| Groupe | Étudiants | Enseignants |
| --- | --- | --- |
| `CONSULTATION` | Consulter | Consulter |
| `ENSEIGNANTS` | Consulter, créer, modifier | Consulter, créer, modifier |
| `DIRECTION` | Consulter, créer, modifier, supprimer | Consulter, créer, modifier, supprimer |

Les vues vérifient ces permissions côté serveur ; les actions non autorisées sont également
masquées dans l'interface. Les adresses email des enseignants doivent utiliser le domaine
`@isepat.edu.sn`.

Créez les comptes utilisateurs et affectez-les à leur groupe depuis `/admin/`.

## Vérification

```powershell
python manage.py check
python manage.py test
```

## Gestion du code source

- Branche principale : `master`
- Branche de développement TP5 : `tp5-modifications`

Les nouvelles modifications liées au TP5 sont développées sur la branche `tp5-modifications`.
