# Registro de Uso de IA

Este documento registra, em ordem cronológica, como as ferramentas de inteligência artificial foram utilizadas durante o desenvolvimento deste projeto.

Os códigos dos estágios e do job ETL foram desenvolvidos por mim. **Não utilizei códigos gerados pelo Google Gemini.** Usei o Gemini apenas para pesquisas e esclarecimento de dúvidas. O Claude foi utilizado como apoio para explicações, revisões e identificação de problemas. As sugestões recebidas foram analisadas e conferidas com o enunciado e os testes do projeto.

---

## Sessão 0 — Exercício preparatório no celular

**Data:** Anterior a 2026-12-06 (data exata não registrada).

### 0. Estudo dos estágios no Termux

- **Ferramenta e modelo:** Claude Code, utilizado pelo Termux no celular. Modelo não registrado.
- **Etapa da prova:** Parte A, como exercício de preparação para os estágios e o `run.sh`.
- **Pergunta (literal):** Prompts originais não exportados.
- **Resumo da resposta:** Fiz no celular, no Termux com o Claude Code, um exercício de estudo com os códigos dos estágios. Eu desenvolvi os códigos e utilizei o Claude Code para receber explicações, exemplos e revisões. Depois, reuni o material no arquivo `codigos_separados_pipeline.pdf`.
- **Aproveitei / descartei e por quê:** Em 06/12/2026, utilizei o PDF como referência para desenvolver os estágios do projeto oficial no notebook. Durante as revisões, corrigi problemas como o uso de `.lower()` no WordCount, a conversão de `review_id` para inteiro no NLP, a falta de `lineterminator` nos CSVs, o `main` sem parênteses no `api.py` e a dependência do FastAPI no `requirements.txt`.
- **Como validei:** Executei os estágios no Docker sem acesso à rede, rodei os testes com `pytest` e verifiquei a API com `curl`.
- **Registro:** `codigos_separados_pipeline.pdf`. Histórico do Termux não exportado.

---

## Sessão 1 — Configuração de Docker e organização do projeto

**Data:** Não registrada.

### 1. Levantamento de pendências ("o que falta fazer")

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Organização inicial do projeto.
- **Pergunta (literal):** Solicitação para analisar o estado atual do projeto e identificar o que ainda precisava ser feito. Prompt original não recuperado.
- **Resumo da resposta:** O Claude analisou a estrutura do repositório e organizou uma lista com as tarefas pendentes e os próximos passos.
- **Aproveitei / descartei e por quê:** Aproveitei a organização das tarefas e revisei a lista para decidir a ordem de execução.
- **Como validei:** Conferi as pendências com os arquivos existentes e com as exigências do enunciado.
- **Registro:** Histórico da conversa com Claude.

### 2. Revisão do Dockerfile

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Configuração do ambiente Docker.
- **Pergunta (literal):** Solicitação para verificar o `Dockerfile` e encontrar possíveis problemas. Prompt original não recuperado.
- **Resumo da resposta:** O Claude analisou as instruções do arquivo e apontou ajustes necessários para a criação e execução da imagem.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações e apliquei os ajustes que faziam sentido para o ambiente exigido na prova. As alterações foram realizadas por mim.
- **Como validei:** Conferi o arquivo e testei a construção e a execução do contêiner.
- **Registro:** Histórico da conversa com Claude e histórico de commits do Git.

### 3. Resolução de erro no `docker run`

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Configuração do ambiente Docker.
- **Pergunta (literal):** Solicitação de ajuda para entender uma mensagem de erro ao executar `docker run`. Prompt original não recuperado.
- **Resumo da resposta:** O Claude explicou o motivo da falha e orientou sobre os ajustes no comando e na configuração do contêiner.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações e realizei os ajustes no terminal.
- **Como validei:** Executei novamente o comando e conferi o funcionamento do contêiner.
- **Registro:** Histórico da conversa com Claude.

### 4. Remoção do `ENTRYPOINT`

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Configuração do ambiente Docker.
- **Pergunta (literal):** Solicitação de orientação para remover o `ENTRYPOINT` do Dockerfile sem prejudicar a execução do projeto. Prompt original não recuperado.
- **Resumo da resposta:** O Claude explicou o impacto dessa instrução e apresentou alternativas para iniciar o contêiner utilizando `CMD` ou comandos diretos.
- **Aproveitei / descartei e por quê:** Aproveitei a explicação e fiz a alteração no Dockerfile conforme a necessidade do projeto.
- **Como validei:** Reconstruí a imagem e testei o comportamento do contêiner.
- **Registro:** Histórico da conversa com Claude.

### 5. Apoio nos dois commits realizados

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Organização e versionamento do projeto.
- **Pergunta (literal):** Solicitação de ajuda para organizar as alterações e preparar mensagens para os commits. Prompt original não recuperado.
- **Resumo da resposta:** O Claude sugeriu uma divisão das mudanças em dois commits e apresentou mensagens para descrever as alterações.
- **Aproveitei / descartei e por quê:** Aproveitei as sugestões, conferi os arquivos alterados e ajustei as mensagens antes de realizar os commits.
- **Como validei:** Utilizei `git diff` e `git status` para conferir as alterações antes de registrar os commits.
- **Registro:** Histórico da conversa com Claude e histórico de commits do Git.

---

## Sessão 2 — Desenvolvimento dos estágios e pesquisas

**Data:** Não registrada.

### 6. Pesquisas e esclarecimento de dúvidas sobre os estágios

- **Ferramenta e modelo:** Google Gemini. Modelo não registrado.
- **Etapa da prova:** Parte A — WordCount, Stream, RDD, SQL, NoSQL, ML, NLP, DW, VIZ, Pipeline e API.
- **Pergunta (literal):** Foram feitas perguntas para pesquisar conceitos, entender bibliotecas e esclarecer dúvidas durante o desenvolvimento. Os prompts originais não foram recuperados.
- **Resumo da resposta:** O Gemini foi utilizado apenas como apoio para pesquisas e esclarecimento de dúvidas sobre os estágios, bibliotecas e funcionamento das ferramentas utilizadas. Não utilizei códigos gerados pelo Gemini.
- **Aproveitei / descartei e por quê:** Aproveitei as informações que ajudaram a entender os conceitos e resolver dúvidas. A escrita e o desenvolvimento dos códigos foram realizados por mim.
- **Como validei:** Comparei as informações com o enunciado, consultei o comportamento das bibliotecas e executei os estágios no ambiente do projeto.
- **Registro:** Histórico do Gemini. Conversas originais não exportadas.

### 7. Revisão dos códigos dos estágios

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte A — Estágios do projeto.
- **Pergunta (literal):** Solicitações para analisar os códigos que eu havia desenvolvido e identificar o que estava correto ou precisava de correção. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude analisou os códigos apresentados, explicou os problemas encontrados e indicou pontos que precisavam ser corrigidos. Entre os assuntos revisados estavam a utilização de `.lower()`, o comportamento do `lineterminator`, o tratamento de `review_id`, os arquivos utilizados pelo Pipeline e a ordenação das chaves na API.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações e corrigi os problemas identificados quando estavam de acordo com o enunciado. Não utilizei sugestões que contrariavam as exigências da prova.
- **Como validei:** Executei os estágios no Docker e conferi os resultados com os testes automatizados.
- **Registro:** Histórico das conversas com Claude e arquivos do projeto.

### 8. Revisão dos testes e das decisões técnicas

- **Ferramentas e modelos:** Google Gemini e Claude Opus 5.5.
- **Etapa da prova:** Parte A — Testes e documentação técnica.
- **Pergunta (literal):** Perguntas sobre os testes, as decisões técnicas e o funcionamento dos estágios. Prompts originais não recuperados.
- **Resumo da resposta:** O Gemini foi utilizado para pesquisas e esclarecimento de dúvidas. O Claude ajudou a analisar as decisões, explicar os problemas e verificar se os comportamentos dos códigos estavam de acordo com as exigências.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações que ajudaram a compreender os testes e as decisões técnicas. Os códigos e o conteúdo do `DECISOES.md` foram desenvolvidos por mim.
- **Como validei:** Executei os testes com `pytest`, conferi os resultados e comparei as decisões com o enunciado.
- **Registro:** Histórico das conversas com Gemini e Claude, além do arquivo `DECISOES.md`.

---

## Sessão 3 — Diagrama de arquitetura e documentação do planejamento

**Data:** Não registrada.

### 9. Geração da imagem do diagrama de arquitetura

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Parte C — Documentação e arquitetura.
- **Pergunta (literal):** Solicitação para transformar o código Mermaid do fluxograma da arquitetura em imagem. Prompt original não recuperado.
- **Resumo da resposta:** O Claude orientou a renderização do diagrama em PNG e SVG e sugeriu utilizar o layout ELK do Mermaid, pois o layout padrão deixava as setas cruzadas e difíceis de visualizar.
- **Aproveitei / descartei e por quê:** Aproveitei a sugestão de layout e conferi a organização visual do diagrama.
- **Como validei:** Analisei a imagem e identifiquei blocos que ainda estavam sem ligação.
- **Registro:** Arquivos do diagrama em `docs/` e histórico da conversa com Claude.

### 10. Correção das ligações do diagrama

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Parte C — Documentação e arquitetura.
- **Pergunta (literal):** Solicitação para corrigir as setas que faltavam no diagrama. Prompt original não recuperado.
- **Resumo da resposta:** O Claude orientou a inclusão das ligações entre `pipeline.py`, `wordcount.py`, `wordcount.csv` e `pipeline_summary.json`, além da ligação entre o Glue Job local e o Glue Job na nuvem.
- **Aproveitei / descartei e por quê:** Aproveitei a ligação entre o Glue Job local e o Glue Job na nuvem. As ligações relacionadas ao WordCount foram descartadas porque não fazem parte do diagrama final.
- **Como validei:** Conferi a imagem final e comparei as ligações com a arquitetura do projeto.
- **Registro:** Arquivos do diagrama em `docs/` e histórico da conversa com Claude.

### 11. Rascunho das seções 5, 6 e 7 do planejamento

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Parte C — Documentação.
- **Pergunta (literal):** Solicitação de ajuda para preparar o conteúdo das seções de Arquitetura, Riscos e Cronograma. Prompt original não recuperado.
- **Resumo da resposta:** O Claude apresentou uma descrição da arquitetura, uma tabela de riscos com impacto, probabilidade e formas de mitigação, além de um cronograma por etapas. Também ajudou a gerar imagens da tabela de riscos e do cronograma em formato Gantt.
- **Aproveitei / descartei e por quê:** Aproveitei as partes que estavam de acordo com o projeto e adaptei o conteúdo às exigências do enunciado.
- **Como validei:** Revisei as informações e comparei o planejamento com as etapas reais do desenvolvimento.
- **Registro:** `planejamento.md`, imagens em `docs/img/` e histórico da conversa com Claude.

### 12. Correção do link da imagem no Markdown

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Parte C — Documentação.
- **Pergunta (literal):** Solicitação de ajuda porque a imagem não aparecia no documento. Prompt original não recuperado.
- **Resumo da resposta:** O Claude explicou a sintaxe de imagens no Markdown e o funcionamento dos caminhos relativos. A partir de uma captura do VS Code, identificou que a imagem estava em uma pasta duplicada (`docs/docs/img`) e orientou a movimentação para `docs/img`.
- **Aproveitei / descartei e por quê:** Aproveitei a orientação e fiz a movimentação do arquivo e a correção do link.
- **Como validei:** Conferi a imagem na pré-visualização do Markdown.
- **Registro:** `planejamento.md`, imagem em `docs/img/` e histórico da conversa com Claude.

### 13. Envio das alterações para o GitHub

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Versionamento e entrega do projeto.
- **Pergunta (literal):** Solicitação de comandos para enviar as alterações ao GitHub. Prompt original não recuperado.
- **Resumo da resposta:** O Claude apresentou orientações para utilizar `git add`, `git commit` e `git push`. Também alertou para conferir o estado do repositório antes de adicionar arquivos.
- **Aproveitei / descartei e por quê:** Aproveitei os comandos e conferi quais arquivos deveriam entrar no commit.
- **Como validei:** Utilizei `git status` e conferi o resultado do commit e do push.
- **Registro:** Histórico da conversa com Claude e histórico do Git.

### 14. Redação e revisão das decisões da arquitetura

- **Ferramenta e modelo:** Claude. Modelo não registrado.
- **Etapa da prova:** Parte C — Documentação, arquivo `planejamento.md`.
- **Pergunta (literal):** Solicitação de ajuda para explicar as escolhas do diagrama de arquitetura. Prompt original não recuperado.
- **Resumo da resposta:** O Claude ajudou a trabalhar as explicações sobre a divisão da arquitetura em três blocos, o uso do Docker, o funcionamento da API, a execução do Glue Job e as camadas medalhão com quarentena.
- **Aproveitei / descartei e por quê:** Revisei o texto e ajustei informações sobre o escopo da nuvem, o peso da nota, o limite de quatro horas do AWS Learner Lab, o comportamento somente de leitura da API e a regra de auditoria `raw = silver + quarentena`.
- **Como validei:** Comparei as explicações com a arquitetura implementada e com as regras do enunciado.
- **Registro:** `planejamento.md`.

---

## Sessão 4 — Desenvolvimento do job AWS Glue e regras da Silver

**Data:** Não registrada.

### 15. Pesquisas e desenvolvimento do job ETL

- **Ferramentas e modelos:** Google Gemini e Claude Opus 5.5.
- **Etapa da prova:** Parte B — AWS Glue, ETL Raw-Silver-Gold.
- **Pergunta (literal):** Foram realizadas perguntas sobre PySpark, AWS Glue, leitura de parâmetros, schemas em texto e leitura de JSON. Os prompts originais não foram recuperados.
- **Resumo da resposta:** Desenvolvi o código do job ETL em PySpark. O Gemini foi utilizado para pesquisas e esclarecimento de dúvidas. O Claude explicou trechos do código sobre leitura de parâmetros, schemas em texto e leitura de JSON. Também ajudou a executar o job localmente e a entender um erro de indentação. O Claude não revisou o código do job.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações para entender os trechos do código e resolver as dificuldades durante a execução. O desenvolvimento do job foi realizado por mim.
- **Como validei:** Verifiquei a sintaxe do arquivo e executei o job localmente para analisar o comportamento das transformações.
- **Registro:** `aws-lab/job/etl_mercadofacil.py`, histórico do Git e conversas com Gemini e Claude.

### 16. Documentação das regras da camada Silver e tabelas Gold

- **Ferramentas e modelos:** Google Gemini e Claude Opus 5.5.
- **Etapa da prova:** Parte B — Regras de qualidade e documentação do ETL.
- **Pergunta (literal):** Perguntas sobre as regras da camada Silver, os motivos de rejeição e a organização das tabelas Gold. Prompts originais não recuperados.
- **Resumo da resposta:** O Gemini foi utilizado como apoio para pesquisas e esclarecimento de dúvidas. O Claude ajudou a explicar e revisar as regras, apontando possíveis problemas e verificando a coerência das explicações.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações que ajudaram a compreender as regras. A documentação foi elaborada e revisada por mim, com base no comportamento esperado do projeto.
- **Como validei:** Comparei as regras documentadas com as transformações do job e com os resultados dos testes.
- **Registro:** `aws-lab/REGRAS_SILVER.md` e histórico das conversas.

### 17. Teste das regras da Silver com dados sujos

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte B — Testes de qualidade dos dados.
- **Pergunta (literal):** Solicitações de ajuda para montar um teste com dados sujos e interpretar os resultados. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude explicou como executar o teste localmente, ajudou a organizar a verificação dos dados inválidos e orientou a interpretação dos resultados da Silver e da quarentena. Também ajudou a entender a regra de auditoria `raw = silver + quarentena`.
- **Aproveitei / descartei e por quê:** Aproveitei as orientações para executar e compreender o teste. O código do job ETL foi desenvolvido por mim.
- **Como validei:** Executei o teste com dados sujos e conferi a separação dos registros válidos e rejeitados. O resultado esperado foi conferido pela relação `11 = 4 + 7`.
- **Registro:** Arquivos de teste, `aws-lab/REGRAS_SILVER.md` e histórico da conversa com Claude.

---

## Sessão 5 — Terraform e execução no AWS Learner Lab

**Data:** 06 e 07/12/2026.

### 18. Configuração do Terraform

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte B — Infraestrutura como código.
- **Pergunta (literal):** Dúvidas sobre os providers, os recursos e a organização dos arquivos Terraform. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude explicou a função dos providers `aws`, `awscc` e `null`, o motivo pelo qual o recurso `aws_s3_bucket` era bloqueado pela SCP do AWS Learner Lab e a alternativa `awscc_s3_bucket`. Também explicou o uso do `null_resource` para esvaziar o bucket durante o `destroy`, além das variáveis e do arquivo `tfvars`. Eu escrevi os arquivos `main.tf`, `variables.tf` e `outputs.tf`.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações para entender a estrutura e as decisões da infraestrutura. A escrita dos arquivos Terraform foi realizada por mim.
- **Como validei:** Executei `terraform fmt -check`, `terraform validate` e `terraform plan` para conferir a formatação, a configuração e o planejamento dos recursos.
- **Registro:** Arquivos Terraform e histórico da conversa com Claude.

### 19. Execução na AWS e organização das evidências

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte B — Provisionamento, execução do Glue Job e coleta de evidências na AWS.
- **Pergunta (literal):** Solicitações de comandos e explicações para executar as etapas no AWS Learner Lab. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude forneceu os comandos para configurar as credenciais temporárias, executar o `terraform apply`, fazer o upload dos arquivos, iniciar o Glue Job, executar o Crawler e realizar o `terraform destroy`. Também explicou erros encontrados, incluindo `ExpiredToken`, diferença no relógio do WSL e drift relacionado ao `object_lock`. Ajudou a organizar a lista de capturas de tela necessárias. Além disso, cobriu o número da conta e meu nome em cinco imagens (`aws_02a`, `aws_02b`, `aws_05`, `aws_06a` e `aws_extra_organizacao_parquet`) e devolveu os arquivos para a pasta. Também gerou o arquivo `aws_extra_organizacao_json.png` a partir da captura que enviei no chat, cobrindo o número da conta e meu nome antes de gerar a imagem. Para a imagem do comando `sts`, sugeriu o uso de `sed` para ocultar o número da conta.
- **Aproveitei / descartei e por quê:** Aproveitei os comandos e as explicações para executar as etapas no ambiente AWS. Também utilizei as imagens tratadas e a organização das evidências.
- **Como validei:** Conferi os resultados dos comandos, o status do Glue Job, a execução do Crawler, os recursos criados e removidos e as capturas salvas na pasta de evidências.
- **Registro:** Histórico da conversa com Claude e imagens de evidências da AWS.

### 20. Consultas Athena e comparação entre JSON e Parquet

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte B — Consultas analíticas e comparação dos formatos de armazenamento.
- **Pergunta (literal):** Dúvidas sobre a configuração do Athena e os erros encontrados durante a execução das consultas. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude explicou como configurar o local de armazenamento dos resultados das consultas e interpretou erros como SQL colado diretamente no terminal e `TABLE_NOT_FOUND`. Também apresentou exemplos genéricos de `CREATE EXTERNAL TABLE` e CTAS. As consultas SQL utilizadas na comparação foram escritas por mim. O Claude explicou por que o Parquet permite ler menos dados que o JSON, devido à organização colunar do formato.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações sobre o Athena, os exemplos de estrutura SQL e a comparação entre os formatos. Escrevi as consultas utilizadas nos testes.
- **Como validei:** Executei as consultas no Athena e comparei o volume de dados lidos e o tempo registrado para JSON e Parquet.
- **Registro:** Consultas executadas no Athena, capturas de tela e histórico da conversa com Claude.

---

## Sessão 6 — Documentação da Parte C

**Data:** 07 e 08/12/2026.

### 21. Revisão do arquivo `nuvem.md`

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte B — Documentação da execução na AWS.
- **Pergunta (literal):** Solicitação para revisar o registro da execução na nuvem e conferir se os comandos, resultados, custos e evidências correspondiam ao que foi executado. Prompt original não recuperado.
- **Resumo da resposta:** O Claude revisou o arquivo `nuvem.md` e apontou problemas nos comandos da seção de reprodução, na apresentação dos custos, na ausência das permissões de logs (`logs:...`) na seção de IAM e nos links das evidências. Explicou o método de cálculo do custo usando um exemplo fictício e depois conferiu os meus cálculos. Também recuperou comandos que eu havia executado por meio do histórico do terminal (`history`) e transcreveu minhas consultas SQL a partir das capturas de tela para que eu pudesse incluí-las na documentação.
- **Aproveitei / descartei e por quê:** Aproveitei as correções, as explicações sobre os custos e a recuperação dos comandos e consultas. Mantive os valores e comandos correspondentes às minhas execuções reais.
- **Como validei:** Comparei os comandos com o histórico do terminal, conferi os cálculos e comparei as consultas transcritas com os resultados e capturas do Athena.
- **Registro:** `nuvem.md`, histórico do terminal, capturas de tela e histórico da conversa com Claude.

### 22. Revisão dos documentos da Parte C

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte C — Revisão técnica e documental do projeto.
- **Pergunta (literal):** Solicitação para revisar os documentos e conferir se estavam coerentes com o código, os resultados dos testes e o que foi implementado. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude revisou os arquivos `DECISOES.md`, `api.md`, `visualizacao.md`, `fundamentos.md`, `analise.md` e `planejamento.md`, comparando o conteúdo com o código e os resultados disponíveis. Entre os problemas identificados estavam o comando incorreto do pipeline no `api.md`, as linhas 1 a 59 duplicadas no `api.py`, o cálculo da linha de base do modelo de ML usando o conjunto errado no `analise.md`, um zero a mais em um intervalo de tempo no `fundamentos.md`, a tradução de textos do diagrama pelo navegador e afirmações incorretas no `planejamento.md`. Na visualização, o Claude indicou a linha `plt.gca().invert_yaxis()` para inverter a ordem do gráfico; o restante do script foi escrito por mim. No `planejamento.md`, também forneceu comandos `sed` para recuperar o bloco de ferramentas que havia sido removido e orientações para gerar o PNG do diagrama pelo Kroki.
- **Aproveitei / descartei e por quê:** Aproveitei as correções que correspondiam aos problemas encontrados e conferi as sugestões antes de aplicá-las. Os códigos e os documentos continuaram sendo elaborados por mim, com apoio das revisões e dos comandos fornecidos.
- **Como validei:** Comparei os documentos com os arquivos do projeto, conferi os trechos de código apontados, executei os comandos de verificação e comparei os resultados com as evidências disponíveis.
- **Registro:** Documentos da pasta `docs/`, arquivos de código, imagens dos gráficos e histórico da conversa com Claude.

---

### 23. Modelo dimensional

- **Ferramenta e modelo:** Claude Opus 5.5.
- **Etapa da prova:** Parte C — Modelo dimensional (`modelo-dimensional.md` e `modelo-dimensional.sql`).
- **Pergunta (literal):** Solicitação de um passo a passo para desenvolver o modelo dimensional e de revisão dos arquivos Markdown e SQL. Prompts originais não recuperados.
- **Resumo da resposta:** O Claude apresentou um passo a passo para definir o processo de negócio, o grão, as dimensões, a tabela fato, as chaves e as medidas. Também apresentou um exemplo genérico de outro assunto, utilizando uma biblioteca, para demonstrar a estrutura de um modelo dimensional. Depois, revisou os arquivos `.md` e `.sql`, apontou duas linhas com três crases (marcação de bloco de código do Markdown) que causariam erro de sintaxe no SQL e identificou JOINs que não estavam sendo utilizados na consulta. Também testou a sintaxe do arquivo SQL em um banco SQLite.
- **Aproveitei / descartei e por quê:** Aproveitei as explicações sobre a organização do modelo, a estrutura das tabelas, as chaves e as medidas, além das observações da revisão. O modelo dimensional, a definição do grão e o conteúdo do SQL foram elaborados por mim, com apoio das orientações e revisões do Claude. Mantive os JOINs apontados na revisão, pois não alteram o resultado da consulta.
- **Como validei:** Conferi a sintaxe do SQL por meio do teste no SQLite e comparei os nomes das tabelas e colunas com os descritos no `modelo-dimensional.md`.
- **Registro:** `docs/modelo-dimensional.md`, `docs/modelo-dimensional.sql` e histórico da conversa com Claude.

## Reflexão final

A inteligência artificial me ajudou principalmente nas pesquisas, nas explicações dos conceitos e na identificação de problemas nos códigos e na documentação.

**Não utilizei códigos gerados pelo Google Gemini.** Os códigos dos estágios e do job ETL foram desenvolvidos por mim. As ferramentas foram utilizadas como apoio para tirar dúvidas, pesquisar, revisar o trabalho, interpretar erros e organizar evidências.

Nem todas as sugestões estavam corretas ou atendiam ao enunciado. Por isso, precisei conferir as respostas, corrigir problemas e descartar orientações que não correspondiam ao funcionamento esperado do projeto.

Durante o desenvolvimento, aprendi a utilizar melhor Docker, Python, Spark, testes automatizados, FastAPI, Terraform, AWS Glue e Athena, além de compreender melhor as etapas de um processo ETL com as camadas Raw, Silver e Gold.