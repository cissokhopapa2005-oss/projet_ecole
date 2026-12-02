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

**État d'avancement :** TP1 à TP4 réalisés. TP5 en cours de réalisation.

## Prérequis

- Python 3.10 ou supérieur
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
python manage.py runserver
```

Ouvrir ensuite http://127.0.0.1:8000/.

## URLs disponibles

- `/` : accueil avec le nombre d'étudiants.
- `/about/` : présentation.
- `/students/` : liste et recherche des étudiants.
- `/students/<id>/` : fiche d'un étudiant.
- `/students/classe/<classe>/` : étudiants d'une classe.
- `/teachers/` : liste des enseignants.
- `/admin/` : administration Django.

## Gestion du code source

- Branche principale : `master`
- Branche de développement TP5 : `tp5-modifications`

Les nouvelles modifications liées au TP5 sont développées sur la branche `tp5-modifications`.
