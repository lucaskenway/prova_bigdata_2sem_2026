# Decisões técnicas

## wordcount

- **Problema:** Contar quantas vezes cada palavra aparece no arquivo, diferenciando letras maiúsculas e minúsculas.
- **Escolha:** Usei Python puro com `split()`, `defaultdict`, `sum()` e `sort()` para contar e ordenar as palavras. O resultado é salvo em CSV.
- **Alternativas consideradas:** Hadoop, PySpark RDD e `collections.Counter`.
- **Por que escolhi:** O Python permite mostrar as etapas do MapReduce sem precisar iniciar um cluster ou esperar o Spark carregar, rodando todo o processamento em **0,291s**.
- **Limitações e riscos:** O arquivo inteiro fica na memória RAM. Arquivos muito grandes podem consumir toda a memória.
- **O que mudaria:** Se os arquivos fossem maiores que a memória disponível, usaria Hadoop Streaming ou PySpark distribuído.

## stream

- **Problema:** Contar quantos eventos de cada tipo aparecem no arquivo `events.jsonl`.
- **Escolha:** Usei Spark Structured Streaming, com um esquema definido e o modo `availableNow=True`. O arquivo é copiado para uma pasta temporária antes da leitura.
- **Alternativas consideradas:** Apache Kafka ou leitura normal com `spark.read.json`.
- **Por que escolhi:** O arquivo da prova não recebe dados continuamente e a execução acontece sem internet. Por isso, não precisava configurar um servidor Kafka. O Spark Streaming também precisa acompanhar uma pasta, e não um arquivo isolado.
- **Limitações e riscos:** A cópia do arquivo ocupa espaço extra no disco. O uso de `.coalesce(1)` também junta os dados em uma única partição.
- **O que mudaria:** Em um sistema com eventos chegando o tempo todo, usaria Kafka e configuraria o processamento contínuo.

## NoSQL

- **Problema:** Contar quantos produtos existem em cada categoria.
- **Escolha:** Criei uma coleção de documentos em memória usando Python, com operações parecidas com as do MongoDB, como `$match`, `$group` e `$sort`.
- **Alternativas consideradas:** Redis ou um servidor MongoDB local.
- **Por que escolhi:** A coleção mantém os campos dos produtos e permite agrupar os dados por categoria sem precisar iniciar outro banco de dados.
- **Limitações e riscos:** Todos os documentos ficam na memória RAM e não existem índices para acelerar as consultas.
- **O que mudaria:** Se a quantidade de produtos ou de acessos aumentasse muito, usaria MongoDB ou Amazon DocumentDB.

## RDD

- **Problema:** Somar o valor das compras de cada usuário, considerando apenas os eventos do tipo `purchase`.
- **Escolha:** Usei a API RDD do PySpark com `textFile`, `map`, `filter`, `reduceByKey` e `sortBy`.
- **Alternativas consideradas:** `groupByKey`, Spark DataFrames e Spark SQL.
- **Por que escolhi:** O `reduceByKey` soma os valores antes de enviar os dados pela rede. Isso evita enviar todos os registros separadamente, como aconteceria com `groupByKey`.
- **Limitações e riscos:** RDD não aproveita o otimizador automático do Spark e pode ter mais custo de processamento entre Python e Java.
- **O que mudaria:** Se não fosse obrigatório usar RDD, escolheria Spark DataFrames, que são mais simples e podem ser mais rápidos.

## SQL

- **Problema:** Juntar os dados de compras com o catálogo de produtos para calcular a receita por categoria.
- **Escolha:** Usei Spark SQL com views temporárias, `INNER JOIN`, filtro de compras e `GROUP BY`.
- **Alternativas consideradas:** Fazer o cruzamento com RDD ou Pandas.
- **Por que escolhi:**  Os arquivos estão em Parquet. Assim, o Spark consegue ler apenas as colunas necessárias e aplicar filtros durante a leitura, evitando carregar dados desnecessários na memória.
- **Limitações e riscos:** Se muitos registros estiverem concentrados nos mesmos produtos, o processamento pode ficar desequilibrado. Isso pode deixar algumas partes do trabalho mais lentas.
- **O que mudaria:** Se a tabela de produtos ficasse maior, mas ainda coubesse na memória dos executores, avaliaria aumentar o limite de broadcast do Spark.

## ML

- **Problema:** Criar um modelo para prever se um evento representa uma conversão, usando os dados de `features.parquet`.
- **Escolha:** Usei `DecisionTreeClassifier` do scikit-learn, separando 70% dos dados para treino e 30% para teste.
- **Alternativas consideradas:** Regressão Logística e Spark MLlib.
- **Por que escolhi:** A árvore de decisão consegue trabalhar com relações entre os dados sem exigir que todas as colunas tenham a mesma escala. Também permite executar o treinamento sem iniciar o Spark.
- **Limitações e riscos:** A árvore pode decorar os dados de treino e apresentar resultados piores em dados novos. A acurácia sozinha também pode não mostrar todos os problemas do modelo.
- **O que mudaria:** Com mais dados, testaria Random Forest ou LightGBM e usaria outras medidas, como F1-Score e ROC-AUC.

## NLP

- **Problema:** Contar palavras e identificar o sentimento das avaliações como positivo, negativo ou neutro.
- **Escolha:** Usei listas de palavras positivas e negativas em Python. Antes da análise, as palavras passam por uma limpeza de letras maiúsculas e pontuação.
- **Alternativas consideradas:** Converter o `review_id` para número, usar TF-IDF com Regressão Logística ou modelos maiores, como BERT.
- **Por que escolhi:** A solução funciona sem internet e não precisa de uma base de dados para treinamento. Mantive o `review_id` como texto porque ele possui o prefixo `rev-`.
- **Limitações e riscos:** O método não entende bem frases com negação. Por exemplo, pode interpretar a palavra "ruim" como negativa mesmo em uma frase como "não é ruim". Também não remove acentos.
- **O que mudaria:** Removeria os acentos e testaria um modelo com TF-IDF e Regressão Logística se tivesse uma base maior de avaliações classificadas.

## DW

- **Problema:** Mostrar as cinco categorias com maior receita, da maior para a menor.
- **Escolha:** Usei `csv.DictReader` para ler os dados e `sort()` para ordenar a receita. Depois, selecionei os cinco primeiros resultados.
- **Alternativas consideradas:** Usar `reverse=True`, Spark SQL ou DuckDB.
- **Por que escolhi:** O arquivo já possui poucas linhas e os dados estão agrupados. O uso de `-item[1]` permite ordenar a receita do maior para o menor e manter a ordem alfabética nos empates.
- **Limitações e riscos:** Todos os dados são carregados na memória antes da ordenação.
- **O que mudaria:** Se fosse necessário ordenar milhões de registros, usaria Spark SQL ou DuckDB.

## viz

- **Problema:** Preparar o dataset final para visualização a partir do arquivo `top_categories.csv`, adicionando a participação percentual (`pct_share`) de cada categoria e gerando o CSV de saída.
- **Escolha:** Usei Python puro com os módulos `csv` e `argparse`. O `pct_share` foi calculado somando a receita total de todos os registros (`sum`) e dividindo a receita de cada categoria por esse total multiplicado por 100 (`receita / total_receita * 100`).
- **Alternativas consideradas:** Pandas, Matplotlib (para gerar imagem PNG diretamente) ou conectar direto em uma ferramenta de dashboard.
- **Por que escolhi:** O arquivo `top_categories.csv` já vem agregado com poucas linhas, então o módulo `csv` nativo resolve o cálculo rápido, sem dependências pesadas e sem precisar de interface gráfica ou internet dentro do Docker.
- **Limitações e riscos:** O script gera apenas os dados tabulares preparados, sem criar o gráfico visualmente. Além disso, o arredondamento em duas casas decimais (`:.2f`) pode fazer com que a soma final dos percentuais fique ligeiramente diferente de 100%.
- **O que mudaria:** Em uma empresa no dia a dia, conectaria essa tabela diretamente a uma ferramenta de BI interativa (como Amazon QuickSight, Metabase ou Power BI) para atualizar os gráficos automaticamente.

## Ambiente Docker

- **Problema:** Criar um ambiente que tenha as ferramentas necessárias para executar os estágios do projeto, sem depender da internet durante os testes.
- **Escolha:** Usei Docker com uma imagem baseada em Debian Bookworm, Python 3.10 e Java 17. Instalei as dependências necessárias para o projeto e configurei o `SPARK_LOCAL_HOSTNAME`. Também organizei os arquivos com o `Dockerfile` e o `.dockerignore`.
- **Alternativas consideradas:** Instalar todas as ferramentas diretamente no Ubuntu ou utilizar uma imagem pronta com Spark e Python.
- **Por que escolhi:** O Docker mantém as dependências do projeto em um ambiente separado e facilita executar os testes sempre com as mesmas versões. Também permite executar o projeto sem acesso à internet usando `--network none`.
- **Limitações e riscos:** A imagem ocupa espaço em disco e precisa ser reconstruída quando as dependências ou configurações mudam. O Spark também consome bastante memória durante a execução.
- **O que mudaria:** Em um ambiente com mais recursos, avaliaria uma configuração com vários contêineres ou um cluster Spark para distribuir o processamento.

## Pipeline integrado

- **Problema:** Executar os estágios do projeto em sequência e reunir os sete resultados no arquivo `pipeline_summary.json`.
- **Escolha:** Usei um script Python (`src/pipeline.py`) que executa cada etapa pelo `run.sh`. Também usei uma pasta temporária, que é apagada ao final.
- **Alternativas consideradas:** Importar as funções diretamente ou executar tudo por um script Bash.
- **Por que escolhi:** Dessa forma, cada etapa roda separadamente e usa o mesmo comando que será utilizado nos testes. Também evitei executar o estágio `viz`, porque ele não é necessário para gerar o resumo.
- **Limitações e riscos:** O Spark precisa iniciar e fechar em algumas etapas, aumentando o tempo total. Além disso, as etapas são executadas uma depois da outra.
- **O que mudaria:** Em um ambiente de produção, avaliaria ferramentas como Apache Airflow ou AWS Step Functions.

## API

- **Problema:** Disponibilizar os resultados do projeto por meio de rotas HTTP que retornam dados em JSON.
- **Escolha:** Usei FastAPI e Uvicorn. Os arquivos são carregados na memória quando a API inicia: uma lista mantém todas as categorias em ordem e um dicionário permite buscar uma categoria específica sem percorrer toda a lista.
- **Alternativas consideradas:** Flask ou o módulo `http.server` do Python.
- **Por que escolhi:** O FastAPI gerencia as rotas, valida parâmetros e serializa os retornos para JSON automaticamente com os cabeçalhos HTTP corretos, algo que teria de ser programado na mão no `http.server`. Além disso, inclui o `TestClient`, que permitiu testar os endpoints direto no `test_api.py` sem precisar subir um servidor externo.
- **Limitações e riscos:** Se os arquivos forem atualizados, será necessário reiniciar a API para carregar os novos dados. Um único worker também pode limitar o atendimento de muitas requisições.
- **O que mudaria:** Em produção, usaria vários workers e avaliaria um banco de dados ou cache para atualizar as informações sem reiniciar a API.

## Nuvem (AWS)

### Bucket S3 e Terraform

- **Problema:** Criar o bucket S3 para armazenar os dados do projeto.
- **Escolha:** Utilizar o recurso `awscc_s3_bucket`, do provider AWS Cloud Control.
- **Alternativas consideradas:** Utilizar `aws_s3_bucket` ou criar o bucket manualmente pelo console da AWS.
- **Por que escolhi:** O ambiente Learner Lab bloqueou a criação pelo recurso tradicional `aws_s3_bucket`, devido às políticas de permissão. Com `awscc_s3_bucket`, consegui criar o bucket usando Terraform e manter a infraestrutura definida em código.
- **Limitações:** O Learner Lab possui permissões restritas e nem todos os recursos da AWS podem ser criados ou alterados.
- **O que mudaria:** Em uma conta AWS sem essas restrições, poderia avaliar o uso de `aws_s3_bucket`, conforme a compatibilidade e as necessidades do projeto.

### Processamento com AWS Glue

- **Problema:** Processar os dados da camada Raw e gerar as camadas Silver, Gold e quarentena.
- **Escolha:** Utilizar AWS Glue 4.0 com 2 workers do tipo `G.1X`, totalizando 2 DPUs.
- **Alternativas consideradas:** Utilizar Amazon EMR, aumentar a quantidade de workers ou escolher workers do tipo `G.2X`.
- **Por que escolhi:** O Glue é um serviço serverless, então não precisei criar nem administrar um cluster. Além disso, o enunciado solicita o uso do Glue 4.0. A configuração escolhida processou 1 milhão de eventos em aproximadamente 135 segundos. A comparação de custos também mostrou que aumentar a quantidade de workers reduz o tempo de execução, mas não necessariamente o total de DPU-hora para a mesma carga de trabalho. O EMR não foi escolhido porque exigiria uma configuração de cluster que não era necessária para este projeto.
- **Limitações:** O tempo de execução e o custo dependem do volume de dados e dos recursos utilizados. O ambiente Learner Lab também limita algumas configurações.
- **O que mudaria:** Para volumes maiores, faria novos testes com diferentes quantidades e tipos de workers antes de definir a configuração.

### Formato de armazenamento

- **Problema:** Escolher um formato de armazenamento para facilitar as consultas e reduzir a quantidade de dados lidos pelo Athena.
- **Escolha:** Utilizar Parquet nas camadas Silver e Gold, mantendo os arquivos JSON na camada Raw.
- **Alternativas consideradas:** Manter os dados em JSON ou utilizar CSV nas camadas processadas.
- **Por que escolhi:** O Parquet é um formato colunar e permite que o Athena leia apenas as colunas necessárias para a consulta. No teste realizado, a consulta em JSON leu 124,03 MB e levou 1,324 segundo. Em Parquet, leu 175,97 KB e levou 838 milissegundos. Isso reduziu bastante a quantidade de dados lidos e o tempo da consulta.
- **Limitações:** O Parquet não é tão simples de visualizar ou editar manualmente quanto JSON e CSV. Também exige ferramentas que reconheçam esse formato e seu esquema.
- **O que mudaria:** Avaliaria particionar as camadas Silver e Gold por data ou por `event_type`, conforme o padrão das consultas, para reduzir ainda mais a leitura no Athena. Também poderia avaliar a compressão dos arquivos JSON da camada Raw.