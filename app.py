import os
import streamlit as st
import re
import time
import sqlite3
import requests
import pandas as pd
from bs4 import BeautifulSoup

URL_BASE = "https://dakar-auto.com/senegal/voitures-4"
ENTETES = {"User-Agent": "Mozilla/5.0"}

def chercher(motif, texte):
    # retourne le texte trouvé, ou None si l'information n'existe pas
    resultat = re.search(motif, texte, re.IGNORECASE)
    if resultat:
        return resultat.group(1).strip()
    return None

def numeros_annonces(bloc):
    # les numéros d'annonces présents dans un bloc HTML
    liens = bloc.find_all("a", href=re.compile(r"/annonce-\d+"))
    return set(re.search(r"annonce-(\d+)", a["href"]).group(1) for a in liens)

def lire_page(html):
    soup = BeautifulSoup(html, "html.parser")
    annonces = []
    deja_vues = []
    for lien in soup.find_all("a", href=re.compile(r"/annonce-\d+")):
        ref = re.search(r"annonce-(\d+)", lien["href"]).group(1)
        if ref in deja_vues:
            continue
        deja_vues.append(ref)

        # on remonte dans le HTML tant que le bloc ne contient qu'une seule annonce
        bloc = lien
        while bloc.parent is not None and numeros_annonces(bloc.parent) == {ref}:
            bloc = bloc.parent

        lignes = list(bloc.stripped_strings)
        texte = " | ".join(lignes)

        # adresse du lien : /senegal/voitures/etat/categorie/marque/modele/annonce-ref
        adresse_web = requests.compat.urljoin(URL_BASE, lien["href"])
        morceaux = adresse_web.split("/")
        etat, categorie, marque, modele = None, None, None, None
        if len(morceaux) >= 10:
            etat, categorie, marque, modele = morceaux[-5:-1]

        titre = None
        for ligne in lignes:
            if re.search(r"(19|20)\d\d$", ligne):
                titre = ligne
                break

        lieu = None
        for ligne in lignes:
            if ", " in ligne and ligne != titre and not ligne.startswith("Par"):
                lieu = ligne
                break

        image = None
        balise = bloc.find("img")
        if balise:
            image = balise.get("data-src") or balise.get("src")

        annonces.append({
            "ref": ref,
            "titre": titre,
            "etat": etat,
            "categorie": categorie,
            "marque": marque,
            "modele": modele,
            "prix": chercher(r"(\d[\d\s.]*)[\s|]*F[\s|]*CFA", texte),
            "adresse": lieu,
            "kilometrage": chercher(r"(\d[\d\s.]*)\s*\|?\s*km\b", texte),
            "boite": chercher(r"\b(Automatique|Manuelle|Semi-automatique)\b", texte),
            "carburant": chercher(r"\b(Diesel|Essence|Hybride|[ÉE]lectrique|GPL)\b", texte),
            "proprietaire": chercher(r"\bPar\b[\s|]+([^|]+)", texte),
            "image": image,
            "lien": adresse_web,
            "texte_complet": texte,
        })
    return annonces

def scraper(nb_pages):
    donnees = []
    for page in range(1, min(nb_pages, 100) + 1):
        try:
            reponse = requests.get(URL_BASE, params={"page": page}, headers=ENTETES, timeout=30)
        except requests.RequestException as erreur:
            print("Page", page, "erreur :", erreur)
            continue
        if reponse.status_code != 200:
            print("Page", page, "code", reponse.status_code)
            continue
        annonces = lire_page(reponse.text)
        print("Page", page, ":", len(annonces), "annonces")
        if len(annonces) == 0:
            break
        donnees = donnees + annonces
        time.sleep(1)   # pause pour ne pas surcharger le site
    return pd.DataFrame(donnees)

# ---- à remplir avec vos liens ----
LIEN_KOBO = "https://ee.kobotoolbox.org/BnxqdPNS"
LIEN_GOOGLE = "https://forms.gle/xGVPACj9PzZqajWn9"
FICHIER_WEBSCRAPER = "data/dakar_auto_webscraper_brut.csv"

st.title("Projet Data Collection : Dakar-auto et climat du Sénégal")

if "choix" not in st.session_state:
    st.session_state.choix = "scraper"

# les trois boutons principaux
col1, col2, col3 = st.columns(3)
if col1.button("1. Scraper les données"):
    st.session_state.choix = "scraper"
if col2.button("2. Données brutes"):
    st.session_state.choix = "brutes"
if col3.button("3. Dashboard"):
    st.session_state.choix = "dashboard"

def lire_table(nom):
    connexion = sqlite3.connect("data/projet.db")
    try:
        df = pd.read_sql("SELECT * FROM " + nom, connexion)
    except Exception:
        df = pd.DataFrame()
    connexion.close()
    return df

if st.session_state.choix == "scraper":
    st.header("Collecte sur Dakar-auto")
    nb = st.number_input("Nombre de pages", 1, 100, 2)
    if st.button("Lancer le scraping"):
        with st.spinner("Collecte en cours..."):
            brut = scraper(int(nb))
        if brut.empty:
            st.error("Aucune annonce récupérée.")
        else:
            connexion = sqlite3.connect("data/projet.db")
            brut.to_sql("dakar_auto_dernier_scraping", connexion, if_exists="replace", index=False)
            connexion.close()
            st.success(str(len(brut)) + " annonces récupérées")
            st.dataframe(brut)
            st.download_button("Télécharger", brut.to_csv(index=False), "scraping.csv")

elif st.session_state.choix == "brutes":
    st.header("Données brutes (non nettoyées)")
    if os.path.exists(FICHIER_WEBSCRAPER):
        with open(FICHIER_WEBSCRAPER, "rb") as f:
            st.download_button("Télécharger le CSV Web Scraper", f.read(), "dakar_auto_webscraper_brut.csv")
        st.dataframe(pd.read_csv(FICHIER_WEBSCRAPER))
    else:
        st.warning("Le fichier Web Scraper n'est pas encore ajouté.")
    st.subheader("Bulletins climatiques (extraction brute)")
    climat_brut = lire_table("climat_brut")
    st.dataframe(climat_brut)
    st.download_button("Télécharger les bulletins bruts", climat_brut.to_csv(index=False), "climat_brut.csv")

else:
    st.header("Dashboard (données nettoyées)")
    source = st.radio("Source", ["Dakar-auto", "Climat"], horizontal=True)

    if source == "Dakar-auto":
        df = lire_table("dakar_auto")
        if df.empty:
            st.warning("Pas encore de données : exécutez le notebook.")
        else:
            marques = st.multiselect("Marques", sorted(df["marque"].dropna().unique()))
            if marques:
                df = df[df["marque"].isin(marques)]
            st.metric("Nombre d'annonces", len(df))
            st.metric("Prix médian (F CFA)", f"{df['prix'].median():,.0f}")
            st.subheader("Annonces par marque (10 premières)")
            st.bar_chart(df["marque"].value_counts().head(10))
            st.subheader("Annonces par année")
            st.bar_chart(df["annee"].value_counts().sort_index())
            st.subheader("Prix médian par marque")
            st.bar_chart(df.groupby("marque")["prix"].median().dropna().sort_values(ascending=False).head(10))
            st.subheader("Annonces par région")
            st.bar_chart(df["region"].value_counts().head(10))
            st.dataframe(df)
    else:
        df = lire_table("climat")
        annee = st.selectbox("Année", sorted(df["annee"].unique()))
        station = st.selectbox("Station", sorted(df["station"].unique()))
        une_annee = df[df["annee"] == annee]
        st.subheader("Évolution à " + station)
        st.line_chart(une_annee[une_annee["station"] == station].set_index("mois")[["maxmax", "minmin"]])
        mois = st.selectbox("Mois", sorted(une_annee["mois"].unique()))
        st.subheader("Comparaison entre les stations")
        st.bar_chart(une_annee[une_annee["mois"] == mois].set_index("station")["maxmax"])
        st.dataframe(une_annee)
        st.caption("Les valeurs suspectes sont signalées dans la colonne 'suspect' et ne sont pas corrigées.")

st.divider()
st.subheader("Évaluez l'application")
if LIEN_KOBO:
    st.link_button("Formulaire Kobo", LIEN_KOBO)
if LIEN_GOOGLE:
    st.link_button("Formulaire Google Forms", LIEN_GOOGLE)
