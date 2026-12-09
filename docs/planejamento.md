# Projeto de Big Data: MercadoFacil

## 1. Problema de negócio

A MercadoFacil é uma loja online que tem muitos dados sobre seus clientes, produtos e compras. A empresa quer entender quais produtos vendem mais, quais categorias geram mais receita e o que os clientes pensam sobre os produtos. Também quer entender melhor o comportamento dos clientes para identificar possíveis compras futuras. O desafio é que existe uma quantidade muito grande de dados, chegando a milhões de registros, o que dificulta a análise.

## 2. Objetivos

- Organizar os dados da Parte B em três camadas: raw, silver e gold, usando o AWS Glue para processar os dados na AWS.
- Executar os 11 estágios da Parte A dentro do container Docker, usando a amostra de dados, sem internet e sem AWS, com todos os estágios finalizando com código de saída 0.
- Criar um ranking com as 5 categorias de maior receita, gerando o arquivo `top_categories.csv` com a posição de cada categoria.
- Analisar as avaliações dos clientes e gerar o arquivo `sentiment.csv`, classificando cada avaliação como pos, neg ou neu.
- Executar a previsão de compras usando os dados `features.parquet` e gerar o arquivo `ml_metrics.json` com a acurácia calculada.
- Executar o Glue Job localmente com um volume pequeno de dados e também na AWS, na região `us-east-1`, processando os dados em escala.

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
- **Escala:** fica na pasta `aws-lab/data/escala`. O planejamento inicial previa 5 milhões de eventos, quantidade que pode ser configurada usando a opção `--volume`. Entretanto, devido às limitações de memória do ambiente, a execução em escala documentada na AWS foi realizada com 1 milhão de eventos.

A amostra permite testar o funcionamento do projeto sem precisar processar uma grande quantidade de dados. Já a versão em escala permite verificar como as ferramentas de Big Data trabalham com volumes maiores.

## 4. Ferramentas de Big Data

### Streaming (estágio stream)

Para o estágio `stream`, vou utilizar o Spark Structured Streaming, que faz parte do PySpark. Ele consegue receber dados tanto do Kafka quanto de arquivos que chegam a uma pasta, permitindo processar os eventos aos poucos e atualizar os resultados. Não vou utilizar o Kafka porque ele exigiria um servidor separado rodando junto com o container, enquanto a correção executa apenas o `./run.sh` dentro da imagem.

### NoSQL (estágio nosql)

Para o estágio `nosql`, vou utilizar o modelo de documentos, pois ele combina com o arquivo `products.json`, que possui informações como `product_id`, `category`, `brand`, `price` e `title`. A ideia é organizar os produtos em uma coleção de documentos e fazer uma agregação por categoria, seguindo a lógica do MongoDB com o operador `$group`, para contar quantos produtos existem em cada categoria.

Considerei também o modelo chave-valor, mas ele não seria tão adequado porque trabalha com valores que não são facilmente consultados por dentro. Para encontrar as categorias, seria necessário ler os valores um por um. Outra opção seria utilizar o MongoDB, mas isso exigiria um servidor separado. Por isso, vou buscar uma forma de representar a coleção e a agregação dentro do próprio projeto, sem depender de outro serviço.

### MapReduce (estágio wordcount)

Para o estágio `wordcount`, vou implementar as três etapas do MapReduce em Python: **Map**, **Shuffle/Sort** e **Reduce**.

Com os títulos `Mouse Gamer` e `Teclado Gamer`, as etapas terão as seguintes saídas:

- **Map:** gera os pares `(Mouse, 1)`, `(Gamer, 1)`, `(Teclado, 1)` e `(Gamer, 1)`.
- **Shuffle/Sort:** agrupa as palavras iguais: `Mouse → [1]`, `Gamer → [1, 1]` e `Teclado → [1]`.
- **Reduce:** soma as ocorrências: `Mouse = 1`, `Gamer = 2` e `Teclado = 1`.

Considerei utilizar o Hadoop e também o Hadoop Streaming, que permite executar scripts Python dentro do Hadoop. Porém, essas opções exigiriam baixar e instalar os próprios programas do Hadoop, além de configurar e iniciar serviços como o HDFS e o gerenciador de tarefas antes da execução. Por isso, escolhi Python puro, que permite executar o estágio dentro do próprio container Docker, sem precisar de um ambiente Hadoop separado.

Como limitação, essa implementação executa todas as etapas em uma única máquina. Portanto, ela simula o funcionamento do paradigma MapReduce, mas não realiza processamento distribuído de verdade.

### Outras ferramentas utilizadas

- **Spark RDD:** utilizado no estágio `rdd` para realizar transformações e operações sobre os dados, demonstrando o processamento distribuído por meio da API RDD do Spark.
- **Spark SQL:** utilizado no estágio `sql` para consultar e agrupar os dados estruturados, permitindo calcular resultados como a receita por categoria.
- **scikit-learn:** utilizado no estágio `ml` para treinar e avaliar o modelo de classificação responsável pela previsão de conversões.
- **Docker:** utilizado para criar um ambiente padronizado com Python, Java e as dependências do projeto, permitindo executar os estágios localmente sem depender da instalação dessas ferramentas no sistema.
- **FastAPI:** utilizado para criar uma API HTTP que disponibiliza os resultados já processados por meio de endpoints de consulta.
- **Terraform:** utilizado para definir e provisionar os recursos da infraestrutura AWS por meio de arquivos de configuração, permitindo reproduzir a estrutura da nuvem.
- **Amazon S3:** utilizado para armazenar os dados nas camadas raw, silver e gold, além dos registros inválidos encaminhados para a quarentena.
- **AWS Glue:** utilizado para executar o processo ETL na nuvem, realizando leitura, validação, transformação e gravação dos dados nas camadas do projeto.
- **Amazon Athena:** utilizado para executar consultas SQL diretamente sobre os arquivos armazenados no S3, permitindo analisar os resultados produzidos pelo Glue.

## 5. Arquitetura

![Arquitetura do pipeline](img/arquitetura.png)

### Decisões da Arquitetura

**Por que o desenho tem 3 blocos (origem, local e nuvem)?**

A divisão em três blocos separa quem cria os dados de onde eles são processados. O bloco de **origem** (`gerar_dados.py`) gera tanto a amostra pequena quanto o dataset em escala com `seed=42`. O bloco **local** executa os 11 estágios da Parte A para demonstrar diferentes ferramentas de Big Data em uma máquina isolada, enquanto o bloco de **nuvem** (Parte B) pega o volume em escala e executa apenas o pipeline ETL em camadas (`raw → silver → gold`), gerando a receita por categoria (mesma regra de negócio do estágio `sql`) e a segunda tabela analítica na camada `gold`.

**Por que tudo da Parte A roda dentro do Docker?**

Ferramentas como o PySpark dependem de versões específicas do Java (JDK 17) e do Python (3.10) para funcionar sem erros de configuração. Colocar toda a Parte A dentro de um único container Docker garante que o ambiente seja idêntico em qualquer computador e permite que todos os estágios rodem offline, sem precisar instalar programas extras ou depender de acesso à internet durante a correção.

**Por que a API lê arquivos prontos em vez de processar os dados?**

A API atua apenas como camada de consulta (somente leitura, sem gravar ou alterar nenhum arquivo) e carrega os 4 artefatos consolidados (`revenue_by_category.csv`, `top_categories.csv`, `dashboard_dataset.csv` e `pipeline_summary.json`) em memória uma única vez, durante a inicialização do servidor. Se ela tivesse que rodar consultas Spark ou treinar modelos a cada requisição HTTP, cada chamada demoraria segundos e consumiria muita memória; lendo os dados já prontos da RAM, o FastAPI responde em poucos milissegundos.

**Por que existe um Glue Job local além do da nuvem?**

Primeiro, porque a execução local do script do Glue com um volume pequeno é um requisito obrigatório da Parte B (valendo 20% da nota dessa etapa). Segundo, por uma questão prática de tempo e custo: a sessão do AWS Learner Lab dura cerca de 4 horas e cada execução do Glue na nuvem leva alguns minutos para iniciar, então validar as regras de transformação localmente evita desperdício de créditos e de tempo de sessão com erros de código.

**Por que os dados na AWS passam por raw → silver → gold, e para que serve a quarentena?**

Organizar o S3 nas camadas `raw`, `silver` e `gold` separa os dados por maturidade: `raw` guarda os dados brutos sem alterações, `silver` armazena os registros limpos e tipados, e `gold` entrega as tabelas agregadas prontas para consulta no Athena. Já a pasta `quarentena/` isola os registros inválidos encontrados durante a limpeza junto com o **motivo da rejeição**, permitindo auditar falhas e conferir a integridade do volume processado (`raw = silver + quarentena`) para garantir que nenhum dado desapareça silenciosamente.

## 6. Riscos

| # | Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|---|
| R1 | Custo inesperado na AWS durante o processamento em escala no Glue e nas consultas do Athena | Alto | Média | Utilizar o mínimo de DPUs necessário no Glue Job, acompanhar os dados lidos pelo Athena, configurar AWS Budgets com alerta e executar `terraform destroy` ao terminar. O volume de 5 milhões foi inicialmente planejado, mas a execução em escala documentada foi realizada com 1 milhão de eventos. |
| R2 | Diferença de comportamento entre o Glue local e o da nuvem | Médio | Média | Validar o ETL primeiro no Docker com dados pequenos e dados sujos, verificando as regras de validação e a quarentena. Utilizar funções compatíveis com as versões do Spark nos dois ambientes e confirmar o funcionamento na execução real do Glue 4.0, que concluiu com status `SUCCEEDED` ao processar 1 milhão de eventos. |
| R3 | Dados inválidos entrando nas camadas `silver/` e `gold/` | Alto | Média | Regras de validação no ETL, com os registros rejeitados indo para `quarentena/`, e conferência de contagens (raw = silver + quarentena). |
| R4 | Falha num estágio interromper o pipeline local | Médio | Baixa | O `pipeline.py` verifica o código de retorno de cada `subprocess` e para com uma mensagem clara. O `pytest` cobre NoSQL e API. |
| R5 | Falta de memória no container com Spark | Médio | Média | Ajustar `spark.driver.memory`, usar a amostra localmente e deixar o volume grande só para a AWS. |
| R6 | Credenciais AWS expostas no repositório | Alto | Baixa | Usar `aws configure` ou variáveis de ambiente, manter `.gitignore` para `*.tfstate`, `.env` e `.aws/`, e nunca versionar chaves. |
| R7 | Resultados diferentes entre execuções | Baixo | Baixa | Seed fixa (42) no `gerar_dados.py` e no modelo de ML. |
| R8 | Estado do Terraform perdido ou corrompido | Médio | Baixa | Backend remoto no S3 ou cópia de segurança do `terraform.tfstate`. |

## 7. Cronograma

| Etapa | Atividades | Entregável | Duração |
|---|---|---|---|
| 1. Preparação | Dockerfile (Python 3.10 + JDK 17), estrutura do repositório, `gerar_dados.py` | Container funcionando e dados de amostra | 1 dia |
| 2. Estágios de processamento | `wordcount`, `stream`, `rdd`, `nosql`, `sql`, `ml`, `nlp` | Saídas CSV/JSON de cada estágio | 3 dias |
| 3. DW e visualização | `dw.py`, `viz.py`, `pipeline_summary.json` | Top 5 categorias e dataset do dashboard | 1 dia |
| 4. API e testes | `api.py` (FastAPI), `pytest`, `pipeline.py` + `run.sh` | Pipeline completo rodando com `./run.sh` | 1 dia |
| 5. Infra na AWS | Terraform: S3 (raw/silver/gold/quarentena), Glue Job, Crawler, Data Catalog | `terraform apply` sem erros | 1 dia |
| 6. ETL em escala | Glue Job local com a amostra, depois na nuvem com 5M de eventos, e consultas no Athena | Camadas `silver/` e `gold/` populadas e consultas validadas | 2 dias |
| 7. Documentação e entrega | README, diagrama, evidências (prints, métricas), `terraform destroy` | Repositório final entregue | 1 dia |

**Total estimado:** cerca de 10 dias úteis.

## 8. O que mudou em relação ao planejado

Durante o desenvolvimento, algumas decisões precisaram ser ajustadas em relação ao planejamento inicial. As mudanças ocorreram por limitações do ambiente, restrições do AWS Learner Lab e necessidades identificadas durante os testes.

- **Volume de dados:** o planejamento inicial previa o processamento de 5 milhões de eventos na AWS. Entretanto, as tentativas de trabalhar com esse volume provocaram travamentos no WSL e no notebook, devido às limitações de memória do ambiente. Por isso, a execução em escala documentada foi realizada com 1 milhão de eventos, cujo arquivo `events.jsonl` ocupa aproximadamente 124 MiB. Os resultados e tempos registrados na AWS correspondem a esse volume, e não aos 5 milhões inicialmente previstos.

- **Provisionamento do bucket S3:** inicialmente, foi considerado o recurso `aws_s3_bucket` do provider AWS tradicional. Porém, sua utilização foi bloqueada por uma SCP (Service Control Policy) do AWS Learner Lab. Como alternativa, foi utilizado o recurso `awscc_s3_bucket`, do provider AWSCC, que cria o bucket por meio da AWS Cloud Control API, não bloqueada pela restrição encontrada no ambiente.

- **Comparação entre JSON e Parquet:** além do processamento ETL planejado, foram realizadas consultas no Athena para comparar os formatos JSON e Parquet. No teste registrado, a consulta sobre JSON leu aproximadamente 124,03 MB e levou 1,324 segundo, enquanto a consulta sobre Parquet leu aproximadamente 175,97 KB e levou 838 milissegundos. Para realizar essa comparação, também foi necessário criar tabelas no banco `default` do Athena para consultar os arquivos nos dois formatos. O resultado mostrou uma redução expressiva no volume de dados lidos com Parquet.

- **Teste com dados inválidos:** durante a implementação, os testes foram ampliados para incluir registros com valores incorretos. Isso permitiu verificar as regras de validação da camada Silver, o encaminhamento dos registros rejeitados para a quarentena e a preservação do motivo da rejeição. Dessa forma, foi possível conferir a regra de integridade entre os registros brutos, válidos e rejeitados.

- **Diagrama de arquitetura:** o arquivo-fonte `docs/img/arquitetura.mmd` foi atualizado para refletir a arquitetura implementada, incluindo os endpoints da API, as camadas de dados e o volume de 1 milhão de eventos. A imagem `docs/img/arquitetura.png` foi exportada novamente após a atualização da fonte, substituindo a versão anterior.

Essas mudanças mostram que o planejamento serviu como referência durante o desenvolvimento, mas precisou ser adaptado conforme as condições encontradas. As alterações foram registradas para manter a documentação coerente com a implementação e com as evidências obtidas.