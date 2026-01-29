import re
import os
import numpy as np
from PIL import Image  # Nécessaire pour charger l'image du masque
from unidecode import unidecode
from nltk.stem import SnowballStemmer
from sklearn.feature_extraction.text import CountVectorizer
from collections import defaultdict
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# ==============================================================================
# 1. CONFIGURATION & DONNÉES (CHEMINS DYNAMIQUES)
# ==============================================================================

# Récupération du dossier où se trouve ce script (DATA_MINING_V14.py)
script_dir = os.path.dirname(os.path.abspath(__file__))

# Cible le dossier "ARTICLE" situé dans ce même répertoire
data_dir = os.path.join(script_dir, "ARTICLE")
nom_fichier_source = "SANTE_PLAN_URGENCE.txt"

# Construction du chemin complet
input_path = os.path.join(data_dir, nom_fichier_source)

# Définition des sorties (dans le même dossier que l'entrée)
output_path = input_path.replace(".txt", "_CLEAN.txt")
image_path = input_path.replace(".txt", "_WORDCLOUD_FRANCE.png")

# Chemin vers l'image masque (Doit être dans le dossier ARTICLE)
mask_path = os.path.join(data_dir, "france.png")

print(f"--- INITIALISATION V14 ---")
print(f"Répertoire du script : {script_dir}")
print(f"Dossier de données cible : {data_dir}")
print(f"Fichier entrée : {input_path}")

if not os.path.exists(data_dir):
    print(f"⚠️ ATTENTION : Le dossier '{data_dir}' est introuvable !")
elif not os.path.exists(input_path):
    print(f"⚠️ ATTENTION : Le fichier '{nom_fichier_source}' est introuvable dans '{data_dir}' !")
else:
    print(f"✅ Dossier et fichier source trouvés.")


# --- STOPWORDS ---
stopWords_raw = [
    'a', 'au', 'aux', 'avec', 'ce', 'ces', 'dans', 'de', 'des', 'du', 'elle', 'en', 'et', 'eux', 'il', 
    'je', 'la', 'le', 'les', 'leur', 'lui', 'ma', 'mais', 'me', 'meme', 'mes', 'moi', 'mon', 'ne', 'nos', 
    'notre', 'nous', 'on', 'ou', 'par', 'pas', 'pour', 'qu', 'que', 'qui', 'sa', 'se', 'ses', 'son', 
    'sur', 'ta', 'te', 'tes', 'toi', 'ton', 'tu', 'un', 'une', 'vos', 'votre', 'vous', 'c', 'd', 'j', 
    'l', 'm', 'n', 's', 't', 'y', 'qu', 'est', 'sont', 'ete', 'etre', 'avoir', 'faire', 'plus', 'moins',

    'annee', 'annees', 'etre', 'avoir', 'faut', 'doit', 'peuvent', 'tout', 'tous', 'toute', 'toutes', 
    'tres', 'bien', 'comme', 'aussi', 'cela', 'ca', 'ni', 'car', 'donc', 'or', 'depuis', 'entre', 
    'apres', 'avant', 'dès', 'lors', 'si', 'sinon', 'selon', 'sous', 'vers', 'sans', 'pendant',
    'source', 'euro', 'euros', 'million', 'millions', 'milliard', 'milliards', 'cent', 'mille', 
    'deux', 'trois', 'quatre', 'cinq', 'pdf', 'publie', 'mis', 'jour', 'consultez', 'cet', 'cette', 'ces',
    'face', 'janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 
    'novembre', 'décembre', 'Florence Morel', 'France Télévisions', 'ELLEN LOZON', 'FRANCEINFO', 'franceinfo',

    'afin', 'ah', 'ai', 'aie', 'ailleurs', 'ainsi', 'ait', 'allaient', 'allo', 'allons', 'allô', 'alors',
    'as', 'assez', 'aucun', 'aucune', 'aujourd', "aujourd'hui", 'aupres', 'auquel', 'aura', 'auraient',
    'aurait', 'auront', 'autre', 'autrefois', 'autrement', 'autres', 'autrui', 'auxquelles', 'auxquels',
    'avaient', 'avais', 'avait', 'avons', 'ayant', 'bah', 'bas', 'basee', 'bat', 'beau', 'beaucoup', 
    'boum', 'bravo', 'brrr', 'ceci', 'celle', 'celle-ci', 'celle-là', 'celles', 'celles-ci', 'celles-là',
    'celui', 'celui-ci', 'celui-là', 'cependant', 'certain', 'certaine', 'certaines', 'certains', 'certes',
    'chacun', 'chacune', 'chaque', 'cher', 'chers', 'chez', 'chiche', 'chut', 'chère', 'chères', 'ci', 
    'cinquantaine', 'cinquante', 'cinquantième', 'cinquième', 'clac', 'clic', 'combien', 'comment', 
    'concernant', 'contre', 'dedans', 'deja', 'delà', 'desormais', 'desquelles', 'desquels', 'dessous', 
    'dessus', 'deuxième', 'deuxièmement', 'devant', 'devers', 'devra', 'dire', 'directement', 'dit', 
    'dite', 'dits', 'dix', 'dix-huit', 'dix-neuf', 'dix-sept', 'dixième', 'doivent', 'dont', 'douze', 
    'douzième', 'duquel', 'durant', 'désormais', 'effet', 'egalement', 'eh', 'elle-même', 'elles', 
    'elles-mêmes', 'encore', 'enfin', 'envers', 'environ', 'es', 'etaient', 'etais', 'etait', 'etant', 
    'etc', 'eu', 'euh', 'eux-mêmes', 'excepté', 'extenso', 'fais', 'faisaient', 'faisant', 'fait', 
    'façon', 'feront', 'fi', 'font', 'ha', 'hein', 'hem', 'hep', 'hi', 'ho', 'holà', 'hop', 'hormis', 
    'hors', 'hou', 'houp', 'hue', 'hui', 'huit', 'huitième', 'hum', 'hé', 'hélas', 'i', 'ils', 'jusqu', 
    'jusque', 'juste', 'laquelle', 'lequel', 'lesquelles', 'lesquels', 'leurs', 'lorsque', 'lui-meme', 
    'lui-même', 'là', 'lès', 'maint', 'maintenant', 'malgre', 'malgré', 'memes', 'merci', 'mien', 'mienne', 
    'miennes', 'miens', 'moi-meme', 'moi-même', 'moindres', 'moyennant', 'même', 'mêmes', 'na', 'neanmoins', 
    'neuf', 'neuvième', 'nombreuses', 'nombreux', 'non', 'notamment', 'nous-mêmes', 'néanmoins', 'nôtre', 
    'nôtres', 'o', 'oh', 'ohé', 'ollé', 'olé', 'ont', 'onze', 'onzième', 'ore', 'ouf', 'ouias', 'outre', 
    'où', 'p', 'parce', 'parfois', 'parmi', 'particulièrement', 'personne', 'peu', 'peut', 'peux', 
    'plusieurs', 'plutôt', 'possible', 'possibles', 'pourquoi', 'pourrais', 'pourrait', 'pouvait', 
    'precisement', 'premièrement', 'pres', 'près', 'puis', 'puisque', 'q', 'quand', 'quant', 'quant-à-soi', 
    'quarante', 'quatorze', 'quatre-vingt', 'quatrième', 'quatrièmement', 'quel', 'quelconque', 'quelle', 
    'quelles', "quelqu'un", 'quelque', 'quelques', 'quels', 'quiconque', 'quinze', 'quoi', 'quoique', 'r', 
    'rarement', 'relativement', 'rien', 'sait', 'sauf', 'seize', 'semblaient', 'semble', 'semblent', 
    'sent', 'sept', 'septième', 'sera', 'seraient', 'serait', 'seront', 'seul', 'seule', 'seulement', 'sien', 
    'sienne', 'siennes', 'siens', 'six', 'sixième', 'soi', 'soi-même', 'soit', 'soixante', 'souvent', 
    'specifique', 'specifiques', 'strictement', 'suis', 'suit', 'suivant', 'surtout', 'tant', 'tel', 'telle', 
    'tellement', 'telles', 'tels', 'tenant', 'tien', 'tienne', 'tiennes', 'tiens', 'toi-même', 'toujours', 
    'toutefois', 'treize', 'trente', 'troisième', 'troisièmement', 'trop', 'très', 'u', 'unes', 'uns', 'v', 
    'va', 'vais', 'vas', 'via', 'vingt', 'vivat', 'vive', 'vives', 'vlan', 'voici', 'voilà', 'vont', 
    'vous-mêmes', 'vu', 'vé', 'vôtre', 'vôtres', 'w', 'x', 'z', 'à', 'â', 'ça', 'ès', 'étaient', 
    'étais', 'était', 'étant', 'été', 'être', 'ô'    
]
stopWords = [unidecode(sw) for sw in stopWords_raw]
stemmer = SnowballStemmer('french')

# --- 2. FONCTION DE NETTOYAGE ---
def nettoyer_ligne(ligne):
    ligne = str(ligne).lower()
    ligne = unidecode(ligne)
    # Protection des années
    ligne = re.sub(r'\b(19|20)\d{2}\b', 'annee', ligne)
    ligne = re.sub(r"[^a-z]+", ' ', ligne)
    mots = [stemmer.stem(m) for m in ligne.split() if m not in stopWords]
    return " ".join(mots)

# --- 3. EXÉCUTION DU TRAITEMENT ---
if os.path.exists(input_path):
    try:
        print(f"--- ETAPE 1 : Nettoyage de {input_path} ---")
        with open(input_path, 'r', encoding='utf-8') as f_in:
            lignes_brutes = f_in.readlines()
        
        corpus = [nettoyer_ligne(l) for l in lignes_brutes if l.strip()]
        
        # Sauvegarde corpus clean
        # Le mode 'w' (write) écrase automatiquement le fichier s'il existe déjà
        with open(output_path, 'w', encoding='utf-8') as f_out:
            f_out.write('\n'.join(corpus))
        print(f"✅ Fichier CLEAN généré (écrasement si existant) : {output_path}")

        print("\n--- ETAPE 2 : Analyse Hybride (Mots simples + Expressions) ---")

        # A. VECTORISEUR 1 : Mots uniques (Unigrammes)
        print("Analyse des mots simples (min_df=3)...")
        cv_uni = CountVectorizer(ngram_range=(1, 1), min_df=3)
        X_uni = cv_uni.fit_transform(corpus)
        
        # Extraction fréquences Unigrammes
        mots_uni = cv_uni.get_feature_names_out()
        counts_uni = np.asarray(X_uni.sum(axis=0)).flatten()
        freq_uni = dict(zip(mots_uni, counts_uni))
        print(f" -> {len(freq_uni)} mots uniques initiaux.")

        # B. VECTORISEUR 2 : Séquences (N-grammes 2 à 4 mots)
        print("Analyse des expressions de 2 à 4 mots (min_df=2)...")
        try:
            cv_multi = CountVectorizer(ngram_range=(2, 4), min_df=2)
            X_multi = cv_multi.fit_transform(corpus)
            
            # Extraction fréquences N-grammes
            mots_multi = cv_multi.get_feature_names_out()
            counts_multi = np.asarray(X_multi.sum(axis=0)).flatten()
            freq_multi = dict(zip(mots_multi, counts_multi))
            print(f" -> {len(freq_multi)} expressions retenues.")
            
        except ValueError:
            print(" -> Aucune expression répétée trouvée.")
            freq_multi = {}

        # C. FUSION INTELLIGENTE ET DEDUPLICATION
        # Objectif : Si "plan urgence" est retenu (fréquence 10), on retire 10 aux mots "plan" et "urgence"
        # pour ne pas compter l'information en double.
        print("\n--- ETAPE 2 bis : Déduplication (Mots vs Expressions) ---")
        
        freq_totale = freq_uni.copy()
        
        # On ajoute les n-grammes
        freq_totale.update(freq_multi)
        
        # On parcourt les n-grammes pour ajuster le poids des mots simples qui les composent
        for ngram, count in freq_multi.items():
            words_in_ngram = ngram.split() # Sépare "plan urgence" en ["plan", "urgence"]
            
            for word in words_in_ngram:
                if word in freq_totale:
                    # On soustrait le compte de l'expression au compte du mot seul
                    freq_totale[word] -= count
                    
                    # Sécurité : le compte ne peut pas être négatif
                    if freq_totale[word] < 0:
                        freq_totale[word] = 0

        # Nettoyage final : On retire les mots dont le compte est tombé à 0
        freq_totale = {k: v for k, v in freq_totale.items() if v > 0}
        
        print(f"Total éléments finaux pour le nuage : {len(freq_totale)}")

        # --- 4. VISUALISATION ---
        print("\n--- ETAPE 3 : Visualisation ---")
        
        # Chargement du masque (Carte de France)
        mask = None
        if os.path.exists(mask_path):
            print(f"Masque trouvé : {mask_path}")
            try:
                mask = np.array(Image.open(mask_path))
                # Conversion si nécessaire (WordCloud préfère le blanc pur 255 pour le fond)
                mask[mask == 0] = 255 # Optionnel selon format image
            except Exception as e:
                print(f"Erreur chargement masque : {e}")
                mask = None
        else:
            print(f"INFO : Fichier 'france.png' introuvable dans {data_dir}. Génération en forme rectangulaire par défaut.")

        if len(freq_totale) > 0:
            print("Génération du nuage de mots...")
            
            wc = WordCloud(
                width=1000, 
                height=1000,  # Carré souvent mieux pour une carte
                background_color='white', 
                colormap='viridis',
                max_words=150,
                mask=mask,               # Application du masque
                contour_width=1,         # Ajoute un contour fin pour bien voir la forme
                contour_color='#3b0f70'  # Contour de la même couleur que le titre
            )
            
            wc.generate_from_frequencies(freq_totale)

            plt.figure(figsize=(10, 10))
            plt.imshow(wc, interpolation='bilinear')
            plt.axis('off')

            # Titre harmonisé (MODIFICATION V14 : Titre simplifié)
            plt.title(
                "\nNuage de Mots & Expressions Clés",
                fontsize=22,
                color='#3b0f70', 
                weight='bold',
                pad=20
            )
            
            plt.tight_layout(pad=3)
            
            # Sauvegarde (écrase le fichier existant par défaut)
            plt.savefig(image_path)
            print(f"✅ Graphique sauvegardé (écrasement si existant) sous : {image_path}")
            plt.show()
        else:
            print("ATTENTION : Les filtres sont trop stricts, aucun mot retenu.")

    except Exception as e:
        print(f"ERREUR : {e}")
else:
    print(f"ABANDON : Le fichier d'entrée '{input_path}' n'existe pas.")