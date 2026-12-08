import os
import pandas as pd
import matplotlib.pyplot as plt

PASTA_SAIDA = "docs/img"
os.makedirs(PASTA_SAIDA, exist_ok=True)

# Gráfico A: participação da receita por categoria
receita = pd.read_csv("saida/dashboard_dataset.csv")
receita = receita.sort_values("pct_share", ascending=True)

plt.figure(figsize=(9, 5))
barras = plt.barh(receita["category"], receita["pct_share"])

plt.title("Concentração da receita por categoria")
plt.xlabel("Participação na receita (%)")
plt.ylabel("Categoria")
plt.xlim(0, receita["pct_share"].max() * 1.2)

for barra, valor in zip(barras, receita["pct_share"]):
    plt.text(valor + 0.5, barra.get_y() + barra.get_height() / 2,
             f"{valor:.2f}%", va="center")

plt.tight_layout()
plt.savefig(os.path.join(PASTA_SAIDA, "grafico_receita_categoria.png"),
            dpi=150)
plt.close()

# Gráfico B: quantidade de eventos
eventos = pd.read_csv("saida/event_counts.csv")
ordem = ["view", "add_to_cart", "purchase"]

eventos["event_type"] = pd.Categorical(
    eventos["event_type"],
    categories=ordem,
    ordered=True
)
eventos = eventos.sort_values("event_type")

total_visualizacoes = eventos.loc[
    eventos["event_type"] == "view", "count"
].iloc[0]

eventos["pct_visualizacoes"] = (
    eventos["count"] / total_visualizacoes * 100
)

nomes = {
    "view": "Visualizações",
    "add_to_cart": "Adições ao carrinho",
    "purchase": "Compras"
}
eventos["nome"] = eventos["event_type"].map(nomes)

plt.figure(figsize=(9, 5))
barras = plt.barh(eventos["nome"], eventos["count"])

plt.title("Funil de eventos: visualizações → carrinho → compras")
plt.xlabel("Quantidade de eventos")
plt.ylabel("Tipo de evento")

for barra, valor, percentual in zip(
    barras, eventos["count"], eventos["pct_visualizacoes"]
):
    plt.text(valor + 0.5, barra.get_y() + barra.get_height() / 2,
             f"{valor} ({percentual:.1f}%)", va="center")

plt.xlim(0, eventos["count"].max() * 1.2)
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(os.path.join(PASTA_SAIDA, "grafico_funil_eventos.png"),
            dpi=150)
plt.close()

print("Gráficos gerados:")
print(os.path.join(PASTA_SAIDA, "grafico_receita_categoria.png"))
print(os.path.join(PASTA_SAIDA, "grafico_funil_eventos.png"))
