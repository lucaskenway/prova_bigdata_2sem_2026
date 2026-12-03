# Projeto de Big Data – MercadoFacil

## 1. Problema de negócio

A MercadoFacil é uma loja online que tem muitos dados sobre seus clientes, produtos e compras. A empresa quer entender quais produtos vendem mais, quais categorias geram mais receita e o que os clientes pensam sobre os produtos. Também quer entender melhor o comportamento dos clientes para identificar possíveis compras futuras. O desafio é que existe uma quantidade muito grande de dados, chegando a milhões de registros, o que dificulta a análise.

## 2. Objetivos

- Organizar os dados da Parte B em três camadas: raw, silver e gold, usando o AWS Glue para processar os dados na AWS.

- Executar os 11 estágios da Parte A dentro do container Docker, usando a amostra de dados, sem internet e sem AWS, com todos os estágios finalizando com código de saída 0.

- Criar um ranking com as 5 categorias de maior receita, gerando o arquivo top_categories.csv com a posição de cada categoria.

- Analisar as avaliações dos clientes e gerar o arquivo sentiment.csv, classificando cada avaliação como pos, neg ou neu.

- Executar a previsão de compras usando os dados features.parquet e gerar o arquivo ml_metrics.json com a acurácia calculada.

- Executar o Glue Job localmente com um volume pequeno de dados e também na AWS, na região us-east-1, processando os dados em escala.
## 3. Dados e fontes

## 4. Ferramentas de Big Data

## 5. Arquitetura

## 6. Riscos

## 7. Cronograma