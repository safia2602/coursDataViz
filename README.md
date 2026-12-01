# Fréquentation des musées de France
 
Tableau de bord Streamlit sur la fréquentation des musées (2014-2024).
 
**Question :** Comment la fréquentation des musées a-t-elle évolué et quelles différences observe-t-on entre les établissements ?
 
**Données :** [Fréquentation des musées de France (data.gouv.fr)](https://www.data.gouv.fr/datasets/frequentation-des-musees-de-france-1), fichier `data/freq_musees.csv`.
 
## Lancer l'application
 
```
pip install -r requirements.txt
streamlit run app.py
```
 
## Ce que contient le tableau de bord
 
1. **Évolution** : courbe des entrées par année, pour tous les musées et pour les musées présents toutes les années.
2. **Régions** : variation des entrées entre deux années choisies.
3. **Établissements** : classement des musées les plus fréquentés et histogramme de leur taille.
4. **Conclusion** : résultats principaux.
Filtres : régions, année de départ, année d'arrivée, nombre minimum de musées par région, taille du classement, nombre de classes de l'histogramme.
 
## Règles d'intégrité appliquées
 
- **Règle 17 (échelle)** : les barres et la courbe commencent à zéro.
- **Règle 18 (type de graphique)** : courbe pour le temps, barres pour comparer des musées ou des régions, histogramme pour la répartition.
- **Règle 20 (pas de double axe)** : un seul axe vertical par graphique.
- **Règle 22 (rapport hauteur/largeur)** : même hauteur pour tous les graphiques.
- **Règle 23 (classes d'histogramme)** : le nombre de classes est réglable pour vérifier que la forme ne change pas.
- **Règle 24 (couleurs)** : une couleur par catégorie, la même partout (vert = hausse, rouge = baisse, bleu = barres).
- **Règle 25 (zéro)** : ligne de zéro sur le graphique des variations par région.

## Choix de méthode
 
Les musées qui déclarent ne sont pas les mêmes chaque année. Pour ne pas confondre une vraie évolution avec un changement de musées, je compare les régions uniquement sur les musées qui ont des entrées les deux années, et je trace une deuxième courbe avec les musées présents toutes les années. Les régions avec très peu de musées sont cachées (par exemple Saint-Pierre-et-Miquelon n'a qu'un musée).
 
## Résultats 
 
- Chute d'environ 64 % en 2020, puis retour au-dessus du niveau de 2019 en 2024 (+8 % environ).
- Seulement 53 % des musées ont plus d'entrées qu'en 2019.
- 10 musées font environ 45 % des entrées, et l'Île-de-France environ 59 %.
- Pays de la Loire (+17 %) et PACA (+17 %) sont bien au-dessus de 2019, Nouvelle-Aquitaine (-7 %) et Hauts-de-France (-6 %) en dessous.

## Limites
 
Les données sont déclaratives et environ 1 500 lignes ont 0 entrée, elles sont exclues des variations. 
Les données ne permettent pas d'expliquer les causes des différences.
 