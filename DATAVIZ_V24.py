import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import unicodedata

# ==============================================================================
# 0. CONSTANTES GRAPHIQUES (CHARTE) & DICTIONNAIRE DE LABELS
# ==============================================================================
COLOR_BLUE = "#0072B5"  

# Palette pour les graphiques à 3 couleurs (CDI/CDD/TIT)
COLOR_MAP_CONTRATS = {
    'ETPCDI': '#2ca02c',   # Vert
    'ETPCDD': '#d62728',   # Rouge
    'ETPTIT': COLOR_BLUE   # Bleu Maitre
}

# Échelles de couleurs personnalisées
SCALE_BLUE_VISIBLE = [(0, "#8cbbe3"), (1, COLOR_BLUE)]
SCALE_RED_VISIBLE  = [(0, "#ffb3b3"), (1, "#d62728")]
SCALE_VIRIDIS_VIS  = "Viridis" 

# Dictionnaire de renommage des axes
LABELS_DICT = {
    "TYPE_DEPARTEMENT": "Département",
    "LIBREGION": "Région",
    "FI_EJ": "Entité juridique",
    "AN": "Année",
    "PART_NON_PERMANENTS": "Part des non permanents",
    "Taux_Tit": "Taux des fonctionnaires",
    "Taux_CDD": "Taux CDD",
    "PART_DES_FONCTIONNAIRES": "Part des fonctionnaires",
    "QUOTITE_TEMPS_TRAVAIL_EFFECTIF": "Quotité temps de travail effectif",
    "TYPESTATUT": "Type de statut",
    "REGROUPEMENT": "Type de personnels",
    "ETPPNM": "Volume ETP",
    "EFFPNM": "Effectifs Phy.",
    "COMMUNE": "Commune"
}

# ==============================================================================
# 1. CONFIGURATION DE LA PAGE & STYLE CSS
# ==============================================================================
st.set_page_config(
    page_title="S.A.E. - Exploration & Analyse",
    page_icon="🏥",
    layout="wide"
)

st.markdown(f"""
<style>
    /* Force la couleur bleue pour les tags (Multiselect) */
    span[data-baseweb="tag"] {{
        background-color: {COLOR_BLUE} !important; 
    }}
    /* Force la couleur bleue pour les checkboxes sélectionnées */
    div[role="checkbox"][aria-checked="true"] {{
        background-color: {COLOR_BLUE} !important;
        border-color: {COLOR_BLUE} !important;
    }}
    /* Couleur du slider */
    div[data-baseweb="slider"] div[role="slider"] {{
        background-color: {COLOR_BLUE} !important;
    }}
    div[data-baseweb="slider"] div[data-testid="stTickBar"] {{
        background-color: {COLOR_BLUE} !important;
    }}
    /* Style bouton Tout Sélectionner */
    div.stButton > button {{
        width: 100%;
        border: 1px solid {COLOR_BLUE};
        color: {COLOR_BLUE};
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# CONFIGURATION DES CHEMINS (MODIFICATION V22 : DYNAMIQUE & COHERENCE)
# ==============================================================================
# Récupération du dossier où se trouve ce script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Dossiers cibles (Relatifs au script)
PATH_CSV_DIR = os.path.join(SCRIPT_DIR, "CSV")
PATH_ARTICLE_DIR = os.path.join(SCRIPT_DIR, "ARTICLE") 
PATH_COMMENTS_DIR = os.path.join(SCRIPT_DIR, "COMMENTAIRES")

# Fichier CSV source
FILE_NAME = "Q23_2013_2024_GLOBALISE_n16_FINAL.csv"
FULL_PATH = os.path.join(PATH_CSV_DIR, FILE_NAME)

# ==============================================================================
# 2. FONCTIONS UTILITAIRES & CHARGEMENT
# ==============================================================================
@st.cache_data
def load_data():
    if not os.path.exists(FULL_PATH):
        return None
    df = pd.read_csv(FULL_PATH, sep=';', encoding='latin-1', low_memory=False)
    
    # NETTOYAGE DES LIBELLÉS METIERS
    if 'REGROUPEMENT' in df.columns:
        df['REGROUPEMENT'] = df['REGROUPEMENT'].astype(str).str.strip()
        df['REGROUPEMENT'] = df['REGROUPEMENT'].str.replace(
            r"(?i)^personnels? de direction et personnels? administratifs?$", 
            "Administratif (dont Direction)", 
            regex=True
        )
        prefixes = [
            "Personnels des ", "Personnels de ", "Personnels ",
            "Personnel des ", "Personnel de ", "Personnel "
        ]
        for p in prefixes:
            df['REGROUPEMENT'] = df['REGROUPEMENT'].str.replace(f"^{p}", "", regex=True, case=False)

        df['REGROUPEMENT'] = df['REGROUPEMENT'].str.strip().apply(
            lambda x: x[0].upper() + x[1:] if len(x) > 0 else x
        )
            
    return df

def creer_filtre_dynamique(label, options, key_id):
    if key_id not in st.session_state:
        st.session_state[key_id] = options

    if st.sidebar.button(f"Tout sélectionner ({label})", key=f"btn_{key_id}"):
        st.session_state[key_id] = options
        st.rerun()

    selection = st.sidebar.multiselect(
        label,
        options,
        key=key_id
    )
    
    if not selection:
        st.warning(f"⚠️ Aucune donnée sélectionnée pour '{label}'.")

    return selection

def lire_fichier_markdown(chemin_relatif):
    """Lit un fichier markdown (chemin relatif au script) et retourne son contenu."""
    chemin_absolu = os.path.join(SCRIPT_DIR, chemin_relatif)
    if os.path.exists(chemin_absolu):
        with open(chemin_absolu, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return f"⚠️ Le fichier source `{chemin_relatif}` est introuvable (Chemin cherché : {chemin_absolu})."

df = load_data()

# ==============================================================================
# 3. EN-TÊTE ET DOCUMENTATION (SECTION DYNAMIQUE)
# ==============================================================================
st.title("Santé : éléments sur les établissements et les Personnels non médicaux (source : S.A.E.)")
st.markdown("---")

# ----------------------------------------------------------------------
# BLOCS DE CONTENU (EXPANDERS)
# ----------------------------------------------------------------------
with st.expander("📄 Contenu du README", expanded=False):
    st.markdown(lire_fichier_markdown("README.md"))

with st.expander("📚 Principales définitions / notions", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "DEFINITIONS.md")))

with st.expander("🔗 Liens / Url", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "LIENS.md")))

with st.expander('📋 Principaux champs du Bordereau "Q23" (Personnels non médicaux des établissements sanitaires : effectifs et ETP rémunérés)', expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "BORDEREAU_Q23.md")))

with st.expander("🔄 Principaux traitements effectués sur les données entrantes", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "ETL_TRAITEMENT.md")))

with st.expander("💡 Quelques enseignements", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "ENSEIGNEMENTS.md")))

with st.expander("📜 Texte retenu pour le nuage de mots", expanded=False):
    text_path = os.path.join(PATH_ARTICLE_DIR, "SANTE_PLAN_URGENCE.txt")
    if os.path.exists(text_path):
        with open(text_path, "r", encoding="utf-8") as f:
            st.text(f.read())
    else:
        st.info(f"Fichier texte '{text_path}' introuvable.")

with st.expander("⛏️ Principaux traitements effectués sur le texte", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "NLP_METHODOLOGIE.md")))

with st.expander("☁️ Nuage de mot final", expanded=False):
    img_path = os.path.join(PATH_ARTICLE_DIR, "SANTE_PLAN_URGENCE_WORDCLOUD_FRANCE.png")
    if os.path.exists(img_path):
        # CORRECTION : Remplacement use_container_width -> width="stretch" pour éliminer le dernier warning
        st.image(img_path, caption="Nuage de mots généré à partir de l'article sur le Plan Urgence", width="stretch")
    else:
        st.info(f"Image '{img_path}' introuvable.")

with st.expander("🚀 Pour aller plus loin", expanded=False):
    st.markdown(lire_fichier_markdown(os.path.join("COMMENTAIRES", "PERSPECTIVES.md")))


if df is None:
    st.error(f"❌ Fichier de données introuvable : {FULL_PATH}")
    st.stop()

# ==============================================================================
# 4. BARRE LATÉRALE (FILTRES DYNAMIQUES)
# ==============================================================================
st.sidebar.header("🔍 Filtres d'Analyse")

# Filtre Période
annees_dispo = sorted(df['AN'].unique())
annee_select = st.sidebar.select_slider("📅 Période", options=annees_dispo, value=(min(annees_dispo), max(annees_dispo)))
st.sidebar.markdown("---")

# Filtres Catégoriels
geo_opts = sorted([str(x) for x in df['TYPE_DEPARTEMENT'].dropna().unique()])
geo_select = creer_filtre_dynamique("Zones Géographiques", geo_opts, "key_geo")
st.sidebar.markdown("---")

reg_opts = sorted([str(x) for x in df['LIBREGION'].dropna().unique()])
regions_select = creer_filtre_dynamique("Régions", reg_opts, "key_reg")
st.sidebar.markdown("---")

commune_opts = sorted([str(x) for x in df['COMMUNE'].dropna().unique()])
commune_select = creer_filtre_dynamique("Communes (Recherche)", commune_opts, "key_commune")
st.sidebar.markdown("---")

stat_opts = sorted([str(x) for x in df['TYPESTATUT'].dropna().unique()])
statuts_select = creer_filtre_dynamique("Types de Statut", stat_opts, "key_stat")
st.sidebar.markdown("---")

met_opts = sorted([str(x) for x in df['REGROUPEMENT'].dropna().unique()])
metier_select = creer_filtre_dynamique("Familles de Métiers", met_opts, "key_met")

# Application des filtres
mask = (
    (df['AN'] >= annee_select[0]) & (df['AN'] <= annee_select[1]) &
    (df['TYPE_DEPARTEMENT'].astype(str).isin(geo_select)) &
    (df['LIBREGION'].astype(str).isin(regions_select)) &
    (df['COMMUNE'].astype(str).isin(commune_select)) &
    (df['TYPESTATUT'].astype(str).isin(statuts_select)) &
    (df['REGROUPEMENT'].astype(str).isin(metier_select))
)
df_filtered = df[mask]

# ==============================================================================
# 5. KPI GLOBAUX
# ==============================================================================
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

tot_eff = df_filtered['EFFPNM'].sum()
tot_etp = df_filtered['ETPPNM'].sum()
nb_etab = df_filtered['FI_EJ'].nunique()
ratio_prec = (df_filtered['ETPCDD'].sum() / tot_etp * 100) if tot_etp > 0 else 0
ratio_tit  = (df_filtered['EFFTIT'].sum() / tot_eff * 100) if tot_eff > 0 else 0

kpi1.metric("🏥 Établissements", f"{nb_etab}")
kpi2.metric("👥 Effectifs Physiques", f"{tot_eff:,.0f}".replace(",", " "))
kpi3.metric("⏱️ Volume ETP", f"{tot_etp:,.0f}".replace(",", " "))
kpi4.metric("📉 Taux Précarité (CDD)", f"{ratio_prec:.1f} %")
kpi5.metric("🛡️ Taux Titulaires", f"{ratio_tit:.1f} %")

st.markdown("---")

# ==============================================================================
# 6. VISUALISATIONS
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 1. Vue Globale & Temporelle", 
    "🗺️ 2. Analyse Territoriale", 
    "📜 3. Contrats & Précarité", 
    "🏗️ 4. Métiers & Structures"
])

# ------------------------------------------------------------------------------
# ONGLET 1 : VUE GLOBALE & TEMPORELLE
# ------------------------------------------------------------------------------
with tab1:
    st.subheader("Tendances Générales")
    
    # Ligne 1
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**1.01 Évolution Comparée : Effectifs vs ETP**")
        df_ev = df_filtered.groupby('AN')[['EFFPNM', 'ETPPNM']].sum().reset_index()
        fig = px.line(df_ev, x='AN', y=['EFFPNM', 'ETPPNM'], markers=True, 
                      color_discrete_sequence=['#ff7f0e', COLOR_BLUE],
                      labels=LABELS_DICT) 
        st.plotly_chart(fig, width="stretch", key="t1_c1")
    with c2:
        st.markdown("**1.02 Quotité de Travail Moyenne (ETP/Eff)**")
        # CORRECTION PANDAS : Sélection explicite des colonnes avant apply
        df_quo = df_filtered.groupby('AN')[['ETPPNM', 'EFFPNM']].apply(lambda x: (x['ETPPNM'].sum() / x['EFFPNM'].sum()*100) if x['EFFPNM'].sum()>0 else 0).reset_index(name='Quotite')
        fig = px.bar(df_quo, x='AN', y='Quotite', color='Quotite', 
                     color_continuous_scale=SCALE_BLUE_VISIBLE,
                     labels=LABELS_DICT)
        fig.update_yaxes(range=[80, 100])
        st.plotly_chart(fig, width="stretch", key="t1_c2")

    # Ligne 2
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("**1.03 Évolution ETP par Type de Statut**")
        df_est = df_filtered.groupby(['AN', 'TYPESTATUT'])['ETPPNM'].sum().reset_index()
        fig = px.line(df_est, x='AN', y='ETPPNM', color='TYPESTATUT', labels=LABELS_DICT)
        fig.update_yaxes(rangemode="tozero") 
        st.plotly_chart(fig, width="stretch", key="t1_c3")
    with c4:
        st.markdown("**1.04 Évolution comparée des Statuts (Base 100)**")
        df_base = df_filtered.groupby(['AN', 'TYPESTATUT'])['ETPPNM'].sum().reset_index()
        fig = px.area(df_base, x='AN', y='ETPPNM', color='TYPESTATUT', groupnorm='percent', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t1_c4")

    # Ligne 3
    c5, c6 = st.columns(2)
    with c5:
        st.markdown("**1.05 Évolution du Nombre d'Entités Juridiques**")
        df_nb = df_filtered.groupby('AN')['FI_EJ'].nunique().reset_index()
        fig = px.bar(df_nb, x='AN', y='FI_EJ', color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t1_c5")
    with c6:
        st.markdown("**1.06 Taille Moyenne des Établissements (ETP)**")
        df_sz = df_filtered.groupby('AN').agg({'ETPPNM': 'sum', 'FI_EJ': 'nunique'}).reset_index()
        df_sz['Taille_Moyenne'] = df_sz['ETPPNM'] / df_sz['FI_EJ']
        fig = px.area(df_sz, x='AN', y='Taille_Moyenne', color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t1_c6")

    # Ligne 4
    c7, c8 = st.columns(2)
    with c7:
        st.markdown("**1.07 Volume Total par Catégorie**")
        df_fin = df_filtered.groupby('TYPESTATUT')['ETPPNM'].sum().reset_index()
        fig = px.funnel(df_fin, x='ETPPNM', y='TYPESTATUT', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t1_c7")
        
    with c8:
        st.markdown("**1.08 Évolution du ratio de fonctionnaires**")
        # CORRECTION PANDAS : Sélection explicite des colonnes
        df_tit = df_filtered.groupby('AN')[['EFFTIT', 'EFFPNM']].apply(lambda x: (x['EFFTIT'].sum() / x['EFFPNM'].sum()*100) if x['EFFPNM'].sum()>0 else 0).reset_index(name='Taux_Tit')
        fig = px.line(df_tit, x='AN', y='Taux_Tit', markers=True, color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig, width="stretch", key="t1_c8")


# ------------------------------------------------------------------------------
# ONGLET 2 : ANALYSE TERRITORIALE
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("Focus Géographique")

    # Ligne 1
    c_t2_1, c_t2_2 = st.columns(2)
    with c_t2_1:
        st.markdown("**2.01 Répartition Régionale**")
        df_reg = df_filtered.groupby('LIBREGION')['ETPPNM'].sum().reset_index().sort_values(by='ETPPNM')
        fig = px.bar(df_reg, x='ETPPNM', y='LIBREGION', orientation='h', 
                     color='ETPPNM', color_continuous_scale=SCALE_BLUE_VISIBLE,
                     labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c1")
        
    with c_t2_2:
        st.markdown("**2.02 Densité d'Établissements par Région**")
        df_den = df_filtered.groupby('LIBREGION')['FI_EJ'].nunique().reset_index().sort_values('FI_EJ')
        fig = px.scatter(df_den, x='FI_EJ', y='LIBREGION', size='FI_EJ', color='LIBREGION', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c2")

    # Ligne 2
    c_t2_3, c_t2_4 = st.columns(2)
    with c_t2_3:
        st.markdown("**2.03 Statut Juridique par Région**")
        df_dom = df_filtered.groupby(['LIBREGION', 'TYPESTATUT'])['ETPPNM'].sum().reset_index()
        fig = px.bar(df_dom, x='LIBREGION', y='ETPPNM', color='TYPESTATUT', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c3")

    with c_t2_4:
        st.markdown("**2.04 Treemap : Poids des Régions et Départements**")
        df_tree = df_filtered.groupby(['LIBREGION', 'LIBDEPARTEMENT'])['ETPPNM'].sum().reset_index()
        fig = px.treemap(df_tree, path=['LIBREGION', 'LIBDEPARTEMENT'], values='ETPPNM', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c4")

    # Ligne 3
    c_t2_5, c_t2_6 = st.columns(2)
    with c_t2_5:
        st.markdown("**2.05 Top 15 Départements (Volume ETP)**")
        df_top = df_filtered.groupby('LIBDEPARTEMENT')['ETPPNM'].sum().nlargest(15).reset_index()
        fig = px.bar(df_top, x='LIBDEPARTEMENT', y='ETPPNM', color='ETPPNM', 
                     color_continuous_scale=SCALE_BLUE_VISIBLE, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c5")

    with c_t2_6:
        st.markdown("**2.06 Top 15 des Communes (Volume ETP)**")
        df_top_commune = df_filtered.groupby('COMMUNE')['ETPPNM'].sum().nlargest(15).reset_index()
        fig = px.bar(df_top_commune, x='COMMUNE', y='ETPPNM', color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c6")

    # Ligne 4
    c_t2_7, c_t2_8 = st.columns(2)
    with c_t2_7:
        st.markdown("**2.07 Volume ETP par Zone Géographique**")
        df_z = df_filtered.groupby('TYPE_DEPARTEMENT')['ETPPNM'].sum().reset_index()
        fig = px.bar(df_z, y='TYPE_DEPARTEMENT', x='ETPPNM', orientation='h', 
                     color='TYPE_DEPARTEMENT', labels=LABELS_DICT)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch", key="t2_c7")

    with c_t2_8:
        st.markdown("**2.08 Taux de Contractuels : Paris vs Province**")
        df_comp = df_filtered.groupby('TYPE_DEPARTEMENT')['PART_NON_PERMANENTS'].mean().reset_index()
        fig = px.bar(df_comp, x='TYPE_DEPARTEMENT', y='PART_NON_PERMANENTS', 
                     color='PART_NON_PERMANENTS', color_continuous_scale=SCALE_RED_VISIBLE, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t2_c8")

    # Ligne 5
    c_t2_9, c_t2_10 = st.columns(2)
    with c_t2_9:
        st.markdown("**2.09 Focus Outre-Mer : Comparaison ETP**")
        df_om = df_filtered[df_filtered['TYPE_DEPARTEMENT'] == 'OUTRE MER']
        if not df_om.empty:
            df_om_g = df_om.groupby('LIBDEPARTEMENT')['ETPPNM'].sum().reset_index()
            fig = px.pie(df_om_g, values='ETPPNM', names='LIBDEPARTEMENT', hole=0.3, labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t2_c9")
        else:
            st.info("Pas de données Outre-Mer.")
    with c_t2_10:
        st.write("") 


# ------------------------------------------------------------------------------
# ONGLET 3 : CONTRATS & PRÉCARITÉ
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("Structure des Emplois")

    # Pré-calcul des données de structure
    df_ctr = df_filtered.groupby('AN')[['ETPCDI', 'ETPCDD', 'ETPTIT']].sum().reset_index()
    df_long = df_ctr.melt(id_vars='AN', var_name='Type', value_name='ETP')

    # Ligne 1
    c25, c26 = st.columns(2)
    with c25:
        st.markdown("**3.01 Structure des Contrats (Base 100)**")
        fig = px.area(df_long, x='AN', y='ETP', color='Type', groupnorm='percent', 
                      color_discrete_map=COLOR_MAP_CONTRATS, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c1")
    with c26:
        st.markdown("**3.02 Classement Régional selon le Ratio de Fonctionnaires**")
        # CORRECTION PANDAS : Sélection explicite
        df_rnk = df_filtered.groupby('LIBREGION')[['EFFTIT', 'EFFPNM']].apply(lambda x: (x['EFFTIT'].sum()/x['EFFPNM'].sum()*100)).reset_index(name='Taux_Tit')
        fig = px.bar(df_rnk.sort_values('Taux_Tit'), y='LIBREGION', x='Taux_Tit', orientation='h', 
                     color='Taux_Tit', color_continuous_scale=SCALE_BLUE_VISIBLE, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c2")

    # Ligne 2
    c27, c28 = st.columns(2)
    with c27:
        st.markdown("**3.03 Départements les plus 'Fonctionnarisés'**")
        df_tit_dep = df_filtered.groupby('LIBDEPARTEMENT')['PART_DES_FONCTIONNAIRES'].mean().nlargest(10).reset_index()
        fig = px.bar(df_tit_dep, x='LIBDEPARTEMENT', y='PART_DES_FONCTIONNAIRES', 
                     color='PART_DES_FONCTIONNAIRES', color_continuous_scale=[(0, '#c7e9c0'), (1, '#238b45')], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c3")
    with c28:
        st.markdown("**3.04 Départements les plus 'Précaires'**")
        df_prec_dep = df_filtered.groupby('LIBDEPARTEMENT')['PART_NON_PERMANENTS'].mean().nlargest(10).reset_index()
        fig = px.bar(df_prec_dep, x='LIBDEPARTEMENT', y='PART_NON_PERMANENTS', 
                     color='PART_NON_PERMANENTS', color_continuous_scale=SCALE_RED_VISIBLE, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c4")

    # Ligne 3
    c29, c30 = st.columns(2)
    with c29:
        st.markdown("**3.05 Évolution du Taux de Précarité (CDD)**")
        # CORRECTION PANDAS : Sélection explicite
        df_rt = df_filtered.groupby('AN')[['ETPCDD', 'ETPPNM']].apply(lambda x: (x['ETPCDD'].sum() / x['ETPPNM'].sum()*100) if x['ETPPNM'].sum()>0 else 0).reset_index(name='Taux_CDD')
        fig = px.line(df_rt, x='AN', y='Taux_CDD', markers=True, color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c5")
    with c30:
        st.markdown("**3.06 Évolution ETP CDD (Valeur Absolue)**")
        df_cdd = df_filtered.groupby('AN')['ETPCDD'].sum().reset_index()
        fig = px.bar(df_cdd, x='AN', y='ETPCDD', color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c6")

    # Ligne 4
    c31, c32 = st.columns(2)
    with c31:
        st.markdown("**3.07 Poids des CDI par Type de Statut**")
        df_cdi_stat = df_filtered.groupby('TYPESTATUT')['ETPCDI'].sum().reset_index()
        fig = px.pie(df_cdi_stat, values='ETPCDI', names='TYPESTATUT', hole=0.5, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c7")
    with c32:
        st.markdown("**3.08 Ratio CDI / CDD Global**")
        df_ratio = df_filtered.groupby('AN')[['ETPCDI', 'ETPCDD']].sum().reset_index()
        df_ratio['Ratio'] = df_ratio['ETPCDI'] / df_ratio['ETPCDD']
        fig = px.bar(df_ratio, x='AN', y='Ratio', title="Nombre de CDI pour 1 CDD", 
                     color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c8")

    # Ligne 5
    c33, c34 = st.columns(2)
    with c33:
        st.markdown("**3.09 Corrélation : Taille Moyenne Établissement vs Précarité**")
        df_sc = df_filtered.groupby('LIBDEPARTEMENT').agg({
            'ETPPNM': 'sum', 'FI_EJ': 'nunique', 'PART_NON_PERMANENTS': 'mean', 'TYPE_DEPARTEMENT': 'first'
        }).reset_index()
        df_sc['Taille_Moyenne'] = df_sc['ETPPNM'] / df_sc['FI_EJ']
        
        fig = px.scatter(df_sc, x='Taille_Moyenne', y='PART_NON_PERMANENTS', 
                         size='ETPPNM', color='TYPE_DEPARTEMENT', hover_name='LIBDEPARTEMENT',
                         labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t3_c9")
        
    with c34:
        st.markdown("**3.10 Focus : Le recours aux CDD en Île-de-France**")
        df_idf = df_filtered[df_filtered['LIBREGION'].str.contains('ILE DE FRANCE', na=False, case=False)]
        if not df_idf.empty:
            df_idf_g = df_idf.groupby('AN')['PART_NON_PERMANENTS'].mean().reset_index()
            fig = px.line(df_idf_g, x='AN', y='PART_NON_PERMANENTS', title="Taux Précarité IDF", 
                          color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t3_c10")
        else:
            st.info("Pas de données IDF.")


# ------------------------------------------------------------------------------
# ONGLET 4 : MÉTIERS & STRUCTURES
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("Analyse des Métiers")

    # Ligne 1
    c41, c42 = st.columns(2)
    with c41:
        st.markdown("**4.01 Classement par Famille de Métiers (selon le Volume d'ETP)**")
        df_met = df_filtered.groupby('REGROUPEMENT')['ETPPNM'].sum().nlargest(10).reset_index().sort_values('ETPPNM')
        fig = px.bar(df_met, y='REGROUPEMENT', x='ETPPNM', orientation='h', 
                     color_discrete_sequence=[COLOR_BLUE], labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t4_c1")
    with c42:
        st.markdown("**4.02 Treemap des Métiers**")
        df_mtree = df_filtered.groupby('REGROUPEMENT')['ETPPNM'].sum().reset_index()
        fig = px.treemap(df_mtree, path=['REGROUPEMENT'], values='ETPPNM', color='ETPPNM', 
                         color_continuous_scale=SCALE_BLUE_VISIBLE, labels=LABELS_DICT)
        
        # Suppression totale des bordures
        fig.update_traces(
            marker_line_width=0,
            marker_pad=dict(t=0, l=0, r=0, b=0)
        )
        
        fig.update_layout(
            margin=dict(t=0, l=0, r=0, b=0, pad=0),
            paper_bgcolor='white'
        )
        
        st.plotly_chart(fig, width="stretch", key="t4_c2")

    # Ligne 2
    c43, c44 = st.columns(2)
    with c43:
        st.markdown("**4.03 Évolution Temporelle du Top 3 Métiers**")
        # Calcul du Top 3 global sur la sélection
        top3 = df_filtered.groupby('REGROUPEMENT')['ETPPNM'].sum().nlargest(3).index
        df_top3 = df_filtered[df_filtered['REGROUPEMENT'].isin(top3)].groupby(['AN', 'REGROUPEMENT'])['ETPPNM'].sum().reset_index()
        fig = px.line(df_top3, x='AN', y='ETPPNM', color='REGROUPEMENT', labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t4_c3")

    with c44:
        st.markdown("**4.04 Focus : Métiers Soignants vs Administratifs (Top 3)**")
        # Création simplifiée de catégories
        def categ_metier(val):
            val = str(val).lower()
            if 'soin' in val or 'infirm' in val: return 'Soins'
            if 'admin' in val or 'direction' in val: return 'Administratif'
            return 'Autre'
        
        df_cat = df_filtered.copy()
        df_cat['CAT_METIER'] = df_cat['REGROUPEMENT'].apply(categ_metier)
        # Filtre sur le Top 3 (calculé en 4.03) pour cohérence
        df_cat_top3 = df_cat[df_cat['REGROUPEMENT'].isin(top3)]
        
        if not df_cat_top3.empty:
            df_cat_g = df_cat_top3.groupby(['AN', 'CAT_METIER'])['ETPPNM'].sum().reset_index()
            fig = px.bar(df_cat_g, x='AN', y='ETPPNM', color='CAT_METIER', barmode='stack', labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t4_c4")
        else:
            st.info("Pas de données pour le Top 3 Métiers dans ce focus.")

    # Ligne 3
    c45, c46 = st.columns(2)
    with c45:
        st.markdown("**4.05 Taux de Précarité par Famille Métier**")
        df_p_met = df_filtered.groupby('REGROUPEMENT')['PART_NON_PERMANENTS'].mean().nlargest(10).reset_index()
        fig = px.bar(df_p_met, x='PART_NON_PERMANENTS', y='REGROUPEMENT', orientation='h', 
                     color='PART_NON_PERMANENTS', color_continuous_scale=SCALE_RED_VISIBLE, labels=LABELS_DICT)
        st.plotly_chart(fig, width="stretch", key="t4_c5")

    with c46:
        st.markdown("**4.06 Focus : Famille de Métiers dans le Secteur Privé**")
        df_priv = df_filtered[df_filtered['TYPESTATUT']=='Privé'].groupby('REGROUPEMENT')['ETPPNM'].sum().nlargest(5).reset_index()
        if not df_priv.empty:
            fig = px.pie(df_priv, values='ETPPNM', names='REGROUPEMENT', labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t4_c6")
        else:
            st.info("Pas de données pour le Secteur Privé.")

    # Ligne 4
    c47, c48 = st.columns(2)
    with c47:
        st.markdown("**4.07 Focus : Famille de Métiers dans le Secteur Privé à but lucratif**")
        df_priv_luc = df_filtered[df_filtered['TYPESTATUT']=='Privé à but lucratif'].groupby('REGROUPEMENT')['ETPPNM'].sum().nlargest(5).reset_index()
        if not df_priv_luc.empty:
            fig = px.pie(df_priv_luc, values='ETPPNM', names='REGROUPEMENT', labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t4_c7")
        else:
            st.info("Pas de données pour le Secteur Privé à but lucratif.")

    with c48:
        st.markdown("**4.08 Focus : Famille de Métiers dans le Secteur Public**")
        df_pub = df_filtered[df_filtered['TYPESTATUT']=='Public'].groupby('REGROUPEMENT')['ETPPNM'].sum().nlargest(5).reset_index()
        if not df_pub.empty:
            fig = px.pie(df_pub, values='ETPPNM', names='REGROUPEMENT', labels=LABELS_DICT)
            st.plotly_chart(fig, width="stretch", key="t4_c8")
        else:
            st.info("Pas de données pour le Secteur Public.")


# ==============================================================================
# FOOTER
# ==============================================================================
st.markdown("---")
st.caption("D. ORFANIDIS & E. N'GUESSAN | SDA7 | Projet DM")