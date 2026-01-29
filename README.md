# 🏥 Santé : éléments sur les établissements et les Personnels non médicaux (source : S.A.E.)

Ce projet propose une chaîne complète de traitement, d'analyse et de visualisation de données de santé (Statistique Annuelle des Établissements), couplée à une analyse textuelle (NLP) d'articles liés aux plans d'urgence sanitaire.


---

## Architecture du Projet

__Le projet est divisé en trois modules interconnectés :__

* **ETL & Data Management (DATA_MANAGEMENT_V23.py) :**
  * Fusion des CSV de la SAE (2013-2024).
  * Nettoyage des données.
  * Enrichissement des données par des jointures avec, notamment, les éléments du répertoire FINESS.
  * Calcul d'indicateurs RH (Taux de précarité, part des fonctionnaires, etc.).


* **Data Mining & NLP (DATA_MINING_V14.py) :**
  * Analyse d'un article de presse (SANTE_PLAN_URGENCE.txt).
  * Nettoyage du texte (Stopwords, Stemming).
  * Détection d'expressions clés (n-grams) et déduplication.
  * Génération d'un nuage de mots ayant la forme de la France.


* **Data Visualization (DATAVIZ_V24.py) :**
  * Application Web interactive (Streamlit).
  * Tableaux de bord dynamiques avec Plotly (Analyses temporelles, territoriales, structure des contrats et familles de métiers).
  * Intégration de la documentation et des résultats du Data Mining.


---

## Installation sous VS Code

Pour éviter les conflits avec d'autres projets Python, il est recommandé de créer un Environnement Virtuel (`venv`) spécifique à ce projet.


1. **Prérequis**

   Assurez-vous d'avoir **Python** installé (version 3.8+ recommandée).

2. **Installation des dépendances**

   Installez les librairies nécessaires via le fichier `requirements.txt` :

   ```bash
   pip install -r requirements.txt
   ```

---

## Structure des Dossiers

Pour que les scripts fonctionnent sans erreur de chemin, respectez l'arborescence suivante :

```text
PROJET_RACINE/
│
├── DATA_MANAGEMENT_V23.py   # Script de traitement des données
├── DATA_MINING_V14.py       # Script d'analyse textuelle
├── DATAVIZ_V24.py           # Application Streamlit
├── requirements.txt         # Liste des dépendances
├── README.md                # Ce fichier
│
├── CSV/                     # Dossier contenant les données brutes
│   ├── Q23_2013_....csv     # Fichiers sources SAE
│   ├── etalab_stock_....csv # Fichiers sources FINESS
│   └── (Le script y générera le fichier final "Q23_..._n16_FINAL.csv")
│
├── ARTICLE/                 # Dossier pour le NLP
│   ├── SANTE_PLAN_URGENCE.txt   # Texte source
│   ├── france.png               # Masque pour le nuage de mots
│   └── (Le script y générera le nuage de mots et le texte nettoyé)
│
└── COMMENTAIRES/            # Fichiers Markdown pour la Dataviz
    ├── DEFINITIONS.md
    ├── LIENS.md
    ├── BORDEREAU_Q23.md
    ├── ETL_TRAITEMENT.md
    ├── ENSEIGNEMENTS.md
    ├── NLP_METHODOLOGIE.md
    └── PERSPECTIVES.md
```

---

## Lancement des Scripts

L'ordre d'exécution est important car chaque étape produit des fichiers utilisés par la suivante.

### 1. Préparation des données

Lancez d'abord le script de traitement pour générer le fichier consolidé final :

   ```bash
python DATA_MANAGEMENT_V23.py
   ```

[NB : Cette étape peut être effectuée via le notebook : `Projet_SDA7_Complet_3.ipynb`]

### 2. Analyse textuelle

Exécutez le script de mining pour générer le nuage de mots :

   ```bash
python DATA_MINING_V14.py
   ```

### 3. Lancement du Tableau de Bord

Lancez l'application Streamlit :

   ```bash
python -m streamlit run DATAVIZ_V24.py
   ```

---

__Auteurs__ : D. ORFANIDIS & E. N'GUESSAN (Projet SDA7 - DM)
