# Decisões técnicas

> Template. Apague as instruções em itálico e preencha tudo com as **suas**
> escolhas. Cada estágio e cada parte da nuvem precisa de uma entrada.
> Argumentos genéricos ("é a mais usada", "é mais fácil") não pontuam.
> Use fatos dos dados da MercadoFacil: tamanho, formato, cardinalidade,
> distribuição, custo, tempo medido.

## Como preencher uma entrada

| Campo | O que escrever |
|---|---|
| **Problema** | O que o estágio precisa resolver, em uma frase, com o contexto dos dados. |
| **Escolha** | O que você usou (ferramenta, API, técnica ou modelo) e como ficou o desenho. |
| **Alternativas consideradas** | Ao menos uma outra opção real, e o que ela faria diferente. |
| **Por que a escolha** | Argumentos ligados ao problema e aos dados, com números ou testes seus quando possível. |
| **Limitações e riscos** | Onde a sua escolha falha, fica cara ou não escala. |
| **O que mudaria em outro cenário** | Que mudança nos dados ou nos requisitos faria você trocar de escolha. |

### Exemplo de forma (domínio fictício, não faz parte da prova)

> **Problema:** deduplicar 2 milhões de cadastros de clientes de uma rede de
> farmácias que chegam em CSV diário.
> **Escolha:** chave composta de CPF normalizado e data de nascimento, mantendo o registro mais recente.
> **Alternativas consideradas:** comparação aproximada de nomes.
> **Por que a escolha:** 98% dos registros têm CPF válido (medido em 50 mil
> linhas), a chave exata é determinística e roda em uma passada. A comparação aproximada custaria
> comparações quadráticas sem ganho para esses 98%.
> **Limitações e riscos:** os 2% sem CPF não são deduplicados; CPF digitado errado gera duplicata.
> **O que mudaria:** se a proporção sem CPF passasse de 10%, eu avaliaria combinar com comparação aproximada.

# Decisões técnicas

## wordcount
- **Problema:** Contar quantas vezes cada palavra exata aparece em um arquivo de texto (diferenciando maiúsculas de minúsculas) e salvar em CSV ordenado pela contagem (maior primeiro) e ordem alfabética.
- **Escolha:** MapReduce em memória com Python puro (`conteudo.split()`, `defaultdict(list)`, `sum()` e `sort` com `(-item[1], item[0])`), salvando o CSV com `lineterminator="\n"`.
- **Alternativas consideradas:** Hadoop / Hadoop Streaming, PySpark RDD (`flatMap` + `reduceByKey`) e `collections.Counter`.
- **Por que a escolha:** Deixa claras as três etapas do MapReduce (Map, Shuffle e Reduce) sem precisar subir um cluster Hadoop nem esperar o Spark iniciar. Nos testes com `time`, o Python puro rodou em **0,291s** contra **[COLAR TEMPO DO SPARK]** do Spark local, mantendo a diferença entre maiúsculas e minúsculas (`case-sensitive`).
- **Limitações e riscos:** Como carrega o arquivo inteiro na memória RAM de uma única máquina, textos de dezenas de gigabytes causariam falta de memória.
- **O que mudaria em outro cenário:** Se os arquivos fossem maiores que a memória RAM da máquina (dezenas de GB), eu usaria Hadoop Streaming ou PySpark RDD distribuído em vários computadores.

## stream
- **Problema:** Contar quantos eventos de cada tipo (`event_type`) aparecem no arquivo `events.jsonl` simulando um fluxo contínuo.
- **Escolha:** Spark Structured Streaming com schema fixo (`StructType`), gatilho `.trigger(availableNow=True)`, `.outputMode("complete")`, cópia do arquivo de entrada para uma pasta temporária e gravação via `foreachBatch` + `.coalesce(1)`.
- **Alternativas consideradas:** Ler de uma fila Apache Kafka em tempo real ou fazer leitura batch comum (`spark.read.json`).
- **Por que a escolha:** Como a entrada da prova é um arquivo parado (`events.jsonl`) rodando sem internet (`--network none`), subir um servidor Kafka não faria sentido. O `readStream.json()` do Spark exige uma **pasta** para vigiar arquivos novos (e não o nome de um arquivo só), por isso o código copia o arquivo de `--input` para uma pasta temporária isolada antes de ler.
- **Limitações e riscos:** O `.coalesce(1)` junta toda a saída em uma única partição antes de salvar, e copiar o arquivo de entrada usa o dobro de espaço temporário no disco.
- **O que mudaria em outro cenário:** Em produção com dados chegando em tempo real, eu trocaria a leitura de pasta por um tópico Apache Kafka, mudaria `availableNow=True` para `processingTime="10 seconds"` e salvaria o checkpoint no S3.

## NoSQL
- **Problema:** Contar quantos produtos existem por categoria a partir de uma coleção de documentos JSON/JSONL.
- **Escolha:** Coleção orientada a documentos em memória com Python puro (`DocumentCollection`), usando etapas no estilo MongoDB (`$match`, `$group` e `$sort`) e salvando o JSON ordenado.
- **Alternativas consideradas:** Banco chave-valor puro (como Redis, onde o valor é um bloco fechado e não dá para filtrar ou agrupar por campos internos sem abrir tudo no código) ou subir um servidor MongoDB local.
- **Por que a escolha:** O modelo de documentos mantém os campos do catálogo (`product_id`, `category`, `brand`, `price`, `title`) e permite agrupar direto por `category` sem precisar de um banco rodando em segundo plano no container sem rede (`--network none`).
- **Limitações e riscos:** Guarda todos os documentos na RAM e percorre a lista inteira a cada etapa, sem índices.
- **O que mudaria em outro cenário:** Com milhões de produtos ou muitos acessos ao mesmo tempo, eu usaria um MongoDB ou Amazon DocumentDB gerenciado com índice no campo `category`.

## RDD
- **Problema:** Somar o valor total gasto por cada `user_id` olhando apenas eventos de compra (`purchase`) no `events.jsonl`.
- **Escolha:** API RDD do PySpark (`sc.textFile`), usando `map`, `filter`, `reduceByKey` e `sortBy`, gravando o CSV com `lineterminator="\n"`.
- **Alternativas consideradas:** Usar `groupByKey` no RDD ou fazer com DataFrames / Spark SQL.
- **Por que a escolha:** Dentro de RDD, o `reduceByKey` soma os valores localmente em cada partição antes de mandar pela rede (Shuffle), economizando banda e memória em comparação ao `groupByKey` (que envia todos os registros soltos pela rede).
- **Limitações e riscos:** RDDs não passam pelo otimizador automático do Spark e gastam CPU convertendo dados entre Python e Java (JVM) a cada etapa.
- **O que mudaria em outro cenário:** Se não fosse obrigatório usar RDD, eu faria com Spark DataFrames (`groupBy("user_id").agg(sum("price"))`) para ser mais rápido e simples.

## SQL
- **Problema:** Cruzar as compras (`events.parquet`) com o catálogo (`products.parquet`) para calcular a receita total por categoria em ordem alfabética.
- **Escolha:** Spark SQL com views temporárias (`createOrReplaceTempView`), `INNER JOIN` por `product_id`, filtro `WHERE e.event_type = 'purchase'` e `GROUP BY p.category`.
- **Alternativas consideradas:** Fazer o join usando RDD (`pairRDD.join`) ou juntar as tabelas em memória com Pandas.
- **Por que a escolha:** Como os arquivos estão em Parquet, o Spark lê apenas as colunas necessárias e empurra o filtro de compras direto para a leitura do arquivo, como mostra o `.explain()` (**[COLAR SAÍDA REAL DO PushedFilters, TIPO DE JOIN DO .explain() E TAMANHO DO products.parquet]**).
- **Limitações e riscos:** O cruzamento usa `product_id`; se poucos produtos tiverem quase todas as compras (*data skew*) em uma base gigante onde `products` passe de 10 MB (`spark.sql.autoBroadcastJoinThreshold`), o join padrão do Spark para tabelas grandes (**SortMergeJoin**) vai sobrecarregar poucos executores.
- **O que mudaria em outro cenário:** Se `products.parquet` passasse de 10 MB (ex.: 30 MB), mas ainda coubesse na memória RAM dos executores, eu aumentaria `spark.sql.autoBroadcastJoinThreshold` para manter o broadcast sem trafegar a tabela de eventos na rede.

## ML
- **Problema:** Treinar um modelo para prever se o usuário converteu (`converteu`) usando `price`, `price_ratio` e `user_bucket` do `features.parquet` e salvar a acurácia em JSON.
- **Escolha:** `DecisionTreeClassifier(random_state=42)` do `scikit-learn` com 70% dos dados para treino e 30% para teste (`train_test_split(..., test_size=0.3, random_state=42)`).
- **Alternativas consideradas:** Regressão Logística (`LogisticRegression`) ou Spark MLlib.
- **Por que a escolha:** A árvore de decisão não exige colocar as colunas na mesma escala, captura relações não-lineares entre preço e faixa de usuário e treinou em **[COLAR TEMPO DO time ml]** (incluindo a subida do container Docker) sem precisar abrir o Spark. O `random_state=42` garante sempre o mesmo resultado.
- **Limitações e riscos:** Uma árvore única sem limite de profundidade pode decorar os dados de treino (*overfitting*), e olhar só a acurácia pode enganar se houver muito mais casos de não-conversão do que de conversão.
- **O que mudaria em outro cenário:** Em produção com mais dados, eu usaria `RandomForestClassifier` ou `LightGBM`, validação cruzada e métricas como F1-Score e ROC-AUC.

## NLP
- **Problema:** Contar as palavras (tokens) e classificar o sentimento (`pos`, `neg`, `neu`) das avaliações em `reviews.jsonl`, ordenando por `review_id` crescente.
- **Escolha:** Classificador baseado em listas (`set`) de palavras positivas e negativas em Python puro, limpando cada palavra com `.lower().strip(string.punctuation)` e mantendo `review_id` como texto (`'rev-000000000000'`).
- **Alternativas consideradas:** Converter `review_id` para `int`, usar modelos clássicos leves como `TF-IDF + Regressão Logística` (que rodam offline, mas precisam de base rotulada para treinar) ou modelos pesados como `BERT` (que exigem baixar pesos da internet).
- **Por que a escolha:** Buscar palavras em um `set` é instantâneo, funciona 100% offline sem precisar de dados de treino e manter `review_id` como string evita erro no prefixo `'rev-'` enquanto ordena certo por causa dos zeros à esquerda. O `.lower().strip(string.punctuation)` faz palavras como `"Excelente!"` baterem com `"excelente"` na lista.
- **Limitações e riscos:** Como o código não tira acentos, palavras com acento no texto (como `"não"` ou `"ótima"`) não batem com as palavras sem acento da lista (`"nao"`, `"otima"`). Além disso, analisar palavra por palavra não entende negações juntas (ex.: `"nao e ruim"` conta `"ruim"` como negativo), e limpar pontuação/maiúsculas pode dar diferença se a correção esperar o texto exato sem limpeza.
- **O que mudaria em outro cenário:** Eu removeria acentos antes de buscar na lista e, se houvesse uma base rotulada maior, treinaria um modelo leve `TfidfVectorizer(ngram_range=(1, 2))` com `LogisticRegression` offline para pegar pares de palavras como `"nao gostei"`.

## DW
- **Problema:** Gerar o ranking das 5 categorias com maior receita a partir do `revenue_by_category.csv`, ordenando por receita decrescente e desempatando por nome crescente (`A -> Z`).
- **Escolha:** Leitura com `csv.DictReader` em Python puro e ordenação com `registros.sort(key=lambda item: (-item[1], item[0]))`, pegando os 5 primeiros (`[:5]`) e salvando com `lineterminator="\n"`.
- **Alternativas consideradas:** Usar `reverse=True` na ordenação ou fazer a consulta no Spark SQL / DuckDB.
- **Por que a escolha:** O arquivo já chega agregado com poucas linhas e rodou em **[COLAR TEMPO DO time dw]** sem o tempo de abrir o Spark. Negar a receita (`-item[1]`) ordena do maior para o menor enquanto mantém o desempate alfabético `A -> Z` (o que `reverse=True` inverteria para `Z -> A`).
- **Limitações e riscos:** Carrega toda a lista na memória RAM antes de ordenar.
- **O que mudaria em outro cenário:** Se fosse um ranking direto sobre milhões de produtos ou clientes sem pré-agregação, eu faria a ordenação no Spark SQL ou DuckDB.

## Ambiente Docker
- **Problema:** Empacotar Python, Java, PySpark, pandas e scikit-learn em uma imagem reproduzível que funcione isolada e sem internet (`--network none`).

## pipeline integrado
(mesmos campos)

## api
- **Problema:** Disponibilizar os resultados do pipeline (receita por categoria, ranking top 5 e resumo) em rotas HTTP JSON com chaves ordenadas e respostas de erro padronizadas (`{"erro": ...}`).
- **Escolha:** API REST com `FastAPI` e `Uvicorn` (`src/api.py`), carregando os arquivos prontos da pasta `--input` para a memória na inicialização em duas estruturas (lista ordenada e dicionário por categoria), inserindo as chaves dos dicionários já em ordem alfabética e usando handlers customizados para erros 404 e 405.
- **Alternativas consideradas:** Usar `Flask` ou o módulo nativo `http.server` do Python.
- **Por que a escolha:** Guardar os dados em **lista** entrega todas as categorias já ordenadas em `/receita-por-categoria`, enquanto o **dicionário** permite achar uma categoria específica direto pela chave em `/receita-por-categoria/{categoria}` sem varrer a lista inteira. Como o Python preserva a ordem de inserção das chaves e o `pipeline_summary.json` já foi salvo com `sort_keys=True`, todas as respostas saem ordenadas sem precisar reordenar a cada requisição HTTP.
- **Limitações e riscos:** Como os arquivos são lidos apenas uma vez na subida do servidor, atualizações nos arquivos da pasta `--input` só aparecem se reiniciar a API; além disso, um único worker Uvicorn limita o atendimento sob muitas requisições simultâneas.
- **O que mudaria em outro cenário:** Em produção, eu colocaria a API atrás de um Load Balancer com vários workers e conectaria os endpoints a um banco ou cache (Redis/DynamoDB) para refletir novos dados sem reiniciar o servidor.
## Nuvem (AWS)
Uma entrada para cada decisão abaixo, com os mesmos campos:
- Alternativa ao recurso bloqueado para criar o bucket
- Definição e propósito de cada camada (`raw`, `silver`, `gold`)
- Regras de validação da silver e tratamento dos rejeitados
- Escolha das tabelas gold
- Tipo e número de workers do job
- Organização física dos dados comparada no Athena
