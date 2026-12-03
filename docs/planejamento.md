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

Os dados do projeto são gerados pelo arquivo `gerar_dados.py`, usando a seed 42. Isso é importante porque permite gerar os mesmos dados novamente, garantindo que a correção utilize exatamente os mesmos arquivos e informações.

Os arquivos utilizados no projeto são:

| Arquivo | Formato | O que representa |
|---|---|---|
| `events.jsonl` | JSONL | Registra as ações dos clientes, como visualizar produtos, adicionar ao carrinho e realizar compras. |
| `events.parquet` | Parquet | Armazena os eventos por colunas, facilitando as consultas e análises. |
| `products.json` | JSON | Contém o catálogo de produtos, com nome, categoria, marca e preço. |
| `products.parquet` | Parquet | Armazena as informações dos produtos por colunas, facilitando as análises. |
| `reviews.jsonl` | JSONL | Contém as avaliações dos clientes sobre os produtos, incluindo notas e comentários. |
| `titles.txt` | TXT | Guarda os títulos dos produtos, com um título em cada linha. |
| `features.parquet` | Parquet | Contém informações organizadas sobre os eventos, utilizadas para fazer previsões de compra. |

O Parquet organiza os dados por colunas, em vez de guardar todas as informações linha por linha. Isso permite consultar apenas as colunas necessárias, economizando espaço e facilitando as análises.

O projeto trabalha com dois volumes de dados:

- **Amostra:** fica na pasta `data/amostra`, ocupa aproximadamente 36 KB e é utilizada para executar e testar os estágios localmente.
- **Escala:** fica na pasta `aws-lab/data/escala`, com 5 milhões de eventos por padrão. Essa quantidade pode ser alterada usando a opção `--volume`. É utilizada para testar o processamento de uma quantidade maior de dados na AWS.

A amostra permite testar o funcionamento do projeto sem precisar processar uma grande quantidade de dados. Já a versão em escala permite verificar como as ferramentas de Big Data trabalham com volumes maiores.
## 4. Ferramentas de Big Data

## 5. Arquitetura

## 6. Riscos

## 7. Cronograma