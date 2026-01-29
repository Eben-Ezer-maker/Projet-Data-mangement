import pandas as pd
import glob
import os
import numpy as np
import unicodedata
import re

# ==============================================================================
# CONFIGURATION DU CHEMIN (MODIFICATION V23 : DYNAMIQUE)
# ==============================================================================
# On récupère le dossier où se trouve ce script (PYTHON_DATA_23.py)
script_dir = os.path.dirname(os.path.abspath(__file__))

# On cible le dossier "CSV" situé dans ce même répertoire
path = os.path.join(script_dir, "CSV")

print(f"--- INITIALISATION ---")
print(f"Répertoire du script : {script_dir}")
print(f"Dossier de données cible : {path}")

if not os.path.exists(path):
    print(f"⚠️ ATTENTION : Le dossier '{path}' est introuvable !")
else:
    print(f"✅ Dossier CSV trouvé.")

# ==============================================================================
# PARTIE 1 : ANNÉES 2013 à 2019
# ==============================================================================
print("--- TRAITEMENT 2013-2019 ---")
fichiers_2013_2019 = glob.glob(os.path.join(path, "*Q23_201*.csv"))

# SÉCURITÉ : Exclusion du fichier intermédiaire ET du fichier global pour éviter les boucles
fichiers_2013_2019 = [f for f in fichiers_2013_2019 if "Q23_2013_a_2019" not in f and "GLOBALISE" not in f]

liste_dfs = []

for fichier in fichiers_2013_2019:
    try:
        df = pd.read_csv(fichier, sep=';', encoding='latin-1')
        liste_dfs.append(df)
    except Exception as e:
        print(f"Erreur fichier {os.path.basename(fichier)} : {e}")

if len(liste_dfs) > 0:
    df_Q23_2013_2019 = pd.concat(liste_dfs, axis=0, ignore_index=True)
    
    # 1. Réorganisation des colonnes 2013-2019
    ordre_cols_2013 = [
        'BOR', 'AN', 'FI', 'FI_EJ', 'PERSO', 
        'EFFCDI', 'ETPCDI', 
        'EFFCDD', 'ETPCDD', 
        'EFFTIT', 'ETPTIT', 
        'EFFPNM', 'ETPPNM'
    ]
    df_Q23_2013_2019 = df_Q23_2013_2019.reindex(columns=ordre_cols_2013)

    # 2. Sauvegarde
    out_path = os.path.join(path, "Q23_2013_a_2019.csv")
    df_Q23_2013_2019.to_csv(out_path, index=False, sep=';', encoding='latin-1')
    print(f"--> Fichier créé : {out_path}")
else:
    print("Aucun fichier pour 2013-2019.")


# ==============================================================================
# PARTIE 2 : ANNÉES 2020 à 2024
# ==============================================================================
print("\n--- TRAITEMENT 2020-2024 ---")
fichiers_2020_2024 = glob.glob(os.path.join(path, "*Q23_202*.csv"))

# SÉCURITÉ : Exclusion du fichier intermédiaire ET du fichier global
fichiers_2020_2024 = [f for f in fichiers_2020_2024 if "Q23_2020_a_2024" not in f and "GLOBALISE" not in f]

liste_dfs = []

for fichier in fichiers_2020_2024:
    try:
        df = pd.read_csv(fichier, sep=';', encoding='latin-1')
        liste_dfs.append(df)
    except Exception as e:
        print(f"Erreur fichier {os.path.basename(fichier)} : {e}")

if len(liste_dfs) > 0:
    df_Q23_2020_2024 = pd.concat(liste_dfs, axis=0, ignore_index=True)

    # 1. Réorganisation des colonnes 2020-2024
    ordre_cols_2020 = [
        'BOR', 'AN', 'FI', 'FI_EJ', 'PERSO', 
        'EFFCDI', 'ETPCDI', 
        'EFFCDD', 'ETPCDD', 
        'EFFTIT', 'ETPTIT', 
        'EFFPNM', 'ETPPNM', 
        'RS'
    ]
    
    df_Q23_2020_2024 = df_Q23_2020_2024.reindex(columns=ordre_cols_2020)

    # 2. Sauvegarde
    out_path = os.path.join(path, "Q23_2020_a_2024.csv")
    df_Q23_2020_2024.to_csv(out_path, index=False, sep=';', encoding='latin-1')
    print(f"--> Fichier créé : {out_path}")
else:
    print("Aucun fichier pour 2020-2024.")


# ==============================================================================
# PARTIE 3 : FUSION DES DOCUMENTS (2013-2019 + 2020-2024)
# ==============================================================================
print("\n--- FUSION GLOBALE 2013-2024 ---")

if 'df_Q23_2013_2019' in locals() and 'df_Q23_2020_2024' in locals():
    
    df_Q23_2013_2024_globalisé = pd.concat([df_Q23_2013_2019, df_Q23_2020_2024], axis=0, ignore_index=True)
    
    print(f"Fusion réussie.")
    print(f"Lignes provenant de 2013-2019 : {len(df_Q23_2013_2019)}")
    print(f"Lignes provenant de 2020-2024 : {len(df_Q23_2020_2024)}")
    print(f"Total final : {len(df_Q23_2013_2024_globalisé)}")

    path_global = os.path.join(path, "Q23_2013_2024_GLOBALISE.csv")
    df_Q23_2013_2024_globalisé.to_csv(path_global, index=False, sep=';', encoding='latin-1')
    
    print(f"--> Fichier GLOBAL sauvegardé ici : {path_global}")

else:
    print("ATTENTION : Impossible de fusionner. L'une des deux périodes manque.")

# Affichage (Les 5 premières et 5 dernières lignes par défaut)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

print("\n--- APERÇU DU FICHIER GLOBAL ---")
print(df_Q23_2013_2024_globalisé)


# ==============================================================================
# PARTIE 4 : Suppression de la colonne 'RS', non significtive
# ==============================================================================
print("\n--- CRÉATION DU DATAFRAME N1 (SANS RS) ---")

# Création du nouveau dataframe en supprimant 'RS' (sans vérification)
df_Q23_2013_2024_glob_n1 = df_Q23_2013_2024_globalisé.drop(columns=['RS'])

# Sauvegarde de ce nouveau dataframe dans un fichier distinct
path_n1 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n1.csv")
df_Q23_2013_2024_glob_n1.to_csv(path_n1, index=False, sep=';', encoding='latin-1')

print(f"--> Nouveau fichier N1 sauvegardé ici : {path_n1}")

# Affichage des dimensions pour comparaison
print(f"Taille ancien DF : {df_Q23_2013_2024_globalisé.shape}")
print(f"Taille nouveau DF (n1) : {df_Q23_2013_2024_glob_n1.shape}")
print(df_Q23_2013_2024_glob_n1.head())


# ==============================================================================
# PARTIE 5 : NETTOYAGE IDENTIFIANTS ET VÉRIFICATION DES DOUBLONS
# ==============================================================================
print("\n--- PARTIE 5 : NETTOYAGE FI/FI_EJ ET DÉTECTION DES DOUBLONS ---")

# Vérification sur le dernier dataframe créé (n1)
if 'df_Q23_2013_2024_glob_n1' in locals():
    
    # --- SOUS-ETAPE 5-1 : Nettoyage de la colonne 'FI' (9 caractères max) ---
    # Conversion en texte, nettoyage des espaces, et conservation des 9 premiers caractères
    df_Q23_2013_2024_glob_n1['FI'] = df_Q23_2013_2024_glob_n1['FI'].astype(str).str.strip().str[:9]

    # --- SOUS-ETAPE 5-2 : Nettoyage de la colonne 'FI_EJ' ---
    # Remplacement par 'FI' si nulle
    df_Q23_2013_2024_glob_n1['FI_EJ'] = df_Q23_2013_2024_glob_n1['FI_EJ'].fillna(df_Q23_2013_2024_glob_n1['FI'])
    # Conservation des 9 premiers caractères
    df_Q23_2013_2024_glob_n1['FI_EJ'] = df_Q23_2013_2024_glob_n1['FI_EJ'].astype(str).str.strip().str[:9]

    # --- SOUS-ETAPE 5-3 : Correction spécifique (SERVICE DE SANTE DES ARMEES) ---
    # Condition : Si FI_EJ = "750821092", alors FI_EJ devient "750810814" (FI reste inchangé)
    mask_correction = df_Q23_2013_2024_glob_n1['FI_EJ'] == "750821092"
    
    nb_corrections = mask_correction.sum()
    if nb_corrections > 0:
        print(f"Application de la correction spécifique sur {nb_corrections} lignes.")
        # Seul FI_EJ est modifié, FI est conservé tel quel
        df_Q23_2013_2024_glob_n1.loc[mask_correction, 'FI_EJ'] = "750810814"

    print("Nettoyage des identifiants (FI/FI_EJ) terminé.")

    # --- SOUS-ETAPE 5-4 : DÉTECTION DES DOUBLONS ---
    
    # 1. Définition de la clé unique théorique
    cle_unique = ['AN', 'FI', 'PERSO']

    # 2. Recherche des doublons
    masque_doublons = df_Q23_2013_2024_glob_n1.duplicated(subset=cle_unique, keep=False)
    
    nb_lignes_doublons = masque_doublons.sum()

    if nb_lignes_doublons > 0:
        print(f"ATTENTION : {nb_lignes_doublons} lignes sont identifiées comme doublons !")
        print(f"Critères de vérification : {cle_unique}")

        # 3. Extraction pour analyse
        df_doublons = df_Q23_2013_2024_glob_n1[masque_doublons].sort_values(by=cle_unique)

        # 4. Sauvegarde du fichier d'analyse
        path_doublons = os.path.join(path, "ANALYSE_DOUBLONS.csv")
        df_doublons.to_csv(path_doublons, index=False, sep=';', encoding='latin-1')
        
        print(f"--> Le détail des doublons a été exporté ici : {path_doublons}")
        
        # Aperçu
        print("\nExemple de doublons trouvés :")
        print(df_doublons[cle_unique].head(6))

    else:
        print(f"SUCCÈS : Aucun doublon détecté.")
        print(f"Chaque combinaison {cle_unique} est bien unique dans le fichier.")

else:
    print("Impossible de vérifier les doublons : Le dataframe n1 n'existe pas.")


# ==============================================================================
# PARTIE 6 : CALCULS DES SOMMES (EFFCDI & ETPCDI)
# ==============================================================================
print("\n--- CALCUL DES SOMMES ---")

# 1. Sécurité : Conversion en nombres (si une case contient du texte, elle devient NaN)
df_Q23_2013_2024_glob_n1['EFFCDI'] = pd.to_numeric(df_Q23_2013_2024_glob_n1['EFFCDI'], errors='coerce')
df_Q23_2013_2024_glob_n1['ETPCDI'] = pd.to_numeric(df_Q23_2013_2024_glob_n1['ETPCDI'], errors='coerce')

# 2. Création du filtre selon les 4 conditions définies
condition = (
    (df_Q23_2013_2024_glob_n1['EFFCDI'].notna()) &   # EFFCDI n'est pas null
    (df_Q23_2013_2024_glob_n1['EFFCDI'] > 0) &       # EFFCDI > 0
    (df_Q23_2013_2024_glob_n1['ETPCDI'].notna()) &   # ETPCDI n'est pas null
    (df_Q23_2013_2024_glob_n1['ETPCDI'] > 0)         # ETPCDI > 0
)

# 3. Application du filtre pour conservation uniquement des lignes concernées
df_filtre = df_Q23_2013_2024_glob_n1[condition]

# 4. Calcul des sommes
somme_effcdi = df_filtre['EFFCDI'].sum()
somme_etpcdi = df_filtre['ETPCDI'].sum()

# 5. Affichage des résultats
print(f"Nombre de lignes répondant aux critères : {len(df_filtre)}")
print(f"Somme EFFCDI : {somme_effcdi:,.2f}") # ,.2f formate avec 2 décimales
print(f"Somme ETPCDI : {somme_etpcdi:,.2f}")


# ==============================================================================
# PARTIE 7 : IMPUTATION DES VALEURS MANQUANTES (CREATION DF N2)
# ==============================================================================
print("\n--- CORRECTION / IMPUTATION DES ETPCDI ---")

# 1. Création du dataframe n2 (Copie indépendante de n1)
df_Q23_2013_2024_glob_n2 = df_Q23_2013_2024_glob_n1.copy()

# 2. Calcul du coefficient (Ratio moyen)
if somme_effcdi != 0:
    ratio_moyen = somme_etpcdi / somme_effcdi
else:
    ratio_moyen = 0
    print("Attention : La somme des EFFCDI est 0, le ratio ne peut être calculé.")

print(f"Ratio calculé (ETP / EFF) : {ratio_moyen:.4f}")

# 3. Définition du filtre sur le nouveau dataframe (n2)
condition_correction = (
    (df_Q23_2013_2024_glob_n2['EFFCDI'].notna()) &              # EFFCDI existe
    (df_Q23_2013_2024_glob_n2['EFFCDI'] > 0) &                  # EFFCDI > 0
    (
        (df_Q23_2013_2024_glob_n2['ETPCDI'].isna()) |           # ETPCDI est vide
        (df_Q23_2013_2024_glob_n2['ETPCDI'] <= 0)               # OU ETPCDI <= 0
    )
)

# Comptage des lignes à modifier
nb_lignes_a_corriger = condition_correction.sum()
print(f"Nombre de lignes à corriger : {nb_lignes_a_corriger}")

# 4. Application de la correction sur n2
# Calcul : EFFCDI de la ligne * ratio (arrondi à 2 chiffres)
df_Q23_2013_2024_glob_n2.loc[condition_correction, 'ETPCDI'] = (
    df_Q23_2013_2024_glob_n2.loc[condition_correction, 'EFFCDI'] * ratio_moyen
).round(2)

print("Correction effectuée.")

# 5. Sauvegarde du fichier n2
path_n2 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n2.csv")
df_Q23_2013_2024_glob_n2.to_csv(path_n2, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n2 sauvegardé ici : {path_n2}")

# Aperçu du n2
print(df_Q23_2013_2024_glob_n2.head())


diff_etp = df_Q23_2013_2024_glob_n2['ETPCDI'].sum() - df_Q23_2013_2024_glob_n1['ETPCDI'].sum()

print(f"\n--- VERIFICATION ---")
print(f"Total ETP avant correction (n1) : {df_Q23_2013_2024_glob_n1['ETPCDI'].sum():,.2f}")
print(f"Total ETP après correction (n2) : {df_Q23_2013_2024_glob_n2['ETPCDI'].sum():,.2f}")
print(f"Volume d'ETP ajouté : +{diff_etp:,.2f}")


# ==============================================================================
# PARTIE 8 : IMPUTATION INVERSE DES EFFCDI (CREATION DF N3)
# ==============================================================================
print("\n--- CORRECTION / IMPUTATION DES EFFCDI (SENS INVERSE) ---")

# 1. Création du dataframe n3 (Copie de n2)
df_Q23_2013_2024_glob_n3 = df_Q23_2013_2024_glob_n2.copy()

# 2. Calcul du coefficient inverse (EFF / ETP)
if somme_etpcdi != 0:
    ratio_inverse = somme_effcdi / somme_etpcdi
else:
    ratio_inverse = 0
    print("Attention : La somme des ETPCDI est 0, le ratio inverse ne peut être calculé.")

print(f"Ratio inverse calculé (EFF / ETP) : {ratio_inverse:.4f}")

# 3. Définition du filtre (AVEC NOUVELLE CONDITION EFF < ETP)
condition_correction_inverse = (
    (df_Q23_2013_2024_glob_n3['ETPCDI'].notna()) &              # ETPCDI existe
    (df_Q23_2013_2024_glob_n3['ETPCDI'] > 0) &                  # ETPCDI > 0
    (
        (df_Q23_2013_2024_glob_n3['EFFCDI'].isna()) |           # EFFCDI est vide
        (df_Q23_2013_2024_glob_n3['EFFCDI'] < df_Q23_2013_2024_glob_n3['ETPCDI']) # OU INCOHERENT (EFF < ETP)
    )
)

# Comptage du nombre de lignes concernées
nb_lignes_inverse = condition_correction_inverse.sum()
print(f"Nombre de lignes à corriger (EFFCDI manquants ou incohérents) : {nb_lignes_inverse}")

# 4. Application de la correction
# Formule : ETP * ratio -> Application de np.ceil pour obtention de l'entier supérieur
vals_calculees = df_Q23_2013_2024_glob_n3.loc[condition_correction_inverse, 'ETPCDI'] * ratio_inverse
df_Q23_2013_2024_glob_n3.loc[condition_correction_inverse, 'EFFCDI'] = np.ceil(vals_calculees)

print("Correction inverse effectuée.")

# 5. Sauvegarde du fichier n3
path_n3 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n3.csv")
df_Q23_2013_2024_glob_n3.to_csv(path_n3, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n3 sauvegardé ici : {path_n3}")

# 6. Vérification des gains
diff_eff = df_Q23_2013_2024_glob_n3['EFFCDI'].sum() - df_Q23_2013_2024_glob_n2['EFFCDI'].sum()

print(f"\n--- VERIFICATION EFFCDI ---")
print(f"Total EFF avant correction (n2) : {df_Q23_2013_2024_glob_n2['EFFCDI'].sum():,.0f}")
print(f"Total EFF après correction (n3) : {df_Q23_2013_2024_glob_n3['EFFCDI'].sum():,.0f}")
print(f"Nombre de personnes (EFF) ajoutées/corrigées : +{diff_eff:,.0f}")


# ==============================================================================
# PARTIE 9 : CALCUL DES SOMMES POUR LES CDD (EFFCDD & ETPCDD)
# ==============================================================================
print("\n--- PARTIE 9 : CALCUL DES SOMMES (CDD) ---")

# 1. Sécurité : Conversion en nombres sur le dernier DF en date (n3)
df_Q23_2013_2024_glob_n3['EFFCDD'] = pd.to_numeric(df_Q23_2013_2024_glob_n3['EFFCDD'], errors='coerce')
df_Q23_2013_2024_glob_n3['ETPCDD'] = pd.to_numeric(df_Q23_2013_2024_glob_n3['ETPCDD'], errors='coerce')

# 2. Création du filtre de référence (là où les deux données sont propres)
condition_cdd = (
    (df_Q23_2013_2024_glob_n3['EFFCDD'].notna()) &   # EFFCDD n'est pas null
    (df_Q23_2013_2024_glob_n3['EFFCDD'] > 0) &       # EFFCDD > 0
    (df_Q23_2013_2024_glob_n3['ETPCDD'].notna()) &   # ETPCDD n'est pas null
    (df_Q23_2013_2024_glob_n3['ETPCDD'] > 0)         # ETPCDD > 0
)

# 3. Calcul des sommes sur l'échantillon fiable
df_filtre_cdd = df_Q23_2013_2024_glob_n3[condition_cdd]
somme_effcdd = df_filtre_cdd['EFFCDD'].sum()
somme_etpcdd = df_filtre_cdd['ETPCDD'].sum()

print(f"Nombre de lignes de référence CDD : {len(df_filtre_cdd)}")
print(f"Somme EFFCDD ref : {somme_effcdd:,.2f}")
print(f"Somme ETPCDD ref : {somme_etpcdd:,.2f}")


# ==============================================================================
# PARTIE 10 : IMPUTATION DES ETPCDD MANQUANTS (CREATION DF N4)
# ==============================================================================
print("\n--- PARTIE 10 : IMPUTATION ETPCDD (CREATION DF N4) ---")

# 1. Création du dataframe n4 (Copie de n3)
df_Q23_2013_2024_glob_n4 = df_Q23_2013_2024_glob_n3.copy()

# 2. Calcul du coefficient (Ratio moyen ETP/EFF pour CDD)
if somme_effcdd != 0:
    ratio_moyen_cdd = somme_etpcdd / somme_effcdd
else:
    ratio_moyen_cdd = 0
    print("Attention : La somme des EFFCDD est 0.")

print(f"Ratio calculé CDD (ETP / EFF) : {ratio_moyen_cdd:.4f}")

# 3. Définition du filtre (EFFCDD ok, mais ETPCDD vide ou nul)
condition_correction_cdd = (
    (df_Q23_2013_2024_glob_n4['EFFCDD'].notna()) & 
    (df_Q23_2013_2024_glob_n4['EFFCDD'] > 0) & 
    (
        (df_Q23_2013_2024_glob_n4['ETPCDD'].isna()) | 
        (df_Q23_2013_2024_glob_n4['ETPCDD'] <= 0)
    )
)

nb_lignes_cdd = condition_correction_cdd.sum()
print(f"Nombre de lignes à corriger (ETPCDD manquants) : {nb_lignes_cdd}")

# 4. Application de la correction
df_Q23_2013_2024_glob_n4.loc[condition_correction_cdd, 'ETPCDD'] = (
    df_Q23_2013_2024_glob_n4.loc[condition_correction_cdd, 'EFFCDD'] * ratio_moyen_cdd
).round(2)

# 5. Sauvegarde N4
path_n4 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n4.csv")
df_Q23_2013_2024_glob_n4.to_csv(path_n4, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n4 sauvegardé : {path_n4}")

# 6. Vérification
diff_etp_cdd = df_Q23_2013_2024_glob_n4['ETPCDD'].sum() - df_Q23_2013_2024_glob_n3['ETPCDD'].sum()
print(f"Volume d'ETP CDD ajouté : +{diff_etp_cdd:,.2f}")


# ==============================================================================
# PARTIE 11 : IMPUTATION INVERSE DES EFFCDD (CREATION DF N5)
# ==============================================================================
print("\n--- PARTIE 11 : IMPUTATION EFFCDD INVERSE (CREATION DF N5) ---")

# 1. Création du dataframe n5 (Copie de n4)
df_Q23_2013_2024_glob_n5 = df_Q23_2013_2024_glob_n4.copy()

# 2. Calcul du coefficient inverse (EFF / ETP pour CDD)
if somme_etpcdd != 0:
    ratio_inverse_cdd = somme_effcdd / somme_etpcdd
else:
    ratio_inverse_cdd = 0

print(f"Ratio inverse calculé CDD (EFF / ETP) : {ratio_inverse_cdd:.4f}")

# 3. Définition du filtre (AVEC NOUVELLE CONDITION EFF < ETP)
condition_inverse_cdd = (
    (df_Q23_2013_2024_glob_n5['ETPCDD'].notna()) & 
    (df_Q23_2013_2024_glob_n5['ETPCDD'] > 0) & 
    (
        (df_Q23_2013_2024_glob_n5['EFFCDD'].isna()) | 
        (df_Q23_2013_2024_glob_n5['EFFCDD'] < df_Q23_2013_2024_glob_n5['ETPCDD']) # OU INCOHERENT (EFF < ETP)
    )
)

nb_lignes_inv_cdd = condition_inverse_cdd.sum()
print(f"Nombre de lignes à corriger (EFFCDD manquants ou incohérents) : {nb_lignes_inv_cdd}")

# 4. Application de la correction (avec np.ceil pour l'entier supérieur)
vals_calc_cdd = df_Q23_2013_2024_glob_n5.loc[condition_inverse_cdd, 'ETPCDD'] * ratio_inverse_cdd
df_Q23_2013_2024_glob_n5.loc[condition_inverse_cdd, 'EFFCDD'] = np.ceil(vals_calc_cdd)

# 5. Sauvegarde N5
path_n5 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n5.csv")
df_Q23_2013_2024_glob_n5.to_csv(path_n5, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n5 sauvegardé : {path_n5}")

# 6. Vérification
diff_eff_cdd = df_Q23_2013_2024_glob_n5['EFFCDD'].sum() - df_Q23_2013_2024_glob_n4['EFFCDD'].sum()
print(f"Nombre de personnes (CDD) ajoutées/corrigées : +{diff_eff_cdd:,.0f}")

# ==============================================================================
# PARTIE 12 : CALCUL DES SOMMES POUR LES TITULAIRES (EFFTIT & ETPTIT)
# ==============================================================================
print("\n--- PARTIE 12 : CALCUL DES SOMMES (TITULAIRES) ---")

# 1. Sécurité : Conversion en nombres sur le dernier DF en date (n5)
df_Q23_2013_2024_glob_n5['EFFTIT'] = pd.to_numeric(df_Q23_2013_2024_glob_n5['EFFTIT'], errors='coerce')
df_Q23_2013_2024_glob_n5['ETPTIT'] = pd.to_numeric(df_Q23_2013_2024_glob_n5['ETPTIT'], errors='coerce')

# 2. Création du filtre de référence (là où les deux données sont propres)
condition_tit = (
    (df_Q23_2013_2024_glob_n5['EFFTIT'].notna()) &   # EFFTIT n'est pas null
    (df_Q23_2013_2024_glob_n5['EFFTIT'] > 0) &       # EFFTIT > 0
    (df_Q23_2013_2024_glob_n5['ETPTIT'].notna()) &   # ETPTIT n'est pas null
    (df_Q23_2013_2024_glob_n5['ETPTIT'] > 0)         # ETPTIT > 0
)

# 3. Calcul des sommes sur l'échantillon fiable
df_filtre_tit = df_Q23_2013_2024_glob_n5[condition_tit]
somme_efftit = df_filtre_tit['EFFTIT'].sum()
somme_etptit = df_filtre_tit['ETPTIT'].sum()

print(f"Nombre de lignes de référence TIT : {len(df_filtre_tit)}")
print(f"Somme EFFTIT ref : {somme_efftit:,.2f}")
print(f"Somme ETPTIT ref : {somme_etptit:,.2f}")


# ==============================================================================
# PARTIE 13 : IMPUTATION DES ETPTIT MANQUANTS (CREATION DF N6)
# ==============================================================================
print("\n--- PARTIE 13 : IMPUTATION ETPTIT (CREATION DF N6) ---")

# 1. Création du dataframe n6 (Copie de n5)
df_Q23_2013_2024_glob_n6 = df_Q23_2013_2024_glob_n5.copy()

# 2. Calcul du coefficient (Ratio moyen ETP/EFF pour TIT)
if somme_efftit != 0:
    ratio_moyen_tit = somme_etptit / somme_efftit
else:
    ratio_moyen_tit = 0
    print("Attention : La somme des EFFTIT est 0.")

print(f"Ratio calculé TIT (ETP / EFF) : {ratio_moyen_tit:.4f}")

# 3. Définition du filtre (EFFTIT ok, mais ETPTIT vide ou nul)
condition_correction_tit = (
    (df_Q23_2013_2024_glob_n6['EFFTIT'].notna()) & 
    (df_Q23_2013_2024_glob_n6['EFFTIT'] > 0) & 
    (
        (df_Q23_2013_2024_glob_n6['ETPTIT'].isna()) | 
        (df_Q23_2013_2024_glob_n6['ETPTIT'] <= 0)
    )
)

nb_lignes_tit = condition_correction_tit.sum()
print(f"Nombre de lignes à corriger (ETPTIT manquants) : {nb_lignes_tit}")

# 4. Application de la correction
df_Q23_2013_2024_glob_n6.loc[condition_correction_tit, 'ETPTIT'] = (
    df_Q23_2013_2024_glob_n6.loc[condition_correction_tit, 'EFFTIT'] * ratio_moyen_tit
).round(2)

# 5. Sauvegarde N6
path_n6 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n6.csv")
df_Q23_2013_2024_glob_n6.to_csv(path_n6, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n6 sauvegardé : {path_n6}")

# 6. Vérification
diff_etp_tit = df_Q23_2013_2024_glob_n6['ETPTIT'].sum() - df_Q23_2013_2024_glob_n5['ETPTIT'].sum()
print(f"Volume d'ETP TIT ajouté : +{diff_etp_tit:,.2f}")


# ==============================================================================
# PARTIE 14 : IMPUTATION INVERSE DES EFFTIT (CREATION DF N7)
# ==============================================================================
print("\n--- PARTIE 14 : IMPUTATION EFFTIT INVERSE (CREATION DF N7) ---")

# 1. Création du dataframe n7 (Copie de n6)
df_Q23_2013_2024_glob_n7 = df_Q23_2013_2024_glob_n6.copy()

# 2. Calcul du coefficient inverse (EFF / ETP pour TIT)
if somme_etptit != 0:
    ratio_inverse_tit = somme_efftit / somme_etptit
else:
    ratio_inverse_tit = 0

print(f"Ratio inverse calculé TIT (EFF / ETP) : {ratio_inverse_tit:.4f}")

# 3. Définition du filtre (AVEC NOUVELLE CONDITION EFF < ETP)
condition_inverse_tit = (
    (df_Q23_2013_2024_glob_n7['ETPTIT'].notna()) & 
    (df_Q23_2013_2024_glob_n7['ETPTIT'] > 0) & 
    (
        (df_Q23_2013_2024_glob_n7['EFFTIT'].isna()) | 
        (df_Q23_2013_2024_glob_n7['EFFTIT'] < df_Q23_2013_2024_glob_n7['ETPTIT']) # OU INCOHERENT (EFF < ETP)
    )
)

nb_lignes_inv_tit = condition_inverse_tit.sum()
print(f"Nombre de lignes à corriger (EFFTIT manquants ou incohérents) : {nb_lignes_inv_tit}")

# 4. Application de la correction (avec np.ceil pour l'entier supérieur)
vals_calc_tit = df_Q23_2013_2024_glob_n7.loc[condition_inverse_tit, 'ETPTIT'] * ratio_inverse_tit
df_Q23_2013_2024_glob_n7.loc[condition_inverse_tit, 'EFFTIT'] = np.ceil(vals_calc_tit)

# 5. Sauvegarde N7
path_n7 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n7.csv")
df_Q23_2013_2024_glob_n7.to_csv(path_n7, index=False, sep=';', encoding='latin-1')
print(f"--> Fichier n7 sauvegardé : {path_n7}")

# 6. Vérification
diff_eff_tit = df_Q23_2013_2024_glob_n7['EFFTIT'].sum() - df_Q23_2013_2024_glob_n6['EFFTIT'].sum()
print(f"Nombre de personnes (TIT) ajoutées/corrigées : +{diff_eff_tit:,.0f}")


# ==============================================================================
# PARTIE 15 : SUPPRESSION DES LIGNES SANS EFFECTIFS (CREATION DF N8)
# ==============================================================================
print("\n--- PARTIE 15 : NETTOYAGE FINAL (SUPPRESSION LIGNES VIDES) ---")

# 1. Création du dataframe n8 (Copie de n7)
df_Q23_2013_2024_glob_n8 = df_Q23_2013_2024_glob_n7.copy()

# 2. Définition des colonnes à vérifier
cols_metrics = ['EFFCDI', 'ETPCDI', 'EFFCDD', 'ETPCDD', 'EFFTIT', 'ETPTIT']

# 3. Création du filtre "A GARDER"
# Logique : Conservation de la ligne si au moins UNE des colonnes contient une valeur > 0
# (Remplacement préalable des NaN par 0 pour comparaison simplifiée)
condition_garder = (df_Q23_2013_2024_glob_n8[cols_metrics].fillna(0) > 0).any(axis=1)

# 4. Application du filtre
df_clean = df_Q23_2013_2024_glob_n8[condition_garder]

# Calcul du nombre de lignes supprimées
nb_lignes_avant = len(df_Q23_2013_2024_glob_n8)
nb_lignes_apres = len(df_clean)
nb_supprimees = nb_lignes_avant - nb_lignes_apres

print(f"Nombre de lignes avant nettoyage : {nb_lignes_avant}")
print(f"Nombre de lignes supprimées (tous indicateurs nuls ou vides) : {nb_supprimees}")
print(f"Nombre de lignes restantes : {nb_lignes_apres}")

# 5. Sauvegarde du fichier FINAL (n8)
path_n8 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n8.csv")
df_clean.to_csv(path_n8, index=False, sep=';', encoding='latin-1')

print(f"--> Fichier FINAL NETTOYÉ (n8) sauvegardé ici : {path_n8}")

# Aperçu final
print("\n--- APERÇU FINAL ---")
print(df_clean.head())


# ==============================================================================
# PARTIE 16 : RECALCUL DES TOTAUX PNM (EFFPNM & ETPPNM) - CREATION DF N9
# ==============================================================================
print("\n--- PARTIE 16 : RECALCUL ET ÉCRASEMENT DES COLONNES PNM ---")

# 1. Création du dataframe n9 (Copie de df_clean issu de la partie 15)
df_Q23_2013_2024_glob_n9 = df_clean.copy()

# 2. Recalcul de EFFPNM (Somme des effectifs)
# Utilisation de fillna(0) pour que "5 + NaN" donne 5 et non NaN
df_Q23_2013_2024_glob_n9['EFFPNM'] = (
    df_Q23_2013_2024_glob_n9['EFFCDI'].fillna(0) + 
    df_Q23_2013_2024_glob_n9['EFFCDD'].fillna(0) + 
    df_Q23_2013_2024_glob_n9['EFFTIT'].fillna(0)
)

# 3. Recalcul de ETPPNM (Somme des ETP)
df_Q23_2013_2024_glob_n9['ETPPNM'] = (
    df_Q23_2013_2024_glob_n9['ETPCDI'].fillna(0) + 
    df_Q23_2013_2024_glob_n9['ETPCDD'].fillna(0) + 
    df_Q23_2013_2024_glob_n9['ETPTIT'].fillna(0)
)

# Arrondissement des ETP à 2 décimales pour la propreté
df_Q23_2013_2024_glob_n9['ETPPNM'] = df_Q23_2013_2024_glob_n9['ETPPNM'].round(2)

print("Les colonnes EFFPNM et ETPPNM ont été écrasées par la somme des composants (CDI+CDD+TIT).")

# 4. Sauvegarde du fichier N9 (FINAL)
path_n9 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n9.csv")
df_Q23_2013_2024_glob_n9.to_csv(path_n9, index=False, sep=';', encoding='latin-1')

print(f"--> Fichier n9 FINAL sauvegardé ici : {path_n9}")

# 5. Affichage final de contrôle
print("\n--- APERÇU N9 FINAL ---")
cols_to_show = ['EFFCDI', 'EFFCDD', 'EFFTIT', 'EFFPNM', 'ETPCDI', 'ETPCDD', 'ETPTIT', 'ETPPNM']
print(df_Q23_2013_2024_glob_n9[cols_to_show].head())


# ==============================================================================
# PARTIE 17 : RECUPERATION NOMENCLATURE (EXTRACTION BRUTE)
# ==============================================================================
print("\n--- PARTIE 17 : EXTRACTION NOMENCLATURE PNM (SOURCE) ---")

url_nomenclature = "https://www.sae.drees-faq.sante.gouv.fr/sites/sae.drees-faq.sante.gouv.fr/files/2025-04/Nomenclatures_2024.xls"

try:
    print(f"Téléchargement et lecture en cours depuis : {url_nomenclature} ...")
    
    # 1. Lecture du fichier Excel
    # header=3 : La ligne 4 (index 3) contient les entêtes
    # usecols="B:D" : Conservation uniquement des colonnes B, C et D
    # nrows=297 : Lecture des données de la ligne 5 à 301
    df_nomenclature = pd.read_excel(
        url_nomenclature, 
        sheet_name="PNM", 
        header=3, 
        usecols="B:D",
        nrows=297 
    )

    # 2. Renommage immédiat des colonnes pour propreté du travail
    # B -> CODE, C -> LIBELLE, D -> NIVEAU
    df_nomenclature.columns = ['CODE', 'LIBELLE', 'NIVEAU']

    # 3. Nettoyage technique
    # Suppression si le CODE est NaN (vide)
    df_nomenclature = df_nomenclature.dropna(subset=['CODE'])
    
    # Forçage de la colonne CODE en texte propre (suppression des espaces invisibles)
    df_nomenclature['CODE'] = df_nomenclature['CODE'].astype(str).str.strip()

    print(f"Extraction terminée. Nombre de lignes brutes conservées : {len(df_nomenclature)}")

    # Sauvegarde de la version brute en CSV
    path_nomenclature_raw = os.path.join(path, "Nomenclature_PNM_brute.csv")
    df_nomenclature.to_csv(path_nomenclature_raw, index=False, sep=';', encoding='latin-1')
    print(f"--> Fichier brut sauvegardé : {path_nomenclature_raw}")

    # --- SOUS-ETAPE 17-1 : CRÉATION DE LA COPIE EN MÉMOIRE ---
    # Création d'une copie indépendante avant que df_nomenclature ne soit modifié en Partie 18
    df_nomenclature_brute = df_nomenclature.copy()
    print("Variable 'df_nomenclature_brute' sécurisée en mémoire.")


except Exception as e:
    print(f"ERREUR CRITIQUE Part 17 : {e}")


# ==============================================================================
# PARTIE 18 : TOILETTAGE DE LA NOMENCLATURE (AJOUTS ET MODIFICATIONS)
# ==============================================================================
print("\n--- PARTIE 18 : TOILETTAGE DE LA NOMENCLATURE ---")

# Travail sur le dataframe 'df_nomenclature' issu de la partie 17

if 'df_nomenclature' in locals():
    
    # 1. Ajout des nouvelles lignes
    print("Ajout des lignes 1500, 9999 et 999H...")
    
    nouvelles_lignes = pd.DataFrame([
        {'CODE': '1500', 'LIBELLE': 'Directeur des soins (yc directeurs de soins infirmiers)', 'NIVEAU': 2},
        {'CODE': '9999', 'LIBELLE': 'Total sages-femmes et personnels non medicaux', 'NIVEAU': 0},
        {'CODE': '999H', 'LIBELLE': 'Total personnels non medicaux hors sages-femmes', 'NIVEAU': 0}
    ])

    # Fusion
    df_nomenclature = pd.concat([df_nomenclature, nouvelles_lignes], ignore_index=True)

    # 2. Modification des libellés existants
    print("Modification des libellés (1000, 2000, 3000, 4000, 5000)...")

    # Dictionnaire : CODE -> Nouveau LIBELLE
    updates = {
        '1000': "Total personnel de direction et personnels administratifs",
        '2000': "Total personnels des services de soins",
        '3000': "Total personnels éducatifs et sociaux",
        '4000': "Total personnels médico-techniques",
        '5000': "Total personnels techniques et ouvriers"
    }

    for code_sae, nouveau_libelle in updates.items():
        # Recherche de la ligne correspondant au code
        mask = df_nomenclature['CODE'] == code_sae
        # Mise à jour du libellé
        df_nomenclature.loc[mask, 'LIBELLE'] = nouveau_libelle

    # 3. Sauvegarde finale
    # Tri par CODE pour propreté (les ajouts seront bien placés)
    df_nomenclature = df_nomenclature.sort_values(by='CODE')

    path_nomenclature_final = os.path.join(path, "Nomenclature_PNM.csv")
    df_nomenclature.to_csv(path_nomenclature_final, index=False, sep=';', encoding='latin-1')
    
    print(f"--> Fichier Nomenclature TOILETTÉ sauvegardé ici : {path_nomenclature_final}")
    print(f"    Nombre total de lignes : {len(df_nomenclature)}")
    
    # Aperçu de vérification (lignes modifiées et ajoutées)
    codes_verif = ['1000', '1500', '2000', '3000', '4000', '5000', '9999', '999H']
    print("\n--- Vérification des lignes clés ---")
    print(df_nomenclature[df_nomenclature['CODE'].isin(codes_verif)])

else:
    print("Impossible d'exécuter la Partie 18 : La Partie 17 a échoué.")


# ==============================================================================
# PARTIE 19 : JOINTURE AVEC LA NOMENCLATURE (AJOUT DES LIBELLÉS) - CREATION DF N10
# ==============================================================================
print("\n--- PARTIE 19 : JOINTURE ET INSERTION DES LIBELLÉS ---")

# Vérification de la présence des dataframes nécessaires
if 'df_Q23_2013_2024_glob_n9' in locals() and 'df_nomenclature' in locals():
    
    # 1. Création du dataframe n10 (Copie de n9)
    df_Q23_2013_2024_glob_n10 = df_Q23_2013_2024_glob_n9.copy()

    # 2. Préparation de la clé de jointure dans la nomenclature
    # Règle : PERSO = "N" + CODE
    # Création d'une colonne temporaire 'KEY_JOIN' dans la nomenclature pour faire le match
    df_nomenclature['KEY_JOIN'] = "N" + df_nomenclature['CODE'].astype(str).str.strip()

    # 3. Réalisation de la jointure (Left Join pour garder toutes les lignes de données)
    # Récupération uniquement de la colonne 'LIBELLE' via la clé
    df_Q23_2013_2024_glob_n10 = pd.merge(
        df_Q23_2013_2024_glob_n10,
        df_nomenclature[['KEY_JOIN', 'LIBELLE']],
        left_on='PERSO',
        right_on='KEY_JOIN',
        how='left'
    )

    # 4. Réorganisation des colonnes (Insertion de LIBELLE après PERSO)
    colonnes = list(df_Q23_2013_2024_glob_n10.columns)
    
    # Retrait des colonnes techniques ou mal placées
    if 'KEY_JOIN' in colonnes: colonnes.remove('KEY_JOIN') # Suppression de la clé si elle est passée (rare avec merge)
    if 'LIBELLE' in colonnes: colonnes.remove('LIBELLE')   # Retrait de la fin pour replacement

    # Recherche de la position de PERSO
    try:
        index_perso = colonnes.index('PERSO')
        # Insertion de LIBELLE juste après (index + 1)
        colonnes.insert(index_perso + 1, 'LIBELLE')
    except ValueError:
        print("ATTENTION : Colonne PERSO introuvable. LIBELLE sera placé à la fin.")
        colonnes.append('LIBELLE')

    # Réapplication de l'ordre
    df_Q23_2013_2024_glob_n10 = df_Q23_2013_2024_glob_n10[colonnes]

    # 5. Sauvegarde du fichier N10
    path_n10 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n10_AVEC_LIBELLES.csv")
    df_Q23_2013_2024_glob_n10.to_csv(path_n10, index=False, sep=';', encoding='latin-1')

    print(f"--> Fichier n10 (Final avec Libellés) sauvegardé ici : {path_n10}")
    
    # 6. Vérification visuelle
    print("\n--- APERÇU FINAL (Avec Libellés) ---")
    cols_verif = ['PERSO', 'LIBELLE', 'EFFCDI'] # Observation autour de la jointure
    print(df_Q23_2013_2024_glob_n10[cols_verif].head())

    # Audit : nombre de lignes sans libellé
    nb_manquants = df_Q23_2013_2024_glob_n10['LIBELLE'].isna().sum()
    if nb_manquants > 0:
        print(f"\nATTENTION : Il y a {nb_manquants} codes PERSO qui n'ont pas trouvé de correspondance dans la nomenclature.")
    else:
        print("\nSUCCÈS : 100% des codes PERSO ont été traduits en Libellés.")

else:
    print("ERREUR : Les dataframes précédents (n9 ou nomenclature) ne sont pas en mémoire.")


# ==============================================================================
# PARTIE 20 : SUPPRESSION DES LIGNES SANS LIBELLÉ ET DES TOTAUX (CRÉATION DF N11)
# ==============================================================================
print("\n--- PARTIE 20 : NETTOYAGE (CODES INCONNUS ET LIGNES 'TOTAL') ---")

if 'df_Q23_2013_2024_glob_n10' in locals():
    
    # 1. Création du dataframe n11 (Copie de n10)
    df_Q23_2013_2024_glob_n11 = df_Q23_2013_2024_glob_n10.copy()
    nb_lignes_initial = len(df_Q23_2013_2024_glob_n11)

    # --- SOUS-ETAPE 20-1 : Suppression des codes inconnus (Libellé NaN) ---
    df_Q23_2013_2024_glob_n11 = df_Q23_2013_2024_glob_n11.dropna(subset=['LIBELLE'])
    
    nb_apres_nan = len(df_Q23_2013_2024_glob_n11)
    nb_supprimees_nan = nb_lignes_initial - nb_apres_nan
    print(f"Lignes supprimées (Code PERSO inconnu) : {nb_supprimees_nan}")

    # --- SOUS-ETAPE 20-2 : Suppression des lignes de 'Total' ---
    # Filtrage pour ne garder que ce qui ne commence PAS par "Total"
    # L'opérateur '~' signifie l'inverse (NOT)
    masque_total = df_Q23_2013_2024_glob_n11['LIBELLE'].astype(str).str.startswith("Total")
    df_Q23_2013_2024_glob_n11 = df_Q23_2013_2024_glob_n11[~masque_total]

    nb_final = len(df_Q23_2013_2024_glob_n11)
    nb_supprimees_total = nb_apres_nan - nb_final
    print(f"Lignes supprimées (Libellés 'Total...') : {nb_supprimees_total}")

    # --- SOUS-ETAPE 20-3 : Bilan et sauvegarde ---
    print(f"--- Bilan nettoyage ---")
    print(f"Total lignes avant : {nb_lignes_initial}")
    print(f"Total lignes après : {nb_final}")

    path_n11 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n11.csv")
    df_Q23_2013_2024_glob_n11.to_csv(path_n11, index=False, sep=';', encoding='latin-1')

    print(f"--> Fichier n11 sauvegardé ici : {path_n11}")
    
    # Aperçu de contrôle
    print("\n--- APERÇU N11 ---")
    print(df_Q23_2013_2024_glob_n11[['PERSO', 'LIBELLE', 'EFFPNM']].head())

else:
    print("ERREUR : Impossible de créer n11, le dataframe n10 n'existe pas.")


# ==============================================================================
# PARTIE 21 : AJOUT DE LA COLONNE REGROUPEMENT (VIA NOMENCLATURE BRUTE) - CREATION DF N12
# ==============================================================================
print("\n--- PARTIE 21 : HIERARCHISATION (AJOUT DU REGROUPEMENT) ---")

# Note : Utilisation de 'df_nomenclature_brute' au lieu de 'df_nomenclature'
if 'df_Q23_2013_2024_glob_n11' in locals() and 'df_nomenclature_brute' in locals():
    
    # 1. Création du dataframe n12 (Copie de n11)
    df_Q23_2013_2024_glob_n12 = df_Q23_2013_2024_glob_n11.copy()

    # 2. Création de la clé de jointure temporaire dans n12
    # Logique : 2 premiers caractères de PERSO + "000"
    # Exemple : "N2100" -> "N2" -> "N2000"
    df_Q23_2013_2024_glob_n12['KEY_REGROUP'] = df_Q23_2013_2024_glob_n12['PERSO'].astype(str).str[:2] + "000"

    # 3. Préparation de la nomenclature BRUTE pour la jointure
    # Création de la clé de jointure (N + Code) sur la version brute car elle n'a pas été préparée en Partie 19
    # Utilisation de .copy() pour éviter les avertissements pandas sur les modifications de vue
    df_regroup_source = df_nomenclature_brute.copy()
    df_regroup_source['KEY_JOIN'] = "N" + df_regroup_source['CODE'].astype(str).str.strip()

    # 4. Jointure avec la source BRUTE
    # Récupération du LIBELLE de la nomenclature brute pour le mettre dans REGROUPEMENT
    df_Q23_2013_2024_glob_n12 = pd.merge(
        df_Q23_2013_2024_glob_n12,
        df_regroup_source[['KEY_JOIN', 'LIBELLE']], 
        left_on='KEY_REGROUP',
        right_on='KEY_JOIN',
        how='left'
    )

    # 5. Renommage et nettoyage
    # 'LIBELLE_y' (venant de la brute) devient 'REGROUPEMENT'
    # 'LIBELLE_x' (déjà présent dans n11) reste 'LIBELLE'
    df_Q23_2013_2024_glob_n12 = df_Q23_2013_2024_glob_n12.rename(columns={'LIBELLE_y': 'REGROUPEMENT', 'LIBELLE_x': 'LIBELLE'})

    # 6. Réorganisation des colonnes (Insertion de REGROUPEMENT après LIBELLE)
    colonnes = list(df_Q23_2013_2024_glob_n12.columns)
    
    # Nettoyage des colonnes techniques
    cols_a_retirer = ['KEY_REGROUP', 'KEY_JOIN']
    for c in cols_a_retirer:
        if c in colonnes: colonnes.remove(c)
    
    # Placement de REGROUPEMENT
    if 'REGROUPEMENT' in colonnes: colonnes.remove('REGROUPEMENT')
    
    try:
        index_libelle = colonnes.index('LIBELLE')
        colonnes.insert(index_libelle + 1, 'REGROUPEMENT')
    except ValueError:
        colonnes.append('REGROUPEMENT')

    # Application de l'ordre final
    df_Q23_2013_2024_glob_n12 = df_Q23_2013_2024_glob_n12[colonnes]

    # 7. Sauvegarde du fichier N12
    path_n12 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n12.csv")
    df_Q23_2013_2024_glob_n12.to_csv(path_n12, index=False, sep=';', encoding='latin-1')

    print(f"--> Fichier n12 (Avec Regroupement via Brute) sauvegardé ici : {path_n12}")
    
    # 8. Vérification visuelle
    print("\n--- APERÇU N12 (Contrôle Regroupement) ---")
    cols_verif = ['PERSO', 'LIBELLE', 'REGROUPEMENT']
    print(df_Q23_2013_2024_glob_n12[cols_verif].head(10))
    
    # Vérification des échecs de regroupement
    nb_sans_groupe = df_Q23_2013_2024_glob_n12['REGROUPEMENT'].isna().sum()
    if nb_sans_groupe > 0:
        print(f"INFO : {nb_sans_groupe} lignes n'ont pas trouvé de famille parente dans la nomenclature brute.")

else:
    print("ERREUR : 'df_Q23_2013_2024_glob_n11' ou 'df_nomenclature_brute' manquant.")


# ==============================================================================
# PARTIE 22 : CONSOLIDATION HISTORIQUE ETALAB (2024 -> 2012)
# ==============================================================================
print("\n--- PARTIE 22 : CONSOLIDATION HISTORIQUE ETALAB (WATERFALL) ---")

# 1. Configuration
annees = range(2024, 2011, -1) # De 2024 à 2012 (pas de -1)
colonnes_utiles = [
    'nofinessej', 'rs', 'region', 'libregion', 'departement', 
    'libdepartement', 'libelle_routage', 'statutjuridique', 
    'libstatutjuridique', 'siren'
]

# DataFrame maître accumulant les données uniques
df_etalab_master = pd.DataFrame(columns=colonnes_utiles)

# Set pour stockage des IDs déjà vus (recherche ultra-rapide)
finess_deja_vus = set()

print(f"Démarrage de la consolidation sur {len(annees)} années...")

for annee in annees:
    nom_fichier = f"etalab_stock_ej_{annee}1231.csv"
    chemin_fichier = os.path.join(path, nom_fichier)
    
    if os.path.exists(chemin_fichier):
        try:
            # Lecture du fichier de l'année
            # Lecture en string pour éviter les problèmes de conversion
            df_temp = pd.read_csv(chemin_fichier, sep=';', encoding='latin-1', dtype=str, low_memory=False)
            
            # Vérification des colonnes : conservation uniquement des colonnes existantes
            cols_presentes = [c for c in colonnes_utiles if c in df_temp.columns]
            df_temp = df_temp[cols_presentes]
            
            # Nettoyage des IDs (suppression espaces et conversion texte)
            df_temp['nofinessej'] = df_temp['nofiness' if 'nofiness' in df_temp.columns else 'nofinessej'].astype(str).str.strip()
            # Note : Parfois la colonne s'appelle 'nofiness' dans les vieux fichiers, gestion du cas
            if 'nofinessej' not in df_temp.columns and 'nofiness' in df_temp.columns:
                 df_temp.rename(columns={'nofiness': 'nofinessej'}, inplace=True)

            # --- LE COEUR DU SYSTÈME (FILTRE) ---
            # Conservation des lignes dont le nofinessej N'EST PAS dans le set
            nb_avant = len(df_temp)
            df_nouveaux = df_temp[~df_temp['nofinessej'].isin(finess_deja_vus)]
            nb_apres = len(df_nouveaux)
            
            if nb_apres > 0:
                # Ajout au master
                df_etalab_master = pd.concat([df_etalab_master, df_nouveaux], ignore_index=True)
                
                # Mise à jour de la liste des exclus pour les prochaines années
                finess_deja_vus.update(df_nouveaux['nofinessej'].unique())
                
                print(f"[{annee}] Fichier chargé. {nb_apres} EJ uniques ajoutées (Total Master: {len(df_etalab_master)})")
            else:
                print(f"[{annee}] Fichier chargé mais aucune nouvelle EJ trouvée (toutes déjà présentes en {annee+1}+).")

        except Exception as e:
            print(f"[{annee}] ERREUR de lecture sur {nom_fichier} : {e}")
    else:
        print(f"[{annee}] Fichier non trouvé : {nom_fichier}")

# --- SOUS-ETAPE 22-1 : TOILETTAGE DE LA COLONNE LIBELLE_ROUTAGE ---
print("Nettoyage des libellés de routage (Suppression CEDEX)...")
if 'libelle_routage' in df_etalab_master.columns:
    # 1. Conversion en texte pour éviter les erreurs
    df_etalab_master['libelle_routage'] = df_etalab_master['libelle_routage'].astype(str)
    
    # 2. Suppression de "CEDEX" et ce qui suit
    # Regex : \s* cherche 0 ou plusieurs espaces avant le mot
    # CEDEX.* cherche le mot CEDEX et tout ce qui suit jusqu'à la fin de la ligne
    df_etalab_master['libelle_routage'] = df_etalab_master['libelle_routage'].str.replace(r'\s*CEDEX.*', '', regex=True)
    
    # 3. Suppression des espaces début/fin (strip)
    df_etalab_master['libelle_routage'] = df_etalab_master['libelle_routage'].str.strip()
    
    # 4. Renommage de la colonne
    df_etalab_master.rename(columns={'libelle_routage': 'COMMUNE'}, inplace=True)
    print("Colonne 'libelle_routage' nettoyée et renommée en 'COMMUNE'.")

# --- SOUS-ETAPE 22-2 : TOILETTAGE DE LA COLONNE RS ---
print("Nettoyage de la colonne RS (Accents, ponctuation, caractères spéciaux)...")
if 'rs' in df_etalab_master.columns:
    # Fonction de nettoyage
    def clean_rs(text):
        if pd.isna(text): return ""
        text = str(text).upper()
        # 1. Suppression des accents (Normalisation NFKD)
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
        # 2. Suppression de tout ce qui n'est pas Lettre, Chiffre ou Espace
        text = re.sub(r'[^A-Z0-9\s]', ' ', text)
        # 3. Nettoyage des espaces multiples
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    # Application
    df_etalab_master['rs'] = df_etalab_master['rs'].apply(clean_rs)
    print("Colonne 'rs' nettoyée.")

# --- SOUS-ETAPE 22-3 : TOILETTAGE DE LA COLONNE LIBDEPARTEMENT ---
print("Nettoyage de la colonne libdepartement (Caractères spéciaux, espaces)...")
if 'libdepartement' in df_etalab_master.columns:
    # 1. Conversion en texte
    df_etalab_master['libdepartement'] = df_etalab_master['libdepartement'].astype(str)
    
    # 2. Suppression des caractères spéciaux (Conservation uniquement Lettres, Chiffres, Espaces)
    # Cohérence avec 'rs' : retrait des accents et conservation A-Z 0-9.
    # Note : Demande utilisateur "retirer les caractères spéciaux".
    
    def clean_libdep(text):
        if pd.isna(text): return ""
        # Normalisation pour suppression des accents
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
        # Conservation uniquement des caractères alphanumériques et espaces
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        # Nettoyage des espaces
        return text.strip()

    df_etalab_master['libdepartement'] = df_etalab_master['libdepartement'].apply(clean_libdep)
    print("Colonne 'libdepartement' nettoyée.")

# 2. Sauvegarde du référentiel consolidé
path_etalab_master = os.path.join(path, "Referentiel_ETALAB_CONSOLIDE_2012_2024.csv")
df_etalab_master.to_csv(path_etalab_master, index=False, sep=';', encoding='latin-1')

print(f"\n--> Référentiel ETALAB Consolidé sauvegardé ici : {path_etalab_master}")
print(f"    Nombre total d'entités juridiques uniques : {len(df_etalab_master)}")

# Aperçu
print(df_etalab_master.head())


# ==============================================================================
# PARTIE 23 : JOINTURE ETALAB, RENOMMAGE MAJ ET REORDONNANCEMENT - CREATION DF N13
# ==============================================================================
print("\n--- PARTIE 23 : ENRICHISSEMENT VIA REFERENTIEL ETALAB CONSOLIDÉ ---")

if 'df_Q23_2013_2024_glob_n12' in locals() and 'df_etalab_master' in locals():
    
    # 1. Création du dataframe n13
    df_Q23_2013_2024_glob_n13 = df_Q23_2013_2024_glob_n12.copy()

    # 2. Préparation des clés de jointure (Harmonisation en texte)
    df_Q23_2013_2024_glob_n13['KEY_FI_EJ'] = df_Q23_2013_2024_glob_n13['FI_EJ'].fillna('').astype(str).str.strip()
    df_etalab_master['nofinessej'] = df_etalab_master['nofinessej'].fillna('').astype(str).str.strip()

    # 3. Liste précise des colonnes demandées (sans 'rs' si non demandé, ou ajout si nécessaire)
    # Mise à jour : 'libelle_routage' a été renommé en 'COMMUNE' dans la partie 22
    cols_source = [
        'rs', 'COMMUNE', 'departement', 'libdepartement', 
        'region', 'libregion', 'statutjuridique', 'libstatutjuridique', 'siren'
    ]
    
    # Colonnes nécessaires pour le merge (source + clé)
    cols_merge = cols_source + ['nofinessej']

    # 4. Réalisation de la jointure
    print("Jointure en cours...")
    df_Q23_2013_2024_glob_n13 = pd.merge(
        df_Q23_2013_2024_glob_n13,
        df_etalab_master[cols_merge], # Sélection uniquement de ce qui est utile
        left_on='KEY_FI_EJ',
        right_on='nofinessej',
        how='left'
    )

    print(f"Jointure terminée. Dimensions : {df_Q23_2013_2024_glob_n13.shape}")

    # 5. Renommage des colonnes en MAJUSCULES
    rename_dict = {col: col.upper() for col in cols_source}
    df_Q23_2013_2024_glob_n13.rename(columns=rename_dict, inplace=True)
    
    # Liste des colonnes cibles (en majuscules)
    cols_finales_maj = [col.upper() for col in cols_source]

    # 6. Réorganisation des colonnes : Placement des nouvelles colonnes APRÈS 'FI_EJ'
    
    all_cols = list(df_Q23_2013_2024_glob_n13.columns)
    
    # Nettoyage des colonnes techniques (clés)
    if 'KEY_FI_EJ' in all_cols: all_cols.remove('KEY_FI_EJ')
    if 'nofinessej' in all_cols: all_cols.remove('nofinessej')
    
    # Retrait temporaire les nouvelles colonnes (qui sont à la fin après le merge) pour replacement
    for c in cols_finales_maj:
        if c in all_cols: all_cols.remove(c)

    # Insertion au bon endroit
    try:
        index_target = all_cols.index('FI_EJ')
        # Insertion du bloc entier juste après FI_EJ
        new_order = all_cols[:index_target+1] + cols_finales_maj + all_cols[index_target+1:]
    except ValueError:
        print("ATTENTION : Colonne FI_EJ introuvable. Ajout à la fin.")
        new_order = all_cols + cols_finales_maj

    # Application de l'ordre
    df_Q23_2013_2024_glob_n13 = df_Q23_2013_2024_glob_n13[new_order]

    # 7. Sauvegarde du fichier N13 (Final consolidé)
    path_n13 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n13_ETALAB.csv")
    df_Q23_2013_2024_glob_n13.to_csv(path_n13, index=False, sep=';', encoding='latin-1')

    print(f"--> Fichier n13 (Enrichi ETALAB) sauvegardé ici : {path_n13}")
    
    # 8. Vérification / Bilan
    nb_match = df_Q23_2013_2024_glob_n13['LIBREGION'].notna().sum()
    total = len(df_Q23_2013_2024_glob_n13)
    pct_match = (nb_match / total) * 100 if total > 0 else 0
    
    print(f"\n--- BILAN DE L'ENRICHISSEMENT ---")
    print(f"Taux de couverture (lignes avec région trouvée) : {pct_match:.2f}%")
    
    # Aperçu avec les nouvelles colonnes
    cols_demo = ['FI_EJ', 'REGION', 'LIBDEPARTEMENT', 'STATUTJURIDIQUE']
    print(df_Q23_2013_2024_glob_n13[cols_demo].head())

else:
    print("ERREUR : 'df_Q23_2013_2024_glob_n12' ou 'df_etalab_master' manquant.")


# ==============================================================================
# PARTIE 24 : STANDARDISATION DES RÉGIONS (SOURCE 2024) - CREATION DF N14
# ==============================================================================
print("\n--- PARTIE 24 : CORRECTION ET STANDARDISATION DES RÉGIONS ---")

# 1. Identification du fichier source 2024 (le plus récent utilisé en Partie 22)
# Note : la boucle allait de 2024 à 2012, donc 2024 est le premier
chemin_source_2024 = os.path.join(path, "etalab_stock_ej_20241231.csv")

if os.path.exists(chemin_source_2024) and 'df_Q23_2013_2024_glob_n13' in locals():
    
    print(f"Chargement du référentiel régions depuis : {os.path.basename(chemin_source_2024)}")
    
    # 2. Création de df_regions_actuelles
    # Lecture uniquement des 3 colonnes demandées
    df_regions_actuelles = pd.read_csv(
        chemin_source_2024,
        sep=';',
        encoding='latin-1',
        dtype=str,
        usecols=['departement', 'region', 'libregion']
    )
    
    # Suppression des doublons de lignes pour obtention d'un référentiel unique
    df_regions_actuelles = df_regions_actuelles.drop_duplicates()
    
    print(f"Référentiel chargé. {len(df_regions_actuelles)} associations Département/Région uniques.")

    # 3. Préparation pour la correction
    # Correction : Utilisation de .rename() au lieu de remplacer la liste des colonnes
    # Garantie que 'departement' devient bien 'DEPARTEMENT', peu importe l'ordre dans le fichier
    df_regions_actuelles = df_regions_actuelles.rename(columns={
        'departement': 'DEPARTEMENT',
        'region': 'REGION_REF',
        'libregion': 'LIBREGION_REF'
    })
    
    # 4. Création de n14 (Copie de n13)
    df_Q23_2013_2024_glob_n14 = df_Q23_2013_2024_glob_n13.copy()
    
    # 5. Application de la correction via Jointure
    # Jointure de n14 avec le référentiel sur la colonne DEPARTEMENT
    # Sécurité : assurance du type string des deux côtés
    df_Q23_2013_2024_glob_n14['DEPARTEMENT'] = df_Q23_2013_2024_glob_n14['DEPARTEMENT'].astype(str)
    df_regions_actuelles['DEPARTEMENT'] = df_regions_actuelles['DEPARTEMENT'].astype(str)

    df_Q23_2013_2024_glob_n14 = pd.merge(
        df_Q23_2013_2024_glob_n14,
        df_regions_actuelles,
        on='DEPARTEMENT',
        how='left'
    )
    
    # Mises à jour conditionnelles :
    # Utilisation de la région du référentiel 2024 si trouvée (REGION_REF non nul).
    # Sinon, conservation de l'ancienne valeur.
    
    # Mise à jour des codes REGION
    mask_update = df_Q23_2013_2024_glob_n14['REGION_REF'].notna()
    df_Q23_2013_2024_glob_n14.loc[mask_update, 'REGION'] = df_Q23_2013_2024_glob_n14.loc[mask_update, 'REGION_REF']
    
    # Mise à jour des libellés LIBREGION
    df_Q23_2013_2024_glob_n14.loc[mask_update, 'LIBREGION'] = df_Q23_2013_2024_glob_n14.loc[mask_update, 'LIBREGION_REF']
    
    print("Codes et Libellés régions mis à jour selon le standard 2024.")

    # 6. Nettoyage des colonnes temporaires
    df_Q23_2013_2024_glob_n14.drop(columns=['REGION_REF', 'LIBREGION_REF'], inplace=True)

    # 7. Sauvegarde du fichier N14
    path_n14 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n14.csv")
    df_Q23_2013_2024_glob_n14.to_csv(path_n14, index=False, sep=';', encoding='latin-1')
    
    print(f"--> Fichier n14 (Régions standardisées) sauvegardé ici : {path_n14}")
    
    # Aperçu de contrôle
    print(df_Q23_2013_2024_glob_n14[['DEPARTEMENT', 'REGION', 'LIBREGION']].head())

else:
    print("ERREUR : Impossible de créer n14 (Fichier source 2024 ou n13 manquant).")


# ==============================================================================
# PARTIE 25 : CLASSIFICATIONS (TYPE DE STATUT ET TYPE DE DÉPARTEMENT) - CREATION DF N15
# ==============================================================================
print("\n--- PARTIE 25 : ENRICHISSEMENT DES CLASSIFICATIONS (STATUT & GEO) ---")

if 'df_Q23_2013_2024_glob_n14' in locals():
    
    # 1. Création de n15 (Copie de n14)
    df_Q23_2013_2024_glob_n15 = df_Q23_2013_2024_glob_n14.copy()
    
    # --------------------------------------------------------------------------
    # SOUS-ETAPE 25-1 : DÉTERMINATION DU TYPE DE STATUT
    # --------------------------------------------------------------------------
    print(">> Sous-étape 1 : Classification du Type de Statut (Public/Privé)...")

    # Conversion sécurisée en numérique
    s_statut = pd.to_numeric(df_Q23_2013_2024_glob_n15['STATUTJURIDIQUE'], errors='coerce')
    
    def get_type_statut(val):
        if pd.isna(val): return "??"
        if val <= 30: return "Public"
        elif 31 <= val <= 66: return "Privé"
        elif val == 89: return "Privé"
        elif 70 <= val <= 88: return "Privé à but lucratif"
        elif 90 <= val <= 95: return "Privé à but lucratif"
        else: return "??"

    df_Q23_2013_2024_glob_n15['TYPESTATUT'] = s_statut.apply(get_type_statut)

    # --------------------------------------------------------------------------
    # SOUS-ETAPE 25-2 : DÉTERMINATION DU TYPE DE DÉPARTEMENT
    # --------------------------------------------------------------------------
    print(">> Sous-étape 2 : Classification Géographique (Type de Département)...")

    def get_type_departement(val):
        # Conversion en chaine et nettoyage (majscule + strip)
        dep = str(val).strip().upper()
        
        # Logique stricte demandée
        if dep == "75":
            return "PARIS"
        elif dep in ["92", "93", "94"]:
            return "PETITE COURONNE"
        elif dep in ["77", "78", "91", "95"]:
            return "GRANDE COURONNE"
        elif dep in ["9A", "9B", "9C", "9D", "9E", "9F"]:
            return "OUTRE MER"
        else:
            return "METROPOLE, HORS IDF"

    df_Q23_2013_2024_glob_n15['TYPE_DEPARTEMENT'] = df_Q23_2013_2024_glob_n15['DEPARTEMENT'].apply(get_type_departement)

    # --------------------------------------------------------------------------
    # RÉORGANISATION FINALE DES COLONNES
    # --------------------------------------------------------------------------
    print(">> Réorganisation des colonnes...")
    
    cols = list(df_Q23_2013_2024_glob_n15.columns)
    
    # Suppression préventive des nouvelles colonnes de la liste si elles existent déjà (pour replacement)
    for c in ['TYPESTATUT', 'TYPE_DEPARTEMENT']:
        if c in cols: cols.remove(c)
    
    # 1. Placement de TYPESTATUT après LIBSTATUTJURIDIQUE
    if 'LIBSTATUTJURIDIQUE' in cols:
        idx_statut = cols.index('LIBSTATUTJURIDIQUE')
        cols.insert(idx_statut + 1, 'TYPESTATUT')
    else:
        cols.append('TYPESTATUT')

    # 2. Placement de TYPE_DEPARTEMENT entre LIBDEPARTEMENT et REGION
    # On cherche LIBDEPARTEMENT, sinon on met à la fin
    try:
        idx_dep = cols.index('LIBDEPARTEMENT')
        # Insertion juste après LIBDEPARTEMENT
        cols.insert(idx_dep + 1, 'TYPE_DEPARTEMENT')
    except ValueError:
        cols.append('TYPE_DEPARTEMENT')

    # Application de l'ordre
    df_Q23_2013_2024_glob_n15 = df_Q23_2013_2024_glob_n15[cols]
    
    # Filet de sécurité anti-doublons de colonnes
    df_Q23_2013_2024_glob_n15 = df_Q23_2013_2024_glob_n15.loc[:, ~df_Q23_2013_2024_glob_n15.columns.duplicated()]

    # --------------------------------------------------------------------------
    # SAUVEGARDE
    # --------------------------------------------------------------------------
    path_n15 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n15.csv")
    df_Q23_2013_2024_glob_n15.to_csv(path_n15, index=False, sep=';', encoding='latin-1')
    
    print(f"--> Fichier n15 (Avec Classifications Statut & Géo) sauvegardé ici : {path_n15}")
    
    # Affichage de contrôle
    print("\n--- APERÇU N15 ---")
    print("Répartition Type Statut :")
    print(df_Q23_2013_2024_glob_n15['TYPESTATUT'].value_counts())
    print("\nRépartition Type Département :")
    print(df_Q23_2013_2024_glob_n15['TYPE_DEPARTEMENT'].value_counts())
    
    # Vérification visuelle du positionnement
    cols_verif = ['LIBDEPARTEMENT', 'TYPE_DEPARTEMENT', 'REGION', 'LIBSTATUTJURIDIQUE', 'TYPESTATUT']
    # Filtre sur les colonnes existantes pour éviter erreur d'affichage
    cols_verif_ok = [c for c in cols_verif if c in df_Q23_2013_2024_glob_n15.columns]
    print("\nExemple de lignes (Colonnes ciblées) :")
    print(df_Q23_2013_2024_glob_n15[cols_verif_ok].head())

else:
    print("ERREUR : Impossible de créer n15, n14 manquant.")


# ==============================================================================
# PARTIE 26 : CALCUL DES INDICATEURS RH - CREATION DF N16 (FINAL)
# ==============================================================================
print("\n--- PARTIE 26 : CALCUL DES INDICATEURS RH ---")

if 'df_Q23_2013_2024_glob_n15' in locals():
    
    # 1. Création du dataframe n16 (Copie de n15)
    df_Q23_2013_2024_glob_n16 = df_Q23_2013_2024_glob_n15.copy()
    
    # Préparation des séries numériques temporaires (les NaNs sont traités comme 0 pour le calcul)
    tmp_etpcdd = pd.to_numeric(df_Q23_2013_2024_glob_n16['ETPCDD'], errors='coerce').fillna(0)
    tmp_etppnm = pd.to_numeric(df_Q23_2013_2024_glob_n16['ETPPNM'], errors='coerce').fillna(0)
    tmp_efftit = pd.to_numeric(df_Q23_2013_2024_glob_n16['EFFTIT'], errors='coerce').fillna(0)
    tmp_effpnm = pd.to_numeric(df_Q23_2013_2024_glob_n16['EFFPNM'], errors='coerce').fillna(0)

    # --- SOUS-PARTIE 1 : PART_NON_PERMANENTS ---
    print("Calcul de 'PART_NON_PERMANENTS'...")
    df_Q23_2013_2024_glob_n16['PART_NON_PERMANENTS'] = (tmp_etpcdd * 100) / tmp_etppnm
    
    # Nettoyage
    df_Q23_2013_2024_glob_n16['PART_NON_PERMANENTS'] = (
        df_Q23_2013_2024_glob_n16['PART_NON_PERMANENTS']
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
        .round(5)
    )

    # --- SOUS-PARTIE 2 : PART_DES_FONCTIONNAIRES ---
    print("Calcul de 'PART_DES_FONCTIONNAIRES'...")
    df_Q23_2013_2024_glob_n16['PART_DES_FONCTIONNAIRES'] = (tmp_efftit * 100) / tmp_effpnm

    # Nettoyage
    df_Q23_2013_2024_glob_n16['PART_DES_FONCTIONNAIRES'] = (
        df_Q23_2013_2024_glob_n16['PART_DES_FONCTIONNAIRES']
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
        .round(5)
    )

    # --- SOUS-PARTIE 3 : QUOTITE_TEMPS_TRAVAIL_EFFECTIF ---
    print("Calcul de 'QUOTITE_TEMPS_TRAVAIL_EFFECTIF'...")
    df_Q23_2013_2024_glob_n16['QUOTITE_TEMPS_TRAVAIL_EFFECTIF'] = (tmp_etppnm * 100) / tmp_effpnm

    # Nettoyage
    df_Q23_2013_2024_glob_n16['QUOTITE_TEMPS_TRAVAIL_EFFECTIF'] = (
        df_Q23_2013_2024_glob_n16['QUOTITE_TEMPS_TRAVAIL_EFFECTIF']
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
        .round(5)
    )

    # 4. Sauvegarde du fichier FINAL (n16)
    path_n16 = os.path.join(path, "Q23_2013_2024_GLOBALISE_n16_FINAL.csv")
    df_Q23_2013_2024_glob_n16.to_csv(path_n16, index=False, sep=';', encoding='latin-1')

    print(f"--> Fichier n16 (FINAL avec Indicateurs RH) sauvegardé ici : {path_n16}")
    
    # 5. Affichage de contrôle
    cols_verif = [
        'ETPCDD', 'ETPPNM', 'PART_NON_PERMANENTS',
        'EFFTIT', 'EFFPNM', 'PART_DES_FONCTIONNAIRES',
        'QUOTITE_TEMPS_TRAVAIL_EFFECTIF'
    ]
    print("\n--- APERÇU FINAL N16 ---")
    print(df_Q23_2013_2024_glob_n16[cols_verif].head())

else:
    print("ERREUR : Impossible de créer n16, le dataframe n15 n'est pas en mémoire.")


# ==============================================================================
# ETAPE FINALE : NETTOYAGE CIBLÉ (LISTE NOMINATIVE CORRIGÉE)
# ==============================================================================
print("\n--- ETAPE FINALE : SUPPRESSION NOMINATIVE DES FICHIERS ---")

# Liste exhaustive des fichiers intermédiaires créés par le code précédent.
# (Sont EXCLUS et donc CONSERVÉS : "n16_FINAL", "ETALAB_CONSOLIDE" et "Q23_2013_2024_GLOBALISE")

fichiers_a_supprimer = [
    "Q23_2013_a_2019.csv",
    "Q23_2020_a_2024.csv",  
    "Q23_2013_2024_GLOBALISE_n1.csv",
    "ANALYSE_DOUBLONS.csv",
    "Q23_2013_2024_GLOBALISE_n2.csv",
    "Q23_2013_2024_GLOBALISE_n3.csv",
    "Q23_2013_2024_GLOBALISE_n4.csv",
    "Q23_2013_2024_GLOBALISE_n5.csv",
    "Q23_2013_2024_GLOBALISE_n6.csv",
    "Q23_2013_2024_GLOBALISE_n7.csv",
    "Q23_2013_2024_GLOBALISE_n8.csv",
    "Q23_2013_2024_GLOBALISE_n9.csv",
    "Nomenclature_PNM_brute.csv",
    "Nomenclature_PNM.csv",
    "Q23_2013_2024_GLOBALISE_n10_AVEC_LIBELLES.csv",
    "Q23_2013_2024_GLOBALISE_n11.csv",
    "Q23_2013_2024_GLOBALISE_n12.csv",
    "Q23_2013_2024_GLOBALISE_n13_ETALAB.csv",
    "Q23_2013_2024_GLOBALISE_n14.csv",
    "Q23_2013_2024_GLOBALISE_n15.csv"
]

compteur_suppressions = 0

for nom_fichier in fichiers_a_supprimer:
    chemin_complet = os.path.join(path, nom_fichier)
    
    # On vérifie si le fichier existe avant de tenter de le supprimer
    if os.path.exists(chemin_complet):
        try:
            os.remove(chemin_complet)
            print(f"[X] Supprimé : {nom_fichier}")
            compteur_suppressions += 1
        except Exception as e:
            print(f"[!] Erreur suppression {nom_fichier} : {e}")
    else:
        # Le fichier n'existe pas (déjà supprimé ou pas créé), on passe
        pass

print(f"\n--- TERMINE ---")
print(f"Total fichiers intermédiaires supprimés : {compteur_suppressions}")
print("Fichiers conservés :")
print("1. Q23_2013_2024_GLOBALISE_n16_FINAL.csv")
print("2. Referentiel_ETALAB_CONSOLIDE_2012_2024.csv")
print("3. Q23_2013_2024_GLOBALISE.csv")