# Nuvem (AWS Learner Lab)

## 1. Reprodução

Passos que segui para executar o projeto na AWS, na região `us-east-1`. Os comandos partem da raiz do repositório, exceto quando indicado.

### 1.1. Preparar o ambiente e configurar as credenciais

Primeiro, configurei as credenciais temporárias copiadas do painel **AWS Details** do Learner Lab em `~/.aws/credentials`.

Na raiz do repositório, construí a imagem Docker e conferi a identidade da sessão AWS:

```bash
docker build -t prova-bd .
aws sts get-caller-identity
```

### 1.2. Gerar dados pequenos e testar localmente

Gerei um conjunto pequeno, com 10 mil registros, usando a semente 42:

```bash
docker run --rm -v "$PWD":/app -w /app prova-bd \
  python3 gerar_dados.py --modo escala --seed 42 --volume 10000 --saida aws-lab/data/pequeno
```

Depois, executei o ETL localmente, sem acesso à rede, para testar o processamento:

```bash
docker run --rm --network none -v "$PWD":/app -w /app prova-bd \
  python3 aws-lab/job/etl_mercadofacil.py \
  --input aws-lab/data/pequeno \
  --silver aws-lab/data/saida/silver \
  --gold aws-lab/data/saida/gold \
  --quarentena aws-lab/data/saida/quarentena
```

### 1.3. Criar a infraestrutura com Terraform

Entrei na pasta `aws-lab/infra`, inicializei o Terraform e verifiquei a formatação e a validade da configuração:

```bash
cd aws-lab/infra
terraform init
terraform fmt -check
terraform validate
```

Copiei o arquivo de exemplo e preenchi as variáveis `bucket_name` e `lab_role_arn` no arquivo `terraform.tfvars`:

```bash
cp terraform.tfvars.example terraform.tfvars
```

Depois, conferi o plano e apliquei a infraestrutura. A confirmação foi feita digitando `yes`:

```bash
terraform plan
date && terraform apply
```

### 1.4. Recuperar os nomes dos recursos

Ainda na pasta `aws-lab/infra`, recuperei os nomes do bucket e do Glue Job pelos outputs do Terraform:

```bash
BUCKET=$(terraform output -raw bucket_name)
JOB=$(terraform output -raw glue_job_name)
```

### 1.5. Executar o processamento com dados pequenos

Enviei os dados pequenos para a pasta `raw/` do bucket:

```bash
aws s3 cp ../data/pequeno/ s3://$BUCKET/raw/ --recursive
```

Iniciei o Glue Job e consultei o resultado da execução:

```bash
aws glue start-job-run --job-name $JOB

aws glue get-job-runs --job-name $JOB --max-items 1 \
  --query 'JobRuns[0].[JobRunState,ExecutionTime,ErrorMessage]' --output text
```

A execução terminou com o status `SUCCEEDED` e levou aproximadamente 106 segundos.

### 1.6. Gerar e enviar os dados em escala

Voltei à raiz do repositório e gerei 1 milhão de eventos, usando a semente 42:

```bash
cd ../..

docker run --rm -v "$PWD":/app -w /app prova-bd \
  python3 gerar_dados.py --modo escala --seed 42 --volume 1000000 \
  --saida aws-lab/data/escala --formatos events.jsonl products.json
```

Depois, voltei à pasta `aws-lab/infra`, removi os arquivos da execução pequena no caminho `raw/` e enviei os dados em escala:

```bash
cd aws-lab/infra

aws s3 rm s3://$BUCKET/raw/ --recursive
aws s3 cp ../data/escala/ s3://$BUCKET/raw/ --recursive
```

Conferi os arquivos enviados e o espaço ocupado:

```bash
date && aws s3 ls s3://$BUCKET/raw/ --recursive --human-readable --summarize
```

O dataset em escala ocupou aproximadamente 130,7 MiB: 124,0 MiB de `events.jsonl` e 6,7 MiB de `products.json`.

[Ver evidência do dataset em escala no S3](evidencias/aws_03_s3_dataset_escala.png).

### 1.7. Executar o Glue Job em escala e o Crawler

Iniciei novamente o Glue Job para processar os dados em escala:

```bash
aws glue start-job-run --job-name $JOB
```

Acompanhei a execução e confirmei o resultado:

```bash
date && aws glue get-job-runs --job-name $JOB --max-items 1 \
  --query 'JobRuns[0].[JobName,JobRunState,StartedOn,CompletedOn,ExecutionTime]' \
  --output table
```

O processamento levou aproximadamente 135 segundos e terminou com o status `SUCCEEDED`.

[Ver evidência da execução do Glue Job](evidencias/aws_04_glue_job_succeeded.png).

Em seguida, iniciei o Glue Crawler:

```bash
aws glue start-crawler --name $(terraform output -raw glue_crawler_name)
```

Acompanhei o estado do Crawler:

```bash
aws glue get-crawler --name $(terraform output -raw glue_crawler_name) \
  --query 'Crawler.[State,LastCrawl.Status]' --output text
```

Por fim, conferi as tabelas registradas no banco de dados:

```bash
aws glue get-tables --database-name $(terraform output -raw glue_database_name) \
  --query 'TableList[].Name' --output text
```

### 1.8. Consultar os dados no Athena

No console do Athena, configurei o local dos resultados das consultas para:

`s3://<NOME_DO_BUCKET>/athena-results/`

Utilizei o banco de dados `mercadofacil_db` e executei a consulta abaixo na tabela Gold `funil_conversao_categoria`:

```sql
SELECT category, taxa_conversao
FROM funil_conversao_categoria
ORDER BY taxa_conversao DESC;
```

Essa foi a consulta executada e registrada na evidência. O tempo medido foi de 447 ms, com leitura informada de 0,15 KB.

[Ver evidência da consulta Gold no Athena](evidencias/aws_05_athena_gold.png).

### 1.9. Comparar JSON e Parquet

Para realizar a comparação, copiei o arquivo de eventos da pasta Raw para uma pasta separada no próprio S3:

```bash
aws s3 cp s3://$BUCKET/raw/events.jsonl s3://$BUCKET/comparacao/events_json/
```

A cópia foi concluída com sucesso. O terminal confirmou a transferência e, em seguida, o comando `aws s3 ls` mostrou o arquivo `events.jsonl`, com 124,0 MiB, no destino `comparacao/events_json/`.

No Athena, utilizando o banco de dados `default`, executei os comandos abaixo.

**1. Criar a tabela externa sobre o JSON:**

```sql
CREATE EXTERNAL TABLE events_json (
  event_id string,
  user_id string,
  product_id string,
  event_type string,
  price string,
  ts string
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://<NOME_DO_BUCKET>/comparacao/events_json/';
```

**2. Medir a consulta no JSON:**

```sql
SELECT event_type, COUNT(*) AS total
FROM events_json
GROUP BY event_type;
```

**3. Converter os dados para Parquet:**

```sql
CREATE TABLE events_parquet
WITH (
  format = 'PARQUET',
  external_location = 's3://<NOME_DO_BUCKET>/comparacao/events_parquet/'
) AS
SELECT * FROM events_json;
```

**4. Executar a mesma consulta no Parquet:**

```sql
SELECT event_type, COUNT(*) AS total
FROM events_parquet
GROUP BY event_type;
```

**5. Remover as tabelas utilizadas na comparação:**

```sql
DROP TABLE events_json;
DROP TABLE events_parquet;
```

As tabelas da comparação foram criadas no banco `default` do Athena. Por isso, foram removidas com `DROP TABLE` antes do `terraform destroy`. O banco `mercadofacil_db` era gerenciado pelo Terraform.

As evidências da comparação estão disponíveis em:

- [Resultado da consulta JSON](evidencias/aws_extra_organizacao_json.png).
- [Resultado da consulta Parquet](evidencias/aws_extra_organizacao_parquet.png).

### 1.10. Apagar a infraestrutura

Ao terminar, permaneci na pasta `aws-lab/infra` e executei a destruição da infraestrutura. A confirmação foi feita digitando `yes`:

```bash
date && terraform destroy
```

Depois, conferi se ainda havia algum bucket com o nome do projeto:

```bash
aws s3 ls | grep mercadofacil || echo "nenhum bucket mercadofacil"
```

O Terraform também utilizou um `null_resource` com `local-exec` para executar `aws s3 rm` e remover os objetos do S3 antes da exclusão do bucket.

---

## 2. Custo e dimensionamento

### Configuração escolhida

- **AWS Glue:** Foram utilizados 2 workers `G.1X`, totalizando 2 DPUs. Essa configuração processou o dataset de escala, com aproximadamente 130,7 MiB e 1 milhão de eventos, em 135 segundos.
- **Tipo de worker:** Cada worker `G.1X` oferece 4 vCPUs e 16 GB de memória. O tipo `G.2X` oferece 8 vCPUs e 32 GB de memória, além de mais armazenamento local. Escolhi `G.1X` porque foi suficiente para o processamento realizado, sem necessidade demonstrada de utilizar workers maiores.
- **Amazon S3:** Armazena os arquivos das camadas Raw, Silver e Gold.
- **Amazon Athena:** Permite consultar os dados armazenados no S3 sem precisar manter um servidor de banco de dados ligado.
- **AWS Glue Data Catalog:** Armazena os metadados das tabelas utilizadas nas consultas.

A configuração de workers está registrada no [arquivo Terraform](infra/main.tf).

### Estimativa de custo da execução realizada

Preços de referência consultados em 07/12/2026, na região `us-east-1`.

| Serviço | Preço de referência | Uso considerado | Custo estimado |
|---|---|---|---:|
| AWS Glue ETL | US$ 0,44 por DPU-hora | 2 DPUs por 135 segundos | US$ 0,033 |
| AWS Glue Crawler | US$ 0,44 por DPU-hora | Hipótese de 2 DPUs por 10 minutos | US$ 0,147 |
| Amazon S3 | US$ 0,023 por GB-mês | Cerca de 0,25 GB por 1 dia | Menos de US$ 0,001 |
| Amazon Athena | US$ 5 por TB lido | Consulta na Gold, mínimo de 10 MB | US$ 0,00005 |
| Glue Data Catalog | Franquia gratuita | Dentro do limite gratuito considerado | US$ 0,00 |
| **Total aproximado** | | **1 execução completa** | **US$ 0,18** |

Os valores são estimativas, não uma cobrança real. O Crawler possui cobrança mínima de 10 minutos por execução. A quantidade de 2 DPUs utilizada nessa estimativa é uma hipótese de cálculo. O Athena considera o mínimo faturável de 10 MB por consulta.

### Estimativa de processamento em maior escala

O dataset utilizado no teste em escala teve aproximadamente **130,7 MiB**, sendo 124,0 MiB de `events.jsonl` e 6,7 MiB de `products.json`.

O Glue concluiu o processamento em 135 segundos, utilizando 2 DPUs.

Para estimar o processamento de um volume maior, foi utilizada uma extrapolação linear, considerando 1 TiB = 1.048.576 MiB.

**Passo 1. Converter 1 TiB para MiB**

1.024 × 1.024 = **1.048.576 MiB**

**Passo 2. Calcular quantas vezes o volume é maior**

1.048.576 ÷ 130,7 = **8.022,77 vezes**

**Passo 3. Extrapolar o tempo**

135 × 8.022,77 = aproximadamente 1.083.074 segundos.

1.083.074 ÷ 3.600 = **300,85 horas por TiB**.

**Passo 4. Calcular o consumo e o custo**

- DPUs utilizadas: 2.
- Tempo estimado: 300,85 horas.
- Consumo: 2 × 300,85 = **601,70 DPU-horas**.
- Preço: US$ 0,44 por DPU-hora.
- Custo estimado: 601,70 × 0,44 = **US$ 264,75 por TiB**.

Considerando que as quatro bases de entrada tenham 1 TiB cada, o Raw armazenará 4 TiB. Entretanto, o job desenvolvido lê as bases `events` e `products`. Considerando 1 TiB para cada uma, o volume de entrada processado pelo Glue será de aproximadamente 2 TiB.

| Item | Estimativa para 2 TiB |
|---|---:|
| Volume processado pelo Glue | 2 TiB |
| Tempo de processamento | 601,70 horas |
| Consumo com 2 DPUs | 1.203,40 DPU-horas |
| Custo estimado | **US$ 529,50 por execução** |

Essa estimativa é matemática e linear. Não representa uma previsão garantida de execução em produção.

### Comparação entre quantidade de workers

Considerando paralelismo ideal, o aumento de DPUs reduz o tempo de execução, mas mantém o consumo total de DPU-horas:

| DPUs | Tempo estimado para 2 TiB | DPU-horas | Custo |
|---:|---:|---:|---:|
| 2 | 601,70 h | 1.203,40 | US$ 529,50 |
| 10 | 120,34 h | 1.203,40 | US$ 529,50 |
| 20 | 60,17 h | 1.203,40 | US$ 529,50 |

Na prática, o paralelismo não é perfeito. Portanto, o tempo e o custo podem variar. A quantidade de workers deve ser escolhida considerando o prazo de processamento e os recursos necessários.

### Comparação de leitura no Athena

Os testes realizados mostraram a diferença entre os formatos JSON e Parquet:

| Formato | Dados lidos | Tempo medido | Evidência |
|---|---:|---:|---|
| JSON | 124,03 MB | 1,324 s | [Evidência JSON](evidencias/aws_extra_organizacao_json.png) |
| Parquet | 175,97 KB | 838 ms | [Evidência Parquet](evidencias/aws_extra_organizacao_parquet.png) |
| Gold | 0,15 KB | 447 ms | [Evidência Gold](evidencias/aws_05_athena_gold.png) |

A leitura em Parquet foi aproximadamente **722 vezes menor** que a leitura em JSON. Isso demonstra a vantagem do formato colunar para reduzir a quantidade de dados examinados pelo Athena.

Considerando o preço de US$ 5 por TB lido e o mínimo faturável de 10 MB por consulta:

- JSON: aproximadamente **US$ 0,00062 por consulta**, considerando os 124,03 MB lidos.
- Parquet: aproximadamente **US$ 0,00005 por consulta**, considerando o mínimo faturável de 10 MB.
- Gold: aproximadamente **US$ 0,00005 por consulta**, também considerando o mínimo faturável de 10 MB.

**Simulação para consultas em 1 TB:**

| Formato | Volume examinado | Custo estimado por consulta |
|---|---:|---:|
| JSON | 1 TB | US$ 5,00 |
| Parquet | 1 TB ÷ 722 | US$ 0,00693 |

Essa simulação considera a mesma redução de leitura observada no teste. O resultado real depende das colunas e dos dados examinados por cada consulta.

### Estimativa de armazenamento para 4 TiB

Considerando 4 TiB armazenados no Amazon S3 Standard durante um mês:

| Item | Cálculo | Custo estimado |
|---|---|---:|
| Armazenamento S3 | 4.096 GB × US$ 0,023 | **US$ 94,21 por mês** |

Esse valor considera apenas os 4 TiB da camada Raw. O armazenamento total será maior após a geração dos arquivos Silver e Gold. Não estão incluídos custos de requisições, transferência de dados e outros serviços.

### Premissas para a estimativa mensal

Para calcular um cenário mensal, foram adotadas as seguintes premissas ilustrativas:

- **Frequência:** 30 execuções completas do pipeline por mês, equivalente a uma execução por dia.
- **Retenção:** 30 dias para os dados Raw.
- **Armazenamento:** 4 TiB de Raw durante o mês. A simulação considera a atualização do mesmo conjunto de dados, e não a acumulação de 4 TiB novos a cada execução.
- **Consultas:** 100 consultas por mês no Athena.
- **Volume lido:** cada consulta examina 1 TB em JSON ou o volume equivalente em Parquet, considerando a redução de 722 vezes.
- **Glue Crawler:** uma execução por pipeline, com a hipótese de 2 DPUs durante o mínimo de 10 minutos.

### Estimativa mensal consolidada

| Componente | Cálculo | Custo mensal |
|---|---|---:|
| S3 | 4.096 GB × US$ 0,023 | US$ 94,21 |
| Glue ETL | US$ 529,50 × 30 execuções | US$ 15.885,00 |
| Glue Crawler | US$ 0,147 × 30 execuções | US$ 4,41 |
| Glue Data Catalog | Dentro da franquia gratuita considerada | US$ 0,00 |
| Athena em JSON | US$ 5,00 × 100 consultas | US$ 500,00 |
| Athena em Parquet | US$ 0,00693 × 100 consultas | US$ 0,69 |

| Cenário | Custo mensal estimado |
|---|---:|
| Consultas em JSON | **US$ 16.483,62** |
| Consultas em Parquet | **US$ 15.984,31** |

Os totais são simulações baseadas nas premissas descritas. Não incluem o armazenamento adicional de Silver e Gold, requisições S3, transferência de dados ou cobranças do catálogo acima da franquia gratuita.

### Componentes que mais influenciam o custo

O **AWS Glue ETL é o componente que mais influencia o custo** nessa simulação. As 30 execuções mensais representam US$ 15.885,00, enquanto o armazenamento de 4 TiB no S3 representa US$ 94,21 por mês.

O Athena também pode representar um custo relevante quando as consultas examinam grandes volumes em JSON. O uso de Parquet reduz bastante esse valor.

Para reduzir os custos, algumas medidas seriam:

- Processar apenas os dados novos ou alterados, evitando reler todo o dataset.
- Utilizar Parquet e particionamento para reduzir a leitura no Athena.
- Ajustar a quantidade de workers conforme o prazo e a necessidade de processamento.
- Definir uma política de retenção para os dados Raw e avaliar classes de armazenamento adequadas.

### Limitações e considerações

O teste pequeno, com 10 mil eventos, levou 106 segundos. O teste em escala, com 1 milhão de eventos, levou 135 segundos. Apesar de o volume de eventos ter aumentado 100 vezes, o tempo aumentou apenas 29 segundos. Isso indica que o tempo de inicialização do Glue representa uma parte importante do tempo total observado.

Por esse motivo, a extrapolação linear deve ser interpretada como uma simulação aproximada, e não como uma previsão garantida. O tempo faturável do Glue também pode ser diferente do tempo total observado, pois a cobrança considera o tempo faturável do serviço.

O uso de Parquet reduz a quantidade de dados lidos pelo Athena. No Glue, o processamento incremental e a seleção dos dados necessários podem evitar a releitura de todo o dataset, reduzindo o custo em execuções recorrentes.

**Fontes:** [AWS Glue](https://aws.amazon.com/glue/pricing/), [Amazon Athena](https://aws.amazon.com/athena/pricing/) e [Amazon S3](https://aws.amazon.com/s3/pricing/).

---

## 3. Organização física dos dados

Comparei JSON e Parquet usando a mesma consulta no Athena e os mesmos dados de eventos.

| Formato | Tempo | Dados lidos |
|---|---:|---:|
| JSON (`events_json`) | 1,324 s | 124,03 MB |
| Parquet (`events_parquet`) | 838 ms | 175,97 KB |

### Por que os resultados foram diferentes?

1. **JSON:** Guarda os campos juntos em cada registro. Por isso, o Athena precisou ler 124,03 MB, mesmo consultando apenas o tipo do evento.
2. **Parquet:** Organiza os dados por coluna. Assim, o Athena conseguiu ler somente a coluna `event_type`, reduzindo a leitura para 175,97 KB.
3. **Compressão:** A coluna `event_type` possui apenas três valores diferentes: `view`, `add_to_cart` e `purchase`. Como esses valores se repetem, o Parquet pode aproveitar técnicas de codificação e compressão para reduzir o espaço ocupado.
4. **Custo:** Como o Athena cobra pelo volume de dados lidos, o Parquet ajuda a reduzir o custo das consultas. Nesse teste, a quantidade de dados lidos foi aproximadamente 722 vezes menor que no JSON.

Evidências: [JSON](evidencias/aws_extra_organizacao_json.png) e [Parquet](evidencias/aws_extra_organizacao_parquet.png).

---

## 4. IAM de menor privilégio

Em um ambiente de produção, cada serviço deve receber somente as permissões necessárias para executar sua função.

### Glue Job

O Glue Job precisa das seguintes permissões:

- **Ler os dados Raw:** `s3:GetObject` nos objetos do prefixo `raw/*`.
- **Ler o script do ETL:** `s3:GetObject` no objeto `scripts/etl_mercadofacil.py`.
- **Gravar os resultados:** `s3:PutObject` e `s3:DeleteObject` nos prefixos `silver/*`, `gold/*` e `quarentena/*`. O job utiliza `mode("overwrite")`, por isso precisa apagar os arquivos antigos e temporários antes de gravar os novos.
- **Listar os arquivos necessários:** `s3:ListBucket` no bucket, limitado aos prefixos utilizados pelo job, como `raw/*` e `scripts/*`.
- **Gravar logs:** no CloudWatch Logs, `logs:CreateLogGroup`, `logs:CreateLogStream` e `logs:PutLogEvents`, para criar grupos e streams de log e registrar a execução do job.

As permissões de listagem devem ser limitadas ao bucket e aos prefixos necessários. As permissões de leitura e escrita devem ser aplicadas aos objetos correspondentes.

### Glue Crawler

O Crawler precisa:

- **Ler os arquivos Gold:** `s3:GetObject` nos objetos do prefixo `gold/*`.
- **Listar os arquivos Gold:** `s3:ListBucket`, limitado ao prefixo `gold/*`.
- **Atualizar o catálogo:** permissões como `glue:GetDatabase`, `glue:GetTable`, `glue:GetTables`, `glue:CreateTable` e `glue:UpdateTable`, limitadas ao banco `mercadofacil_db` e às tabelas desse banco.
- **Gravar logs:** no CloudWatch Logs, `logs:CreateLogGroup`, `logs:CreateLogStream` e `logs:PutLogEvents`, para registrar as execuções do crawler.

As permissões de catálogo devem permitir a criação e atualização das tabelas necessárias, sem conceder acesso administrativo a outros bancos de dados.

### Athena

O Athena precisa:

- Executar consultas e consultar seus resultados, com permissões como `athena:StartQueryExecution`, `athena:GetQueryExecution` e `athena:GetQueryResults`.
- Consultar os metadados das tabelas no Glue Data Catalog.
- Ler os arquivos de dados no S3.
- Gravar os resultados das consultas no prefixo `athena-results/*`.

No AWS Academy Learner Lab, não era permitido criar ou alterar roles e políticas IAM. Por isso, utilizei a role já fornecida pelo laboratório, chamada `LabRole`, por meio da variável `lab_role_arn`.

As permissões descritas acima representam uma proposta de menor privilégio para um ambiente de produção. Não configurei políticas personalizadas no laboratório.

---

## 5. Limitações do Learner Lab

Durante o projeto, precisei adaptar algumas partes para funcionar dentro das limitações do laboratório e do ambiente local.

1. **IAM:** O Learner Lab não permitia criar ou alterar roles e políticas IAM. Por isso, utilizei a role `LabRole` já fornecida pelo laboratório.
2. **Criação do bucket:** O recurso `aws_s3_bucket`, do provider AWS, era bloqueado por uma política de controle de serviço (SCP) do Learner Lab. Como alternativa, utilizei `awscc_s3_bucket`, do provider AWS Cloud Control, que cria o bucket por meio da Cloud Control API, permitida no ambiente.
3. **Volume de dados:** O gerador utiliza 5 milhões de registros como volume padrão. Esse volume travou o WSL e o notebook durante os testes. Por isso, defini explicitamente `--volume 1000000`, reduzindo o conjunto para 1 milhão de eventos.
4. **Configuração do bucket:** No segundo dia, ao executar `terraform plan`, o Terraform indicou que o bucket precisaria ser recriado por causa da configuração de `object_lock_enabled`. Não executei outro `terraform apply`, para evitar a recriação do bucket e possíveis impactos nos dados e recursos existentes.
5. **Relógio do WSL:** O relógio do WSL estava atrasado em relação ao horário correto. Ajustei a data e a hora com `date -s` para que os horários registrados nos prints e nas evidências correspondessem ao momento das execuções.
6. **Limpeza do S3:** O Terraform não consegue excluir um bucket que ainda contém objetos. Para resolver isso, utilizei um `null_resource` com `local-exec`, que executa `aws s3 rm` durante o `terraform destroy` para remover os objetos antes da exclusão do bucket.
7. **Região:** Todos os recursos foram criados na região `us-east-1`, conforme a configuração do projeto e do Learner Lab.