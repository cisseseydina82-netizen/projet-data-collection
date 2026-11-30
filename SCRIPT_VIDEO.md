# Script vidéo (environ 10 min, maximum 12)
À dire avec vos propres mots. Les [crochets] se remplissent avec VOS résultats.

## Notebook (8 minutes)
**0:00 Introduction** (cellule titre)
« Bonjour, je m'appelle [nom], en Licence 2. Mon projet porte sur la collecte de données : les voitures sur Dakar-auto et les températures des bulletins de l'ANACIM. »

**0:45 Scraping** (cellules `chercher`, `lire_page`, `scraper`)
« Avec requests je télécharge chaque page, et BeautifulSoup lit le HTML. Je repère les liens qui contiennent "annonce". Pour chaque lien je remonte jusqu'au bloc de l'annonce. L'état, la marque et le modèle viennent de l'adresse du lien. Les autres informations sont trouvées avec des expressions régulières. Je fais une pause d'une seconde entre les pages. »
Montrer `test.head()` puis le nombre de lignes : « J'ai récupéré [n] annonces sur [p] pages. »
« Pour la version sans code, j'ai utilisé Web Scraper et exporté un CSV brut. » (montrer le sitemap)

**3:00 Nettoyage** (fonction `nettoyer`)
« Je supprime les doublons avec la référence, je transforme le prix et le kilométrage en nombres et j'extrais l'année et la région. Les valeurs manquantes restent vides. Problème que j'ai vu : [votre observation]. »

**4:00 Bulletins** (cellules PDF)
« pdfplumber lit les tableaux. Je récupère l'année et le mois dans le texte de la première page. J'ai 258 lignes pour 11 bulletins. »

**5:15 Nettoyage climat**
« J'harmonise les noms des stations, je remplace les virgules par des points, NP devient une valeur manquante. Je signale trois valeurs suspectes sans les changer, par exemple Bambey en janvier 2020 avec 2,9. »

**6:15 Base de données**
« J'enregistre les données brutes et nettoyées dans SQLite, puis je vérifie avec des requêtes SELECT. »

**7:00 Analyse** (graphiques)
« Ici on voit que [lire le graphique]. Il manque des mois, donc je ne conclus pas sur l'évolution complète. »

## Démonstration (2 minutes)
- **8:00** Ouvrir le lien en ligne. « L'application a trois boutons. »
- **8:15** Bouton 1 : scraper 2 pages.
- **8:45** Bouton 2 : télécharger le CSV brut.
- **9:10** Bouton 3 : dashboard, changer la source, utiliser un filtre marque puis station.
- **9:40** Ouvrir les liens Kobo et Google Forms. « Merci. »

## Avant d'enregistrer
Zoom sur votre ordinateur, partage d'écran, texte agrandi, notifications coupées. La consigne 19 semble demander que quelque chose (peut-être votre visage) apparaisse : activez la caméra, et confirmez avec un camarade.
Vérifier que le lien de la vidéo s'ouvre sans connexion à votre compte.
