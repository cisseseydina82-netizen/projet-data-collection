# Guide : ce qu'il vous reste à faire

## 1. Installer et exécuter le notebook
1. Dézipper le dossier, ouvrir un terminal dedans.
2. `pip install -r requirements.txt notebook`
3. `jupyter notebook` puis ouvrir `examen_data_collection.ipynb`.
4. Exécuter les cellules dans l'ordre. **Après `scraper(1)`, comparer 3 annonces avec le site** (prix, km, boîte, propriétaire, image, adresse).
   Si une colonne est vide ou fausse, envoyer à l'assistant le résultat affiché et le HTML d'une annonce (clic droit > Inspecter > Copy outerHTML).
5. Ne lancer `scraper(100)` qu'après ce test.

## 2. Web Scraper (sans code, données brutes)
1. Installer l'extension Chrome « Web Scraper », ouvrir les outils développeur (F12) > onglet Web Scraper.
2. Create new sitemap : nom `dakar_auto`, Start URL `https://dakar-auto.com/senegal/voitures-4?page=[1-100]`
3. Add new selector : id `annonce`, type **Element**, Multiple coché, cliquer sur 2 blocs d'annonces entiers.
4. Entrer dans `annonce`, ajouter : titre, etat, prix, adresse, kilometrage, boite, carburant, proprietaire (type Text), image (type Image), lien (type Link). Multiple non coché.
5. Sitemap > Scrape, puis Export data > CSV. Aucun nettoyage.
6. Sitemap > Export sitemap : sauvegarder le texte dans `sitemap_dakar_auto.json`.
7. Renommer le CSV `dakar_auto_webscraper_brut.csv` et le mettre dans `data/`.
8. Prendre des captures d'écran.

## 3. Formulaires
**Kobo** : kobotoolbox.org > New project > Upload an XLSForm > `formulaire_kobo.xlsx` > vérifier > Deploy > copier le lien web.
**Google** : script.google.com > Nouveau projet > coller `formulaire_google.gs` > Exécuter `creerFormulaire` > autoriser > les liens s'affichent dans le journal.
Vérifier que le formulaire est publié et accessible à tous, puis tester les conditions : Autre, Non, Oui.
Le champ calculé « Niveau de satisfaction » est volontairement omis (consigne 10 : ignorer les calculs).

## 4. Application
1. Mettre les deux liens dans `LIEN_KOBO` et `LIEN_GOOGLE` (dans `app.py` et dans la dernière cellule du notebook).
2. Tester : `streamlit run app.py`

## 5. Mise en ligne
1. Créer un dépôt GitHub, y mettre `app.py`, `requirements.txt` et le dossier `data/` (avec `projet.db` et le CSV Web Scraper).
2. share.streamlit.io > Create app > choisir le dépôt et `app.py` > Deploy.
3. Ouvrir le lien en navigation privée et tester les 3 boutons.
Si le scraping échoue en ligne mais marche sur votre machine, le site bloque peut-être le serveur : le montrer en local dans la vidéo et le dire.
