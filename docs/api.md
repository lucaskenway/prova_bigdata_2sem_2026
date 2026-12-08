# API de consulta (MercadoFacil)

## 1. Como subir

A API é executada em um container Docker e utiliza os arquivos gerados pelo projeto no diretório `saida`.

Na raiz do repositório, execute:

```bash
docker run -d --rm --name api-teste -p 8000:8000 \
  -v "$PWD/saida:/saida" prova-bd \
  ./run.sh api --input /saida
```

A API utiliza a porta `8000` por padrão e fica disponível em:

```text
http://localhost:8000
```

O servidor escuta em `0.0.0.0`, permitindo o acesso pela porta publicada pelo Docker.

Os arquivos são carregados uma vez durante a inicialização da API. Para atualizar os dados consultados, é necessário reiniciar o container.

Para parar a API:

```bash
docker stop api-teste
```

### Arquivos necessários

Antes de iniciar a API, a pasta `saida` precisa conter estes quatro arquivos:

- `revenue_by_category.csv`
- `top_categories.csv`
- `dashboard_dataset.csv`
- `pipeline_summary.json`

Os três arquivos CSV são gerados pelos estágios `sql`, `dw` e `viz`, respectivamente. O arquivo JSON é gerado pelo estágio `pipeline`.

Na raiz do repositório, execute os comandos abaixo, na ordem apresentada, para gerar os arquivos:

```bash
mkdir -p saida

# 1. Receita por categoria
docker run --rm -v "$PWD":/app -w /app prova-bd \
  ./run.sh sql \
  --input data/amostra \
  --output saida/revenue_by_category.csv

# 2. Ranking das categorias
docker run --rm -v "$PWD":/app -w /app prova-bd \
  ./run.sh dw \
  --input saida/revenue_by_category.csv \
  --output saida/top_categories.csv

# 3. Dataset para visualização
docker run --rm -v "$PWD":/app -w /app prova-bd \
  ./run.sh viz \
  --input saida/top_categories.csv \
  --output saida/dashboard_dataset.csv

# 4. Resumo do pipeline
docker run --rm -v "$PWD":/app -w /app prova-bd \
  ./run.sh pipeline \
  --input data/amostra \
  --output saida/pipeline_summary.json
```

O estágio `pipeline` executa suas próprias etapas em um diretório temporário. Por isso, os três arquivos CSV são gerados separadamente para permanecerem disponíveis na pasta `saida`, junto com o resumo JSON.

Para conferir se os quatro arquivos foram criados:

```bash
ls -lh saida/revenue_by_category.csv \
       saida/top_categories.csv \
       saida/dashboard_dataset.csv \
       saida/pipeline_summary.json
```

Depois da geração dos arquivos, inicie a API com o comando apresentado no início desta seção.

Se algum arquivo obrigatório estiver ausente, a API gera um `FileNotFoundError`, informando o caminho do arquivo não encontrado.

## 2. Endpoints

Todos os endpoints utilizam o método HTTP `GET` e retornam dados no formato JSON.

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verifica se a API está funcionando. |
| GET | `/receita-por-categoria` | Retorna a receita de todas as categorias, em ordem alfabética pelo nome. |
| GET | `/receita-por-categoria/{categoria}` | Retorna a receita de uma categoria específica. |
| GET | `/top-categorias` | Retorna as categorias ordenadas pelo campo `rank`, com posição e participação percentual. |
| GET | `/resumo` | Retorna o conteúdo do arquivo `pipeline_summary.json`. |

### Formato dos dados

- Todas as respostas são JSON codificado em UTF-8, com as chaves em ordem alfabética.
- Os valores de `revenue` são retornados como texto, com duas casas decimais.
- O campo `pct_share` também é retornado como texto, com duas casas decimais.
- O campo `rank` é um número inteiro.
- O endpoint `/receita-por-categoria` retorna as categorias em ordem alfabética pelo nome.
- O endpoint `/top-categorias` retorna as categorias em ordem crescente pelo campo `rank`.
- O endpoint `/resumo` devolve o conteúdo de `pipeline_summary.json`.

## 3. Erros

A API retorna os erros no formato JSON, utilizando a chave `erro`.

| Código HTTP | Situação |
|---|---|
| 404 | Categoria não encontrada. |
| 404 | Rota inexistente. |
| 405 | Método HTTP não permitido. |

Exemplos:

**Categoria inexistente (404):**

```json
{
  "erro": "Categoria 'banana' não encontrada."
}
```

**Rota inexistente (404):**

```json
{
  "erro": "Rota não encontrada: /nao-existe"
}
```

**Método não permitido (405):**

```json
{
  "erro": "Método POST não permitido para /health"
}
```

## 4. Exemplos de requisição e resposta

Os exemplos abaixo foram obtidos durante os testes da API com `curl`, utilizando os dados disponíveis no diretório `saida`.

### Verificar funcionamento

Requisição:

```bash
curl -s localhost:8000/health
```

Resposta (HTTP 200):

```json
{
  "status": "ok"
}
```

### Consultar receita de todas as categorias

Requisição:

```bash
curl -s localhost:8000/receita-por-categoria
```

Resposta (HTTP 200):

```json
[
  {
    "category": "eletronicos",
    "revenue": "679.58"
  },
  {
    "category": "livros",
    "revenue": "885.52"
  },
  {
    "category": "moda",
    "revenue": "251.16"
  }
]
```

### Consultar uma categoria específica

Requisição:

```bash
curl -s localhost:8000/receita-por-categoria/livros
```

Resposta (HTTP 200):

```json
{
  "category": "livros",
  "revenue": "885.52"
}
```

### Consultar as categorias mais bem classificadas

Requisição:

```bash
curl -s localhost:8000/top-categorias
```

Resposta (HTTP 200):

```json
[
  {
    "category": "livros",
    "pct_share": "48.76",
    "rank": 1,
    "revenue": "885.52"
  },
  {
    "category": "eletronicos",
    "pct_share": "37.42",
    "rank": 2,
    "revenue": "679.58"
  },
  {
    "category": "moda",
    "pct_share": "13.83",
    "rank": 3,
    "revenue": "251.16"
  }
]
```

### Consultar o resumo do projeto

Requisição:

```bash
curl -s localhost:8000/resumo
```

Resposta (HTTP 200):

```json
{
  "categorias_ranqueadas": [
    "livros",
    "eletronicos",
    "moda"
  ],
  "event_counts": {
    "add_to_cart": 14,
    "purchase": 6,
    "view": 40
  },
  "ml_accuracy": 0.9444,
  "products_por_categoria": {
    "eletronicos": 4,
    "livros": 3,
    "moda": 3
  },
  "sentiment_counts": {
    "neg": 10,
    "neu": 3,
    "pos": 2
  },
  "top_category": "livros",
  "usuarios_com_receita": 6
}
```

### Testar categoria inexistente

Requisição:

```bash
curl -s localhost:8000/receita-por-categoria/banana
```

Resposta (HTTP 404):

```json
{
  "erro": "Categoria 'banana' não encontrada."
}
```

### Testar rota inexistente

Requisição:

```bash
curl -s localhost:8000/nao-existe
```

Resposta (HTTP 404):

```json
{
  "erro": "Rota não encontrada: /nao-existe"
}
```

### Testar método não permitido

Requisição:

```bash
curl -s -X POST localhost:8000/health
```

Resposta (HTTP 405):

```json
{
  "erro": "Método POST não permitido para /health"
}
```

## 5. Testes

Os testes da API estão em `tests/test_api.py`. Para executá-los na raiz do repositório:

```bash
pytest -q tests/test_api.py
```