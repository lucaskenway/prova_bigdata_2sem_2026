# Fundamentos de Big Data

## 1. Características de Big Data na MercadoFacil

O projeto MercadoFacil apresenta quatro características importantes relacionadas aos 5 Vs de Big Data: volume, velocidade, variedade e veracidade. A escolha dessas características foi baseada nas evidências disponíveis nos dados e nos testes realizados no projeto.

- **Volume:** a base de escala contém 1.000.000 de eventos no arquivo `aws-lab/data/escala/events.jsonl`, ocupando 130.050.877 bytes, aproximadamente 124,0262 MiB. Esse volume demonstra a necessidade de ferramentas capazes de processar grandes quantidades de registros.

- **Velocidade:** os eventos possuem o campo `ts`, que registra o instante de cada ocorrência. O primeiro evento possui timestamp `1704067200` e o último `1764067140`, resultando em um intervalo de 59.999.940 segundos, aproximadamente 694,44 dias (1,90 ano). Considerando 1 milhão de eventos, a média de distribuição é de aproximadamente 0,01667 evento por segundo, ou 1 evento por minuto. Esse intervalo demonstra que os registros foram gerados com espaçamento temporal fixo, não representando tráfego real de usuários. Portanto, essa métrica representa a distribuição temporal dos dados, e não a velocidade de ingestão ou processamento do sistema.

- **Variedade:** a amostra do projeto contém quatro formatos de arquivo: TXT, JSONL, JSON e Parquet. Além dos dados estruturados e semiestruturados, existem conteúdos de texto livre, como os títulos dos produtos e as avaliações dos clientes (reviews), que apresentam características de dados não estruturados.

- **Veracidade:** a qualidade dos dados foi verificada por meio das validações da camada Silver. Em um teste com dados inválidos, foram identificados 11 registros no Raw, dos quais 4 foram aprovados para a Silver e 7 enviados para a quarentena. Essa separação demonstra a importância de validar os dados antes de utilizá-los nas análises.

Essas quatro características foram escolhidas porque possuem evidências concretas no projeto: quantidade de registros, distribuição temporal, diferentes formatos de arquivos e resultados de validação. O valor também está presente na solução, pois os dados processados permitem gerar indicadores de receita por categoria e funil de conversão.

## 2. Estratégia de escalabilidade

A estratégia de escalabilidade do projeto considera o crescimento da quantidade de dados e a necessidade de manter o processamento eficiente.

No ambiente local, o projeto utiliza Docker e PySpark. Para volumes maiores, a arquitetura considera o Amazon S3 para armazenamento e o AWS Glue para processamento distribuído.

Nos testes realizados, o processamento no AWS Glue passou de aproximadamente 106 segundos para 135 segundos, mesmo com um aumento de 100 vezes na quantidade de eventos. Isso representa um aumento de aproximadamente 27,4% no tempo total.

Esse resultado demonstra que existe um custo fixo para iniciar e preparar um ambiente distribuído, independentemente do volume processado. Para conjuntos menores de dados, esse tempo de inicialização pode representar uma parcela significativa da execução. Já para volumes maiores, o custo inicial tende a ser diluído pelo trabalho de processamento.

### Trade-offs de escalabilidade

Existem duas estratégias principais:

- **Escalabilidade horizontal:** consiste em adicionar mais máquinas ou workers para distribuir o processamento. Sua vantagem é permitir maior capacidade de processamento paralelo e distribuição da carga. Como desvantagens, pode aumentar os custos, a complexidade de gerenciamento e o tempo necessário para inicializar os recursos.

- **Escalabilidade vertical:** consiste em aumentar os recursos de uma única máquina, como memória, CPU e armazenamento. Sua vantagem é a simplicidade de gerenciamento e, em alguns casos, menor complexidade de configuração. Entretanto, existe um limite físico de expansão, e máquinas maiores podem apresentar custos elevados.

### Estratégia adotada no projeto

Para o cenário de crescimento previsto no projeto, com bases de aproximadamente 1 TB cada, adotaria a **escalabilidade horizontal**, utilizando Amazon S3 para armazenamento e AWS Glue com Apache Spark para processamento distribuído.

Considerando quatro bases de 1 TB, o volume total pode chegar a aproximadamente 4 TB. Processar essa quantidade de dados em uma única máquina exigiria muita memória, processamento e armazenamento, além de criar um ponto único de falha e limitar as possibilidades de expansão.

Com a escalabilidade horizontal, o Spark distribui as tarefas de processamento entre diferentes recursos computacionais, enquanto o AWS Glue permite ajustar a quantidade de workers conforme a necessidade. Isso facilita o processamento de grandes volumes e permite aumentar a capacidade sem depender de uma única máquina cada vez maior.

Essa estratégia apresenta como desvantagens o custo dos recursos distribuídos, a complexidade de configuração e o tempo de inicialização do ambiente. Mesmo assim, considero que esses custos são justificáveis para o cenário de 4 TB, pois a distribuição do processamento oferece maior capacidade de expansão e flexibilidade.

O armazenamento utiliza o formato Parquet para organizar os dados processados. O particionamento não foi implementado nesta versão do projeto, mas é uma possibilidade de melhoria futura para otimizar consultas e leituras de grandes volumes.

## 3. Riscos éticos e de privacidade

O projeto MercadoFacil trabalha com informações que podem revelar características e comportamentos dos usuários. Por isso, o armazenamento e o processamento desses dados exigem cuidados relacionados à privacidade e à segurança.

Os principais pontos de atenção são:

- **Identificação dos usuários:** o campo `user_id` funciona como identificador dos usuários. Mesmo não contendo diretamente nome ou endereço, pode permitir a associação de registros a uma pessoa quando combinado com outras informações.

- **Histórico de compras:** os registros de visualizações, adições ao carrinho e compras podem revelar interesses, preferências e hábitos de consumo dos clientes.

- **Texto das avaliações:** os campos de reviews permitem que os clientes escrevam livremente. Nesse conteúdo podem aparecer informações pessoais, como nomes, telefones e endereços, mesmo que não sejam solicitadas pela plataforma.

- **Modelo de Machine Learning:** resultados automatizados podem influenciar decisões relacionadas aos usuários. Dados incorretos ou enviesados podem produzir resultados injustos.

A legislação aplicável é a Lei Geral de Proteção de Dados Pessoais (LGPD), Lei nº 13.709/2018. O artigo 20 trata das decisões tomadas unicamente com base em tratamento automatizado de dados pessoais que afetem os interesses dos titulares, incluindo decisões destinadas a definir seu perfil pessoal, profissional, de consumo e de crédito.

### Medidas de proteção

Para reduzir os riscos identificados, são necessárias medidas como:

- **Pseudonimização:** substituir o `user_id` original por identificadores alternativos, reduzindo a exposição direta da identidade dos usuários.
- **Minimização de dados:** evitar armazenar textos livres das avaliações quando não forem necessários para a finalidade da análise. Quando utilizados, devem ser avaliados e tratados para reduzir a exposição de informações pessoais.
- **Controle de retenção:** definir prazos para armazenamento dos dados no Amazon S3 e estabelecer regras de exclusão após o término do período necessário.
- **Criptografia:** proteger os dados armazenados e os dados transmitidos entre os serviços.
- **Controle de acesso:** utilizar políticas IAM de menor privilégio, concedendo a cada usuário ou serviço somente as permissões necessárias para executar suas atividades.
- **Proteção de evidências:** ocultar informações sensíveis da conta AWS, identificadores de conta e outros dados que não precisam aparecer nos registros e capturas de tela entregues.

Essas medidas ajudam a reduzir a exposição de informações pessoais e a manter o processamento dos dados alinhado aos princípios de segurança, necessidade e finalidade estabelecidos pela LGPD.

## 4. HDFS

O arquivo `events.jsonl` em escala possui 130.050.877 bytes, equivalentes a aproximadamente 124,0262 MiB. Esse tamanho foi obtido diretamente do arquivo com o comando `stat`.

Considerando blocos HDFS de 128 MiB, o cálculo é 124,0262 ÷ 128 = 0,969. Arredondando para cima, são necessários 1 bloco para armazenar o arquivo.

Com fator de replicação 3, esse bloco possui três cópias no cluster. O espaço bruto estimado é de 124,0262 × 3 = 372,0786 MiB. O bloco não precisa ocupar os 128 MiB completos: ele armazena apenas o tamanho real dos dados.

Para comparar, considerando o padrão de 5 milhões de eventos definido no gerador, foi feita uma estimativa linear, supondo que o tamanho médio dos eventos permaneça aproximadamente constante. Assim, 124,0262 × 5 = 620,131 MiB. Nesse cenário, seriam necessários 5 blocos de 128 MiB, totalizando 15 cópias com replicação 3. O espaço bruto estimado seria de 620,131 × 3 = 1.860,393 MiB.

O tamanho dos blocos permite dividir arquivos em partes que podem ser lidas e processadas em paralelo por diferentes máquinas do cluster. Com apenas 1 bloco, o arquivo de 1 milhão de eventos permite uma única divisão de leitura, limitando o paralelismo desse arquivo. Na estimativa de 5 milhões, os 5 blocos poderiam permitir até 5 tarefas de leitura simultâneas, dependendo dos recursos disponíveis.

A replicação 3 mantém três cópias de cada bloco, aumentando a tolerância a falhas. Se um disco ou nó apresentar problema, outra cópia poderá ser utilizada. Essa proteção aumenta a disponibilidade dos dados, mas também exige mais espaço de armazenamento.