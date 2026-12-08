# Visualização

## Como os gráficos foram gerados

Os gráficos foram criados com Python, utilizando as bibliotecas Pandas e Matplotlib. O script responsável pela geração está em `scripts/gerar_graficos.py`.

Foram utilizados dois arquivos gerados pelo projeto:

- `saida/dashboard_dataset.csv`, para analisar a receita por categoria.
- `saida/event_counts.csv`, para analisar a quantidade de eventos.

Os gráficos utilizam os dados da amostra pequena do projeto, e não o conjunto de dados em escala.

Para gerar os gráficos em outro ambiente, primeiro é necessário criar um ambiente virtual e instalar as bibliotecas:

```bash
python3 -m venv ~/venv-graficos
source ~/venv-graficos/bin/activate
pip install matplotlib pandas
```

Com o ambiente virtual ativado, na raiz do repositório, execute:

```bash
python scripts/gerar_graficos.py
```

As imagens são salvas na pasta `docs/img/`.

## Gráfico 1: concentração da receita por categoria

![Concentração da receita por categoria](img/grafico_receita_categoria.png)

- **Pergunta de negócio:** Quais categorias concentram a maior parte da receita?
- **Leitura:** A categoria livros lidera com 48,76% da receita, seguida por eletrônicos, com 37,42%. Juntas, as duas representam 86,18% do total. Isso mostra que a receita está concentrada principalmente nessas duas categorias, enquanto moda representa uma participação menor, de 13,83%.
- **Por que este tipo de gráfico:** As barras horizontais facilitam a comparação dos valores pelo comprimento e permitem visualizar melhor os nomes das categorias. Também são mais práticas que um gráfico de pizza para comparar as participações.

## Gráfico 2: funil de eventos

![Funil de eventos](img/grafico_funil_eventos.png)

- **Pergunta de negócio:** Como os eventos se distribuem entre visualizações, adições ao carrinho e compras?
- **Leitura:** Na amostra, foram registrados 40 eventos de visualização, 14 de adição ao carrinho e 6 de compra. Considerando as visualizações como referência, a cada 100 eventos de visualização existem 35 eventos de adição ao carrinho e 15 eventos de compra. Isso mostra uma redução na quantidade de eventos ao longo das etapas.
- **Por que este tipo de gráfico:** As barras horizontais permitem visualizar a redução entre as etapas do funil e comparar facilmente as quantidades. Os percentuais complementam os números absolutos, mostrando a proporção de cada etapa em relação às visualizações.

**Limitação dos dados:** A análise considera a quantidade de eventos, e não pessoas únicas. Como os dados não possuem o campo `session_id`, não é possível identificar sessões individuais nem calcular uma taxa real de conversão por pessoa ou sessão. Portanto, o gráfico representa a distribuição dos eventos da amostra.