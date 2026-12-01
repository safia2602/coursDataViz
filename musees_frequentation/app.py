import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Fréquentation des musées", layout="wide")
st.title("Fréquentation des musées de France")
st.write("Comment la fréquentation des musées a-t-elle évolué et quelles différences observe-t-on entre les établissements ?")

# ------ Données ------
df = pd.read_csv("data/freq_musees.csv", sep=";", dtype={"IDPatrimostat": str})
df = df.dropna(subset=["total"])
df = df.drop_duplicates(["IDPatrimostat", "annee"])

# ------ Filtres ------
annees = sorted(df["annee"].unique())
regions = sorted(df["region"].unique())

st.sidebar.header("Filtres")
choix_regions = st.sidebar.multiselect("Régions", regions, default=regions)
annee_a = st.sidebar.selectbox("Année de départ", annees, index=annees.index(2019))
annee_b = st.sidebar.selectbox("Année d'arrivée", annees, index=len(annees) - 1)
min_musees = st.sidebar.slider("Nombre minimum de musées par région", 1, 30, 5)

if len(choix_regions) == 0:
    st.warning("Choisis au moins une région.")
    st.stop()
if annee_a >= annee_b:
    st.warning("L'année de départ doit être avant l'année d'arrivée.")
    st.stop()

donnees = df[df["region"].isin(choix_regions)]

# Couleurs fixes (règle 24)
COULEUR_TOUS = "gray"
COULEUR_MEMES = "steelblue"
COULEUR_BARRES = "steelblue"
HAUSSE = "green"
BAISSE = "red"
HAUTEUR = 400  # même hauteur pour tous les graphiques (règle 22)

# ------ 1) Évolution ------
st.header("1) Évolution de la fréquentation")

total = donnees.groupby("annee")["total"].sum()

# Les musées qui déclarent ne sont pas les mêmes chaque année,
# donc je regarde aussi uniquement ceux présents toutes les années.
tableau = donnees.pivot_table(index="IDPatrimostat", columns="annee", values="total")
toujours_la = tableau[(tableau > 0).all(axis=1)].index
total_memes = donnees[donnees["IDPatrimostat"].isin(toujours_la)].groupby("annee")["total"].sum()

courbes = pd.DataFrame({
    "Tous les musées": total,
    "Musées présents toutes les années": total_memes,
})
fig = px.line(courbes, markers=True,
              color_discrete_map={"Tous les musées": COULEUR_TOUS,
                                  "Musées présents toutes les années": COULEUR_MEMES})
fig.update_yaxes(rangemode="tozero", title="Nombre d'entrées")  # axe à zéro (règle 17)
fig.update_xaxes(title="Année", dtick=1)
fig.update_layout(height=HAUTEUR, legend_title_text="")
st.plotly_chart(fig, width="stretch")
st.caption("Le nombre de musées qui déclarent change chaque année, c'est pour ça que je montre aussi "
           "les musées présents toutes les années.")

# ------ 2) Régions ------
st.header("2) Différences entre les régions")

# comparaison des musées qui ont des entrées les deux années
ok = tableau[(tableau[annee_a] > 0) & (tableau[annee_b] > 0)].copy()
region_musee = donnees.drop_duplicates("IDPatrimostat").set_index("IDPatrimostat")["region"]
ok["region"] = region_musee

reg = ok.groupby("region").agg(depart=(annee_a, "sum"), arrivee=(annee_b, "sum"), nb=(annee_a, "count"))
reg = reg[reg["nb"] >= min_musees]
reg["variation"] = (reg["arrivee"] / reg["depart"] - 1) * 100
reg["sens"] = reg["variation"].apply(lambda v: "hausse" if v >= 0 else "baisse")
reg = reg.reset_index().sort_values("variation")

if len(reg) == 0:
    st.info("Aucune région avec assez de musées, baisse le minimum dans le menu à gauche.")
else:
    fig = px.bar(reg, x="variation", y="region", orientation="h", color="sens",
                 color_discrete_map={"hausse": HAUSSE, "baisse": BAISSE},
                 hover_data=["nb"])
    fig.add_vline(x=0, line_color="black")  # ligne de zéro (règle 25)
    fig.update_xaxes(title=f"Variation des entrées entre {annee_a} et {annee_b} (%)")
    fig.update_yaxes(title="")
    fig.update_layout(height=max(HAUTEUR, 30 * len(reg) + 100), legend_title_text="")
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Calculé sur les musées qui ont des entrées en {annee_a} et en {annee_b}. "
               f"Les régions avec moins de {min_musees} musées sont cachées.")

# ------ 3) Établissements ------
st.header("3) Différences entre les établissements")

en_b = donnees[(donnees["annee"] == annee_b) & (donnees["total"] > 0)]

nb_top = st.slider("Nombre de musées dans le classement", 5, 30, 10)
top = en_b.nlargest(nb_top, "total")
part = top["total"].sum() / en_b["total"].sum() * 100

fig = px.bar(top, x="total", y="nom_du_musee", orientation="h",
             color_discrete_sequence=[COULEUR_BARRES])
fig.update_xaxes(range=[0, top["total"].max() * 1.05], title="Nombre d'entrées")  # part de zéro (règle 17)
fig.update_yaxes(title="", categoryorder="total ascending")
fig.update_layout(height=max(HAUTEUR, 30 * nb_top + 100))
st.plotly_chart(fig, width="stretch")
st.caption(f"Ces {nb_top} musées représentent {part:.0f} % des entrées de {annee_b}.")

st.subheader("Répartition des musées selon leur taille")
bins = st.slider("Nombre de classes de l'histogramme", 5, 60, 25)
fig = px.histogram(x=np.log10(en_b["total"]), nbins=bins, color_discrete_sequence=[COULEUR_BARRES])
fig.update_xaxes(title="log10 du nombre d'entrées (3 = 1 000 ; 4 = 10 000 ; 5 = 100 000 ; 6 = 1 million)")
fig.update_yaxes(title="Nombre de musées")
fig.update_layout(height=HAUTEUR)
st.plotly_chart(fig, width="stretch")
st.caption("J'utilise une échelle logarithmique parce que quelques musées ont beaucoup plus d'entrées que les autres.")

# ------ 4) Conclusion ------
st.header("4) Ce qu'on observe")
st.write("""
(Chiffres calculés sur toute la France entre 2019 et 2024, à partir des musées présents les deux années.)

- La fréquentation s'effondre en 2020 (environ -64 %) à cause de la crise sanitaire, puis remonte :
  en 2024 elle dépasse 2019 d'environ 8 %.
- Mais tous les musées n'ont pas retrouvé leur niveau : seulement 53 % ont plus d'entrées qu'en 2019.
- La fréquentation est très concentrée : 10 musées font environ 45 % des entrées en 2024
  et l'Île-de-France environ 59 %.
- Les régions évoluent différemment : par exemple les Pays de la Loire et PACA sont bien au-dessus de 2019,
  alors que la Nouvelle-Aquitaine et les Hauts-de-France sont en dessous.

""")
