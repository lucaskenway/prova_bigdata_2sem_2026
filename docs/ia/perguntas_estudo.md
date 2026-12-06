1. run.sh
- set -euo pipefail: Ajuda a identificar erros no script. O -e faz parar quando um comando falha, o -u avisa quando usamos uma variável que não existe e o pipefail identifica erros em comandos ligados pelo |.
- SCRIPT_DIR: Encontra a pasta onde o run.sh está salvo. Assim, funciona mesmo quando chamamos o script de outra pasta.
- shift e $@: O shift remove o primeiro argumento, que é o nome do estágio. O $@ passa os outros argumentos para o Python.
- exec: Faz o Python substituir o processo do Bash. Assim, o código de saída do Python também será o código de saída do run.sh, permitindo que a correção identifique se o estágio terminou corretamente.
- Estágio desconhecido: Se o usuário informar um estágio que não existe, o script mostra uma mensagem de erro e encerra com código 1.
2. wordcount (MapReduce)
- Map: Lê o texto e separa as palavras, criando um par para cada uma com o valor 1.
- Shuffle: Junta as palavras iguais e agrupa seus valores.
- Reduce: Soma os valores de cada palavra para descobrir quantas vezes ela apareceu.
- defaultdict(list): Cria uma lista automaticamente quando aparece uma palavra nova, sem precisar verificar se ela já existe.
- Por que não usamos .lower(): Porque a contagem diferencia letras maiúsculas e minúsculas. Casa e casa são consideradas palavras diferentes.
- Hadoop de verdade: O HDFS divide os arquivos em blocos de 128 MB e mantém cópias em máquinas diferentes. O Hadoop tenta processar os dados na própria máquina onde estão armazenados, evitando transferências desnecessárias. Isso é chamado de data locality. No Shuffle, as chaves iguais são agrupadas, ordenadas e enviadas pela rede para o processamento.
- Ignorar palavras com menos de 3 letras: Fazemos isso no Map para evitar processar palavras que não serão utilizadas.
3. stream
- readStream vs read: O read lê o arquivo uma vez e termina. O readStream acompanha uma pasta para processar novos arquivos.
- Pasta temporária: O Spark precisa de uma pasta para trabalhar com readStream.json(). Por isso, copiamos somente o arquivo solicitado para evitar misturar outros arquivos.
- availableNow=True vs processingTime: O availableNow=True processa os arquivos disponíveis e encerra sozinho. O processingTime continua verificando a pasta em intervalos definidos.
- outputMode("complete") vs append: Usamos complete porque estamos fazendo uma contagem que pode mudar a cada lote. Além disso, o Spark não permite usar append nessa agregação sem configurar um watermark. Se tentarmos, ocorre um erro.
- checkpointLocation: Guarda informações sobre o que já foi processado, ajudando a evitar a leitura repetida dos mesmos arquivos.
- foreachBatch e coalesce(1): O foreachBatch permite executar um código em cada lote. O coalesce(1) junta os dados em uma partição antes de salvar o CSV.
4. nosql
- Documentos vs chave-valor: No modelo chave-valor, o valor fica guardado como um bloco. Já no modelo de documentos, conseguimos acessar os campos e fazer consultas diretamente neles.
- $match, $group e $sort: O $match filtra os dados, o $group agrupa e conta, e o $sort organiza os resultados.
- Round-trip: A expressão parse(format_doc(parse(x))) == parse(x) verifica se conseguimos ler, formatar e ler novamente os dados sem perder informações.
- O que o parser normaliza: Organiza os campos obrigatórios e converte os valores para os tipos corretos, como product_id para inteiro e price para decimal.
- Teste de round-trip: Não basta apenas explicar que a propriedade funciona. O projeto também precisa ter um teste próprio que faça essa comparação e prove que os dados continuam iguais depois da conversão.
- MongoDB de verdade: Poderíamos fazer essa consulta usando aggregate(), com $match para filtrar, $group para contar e $sort para ordenar.
5. rdd
- RDD vs DataFrame: O RDD trabalha com uma coleção de objetos distribuídos. O DataFrame funciona como uma tabela com colunas e tipos de dados definidos.
- Transformações e ações: map, filter, reduceByKey e sortBy são transformações. Elas preparam o processamento. Já o collect() é uma ação que inicia a execução.
- Lazy evaluation: Significa que o Spark não executa tudo imediatamente. Ele espera uma ação para começar o processamento.
- reduceByKey vs groupByKey: O reduceByKey reduz os valores antes de enviá-los pela rede. O groupByKey envia todos os valores, podendo gastar mais memória e processamento.
- Quando acontece o Shuffle: Acontece quando o Spark precisa reorganizar os dados entre as partições, como no reduceByKey e no sortBy.
- user_id como int: Precisamos converter o ID para inteiro para ordenar corretamente. Como texto, o número 1000 poderia aparecer antes do número 2.
6. sql
- createOrReplaceTempView: Cria um nome para o DataFrame, permitindo consultar os dados usando SQL.
- INNER JOIN vs LEFT JOIN: O INNER JOIN traz somente os registros que possuem correspondência nas duas tabelas. O LEFT JOIN mantém todos os registros da tabela da esquerda.
- Filtro purchase no WHERE: Filtramos as compras antes de fazer os agrupamentos, evitando processar cliques e visualizações que não precisamos.
- Parquet vs JSON: O Parquet organiza os dados por coluna, permitindo que o Spark leia somente as colunas necessárias.
- Broadcast Join: Quando uma tabela é pequena, o Spark pode enviar uma cópia dela para os executores. Assim, evita movimentar uma tabela muito grande pela rede.
7. ml
- train_test_split e random_state=42: Dividimos os dados em 70% para treinar o modelo e 30% para testar. O random_state=42 faz com que a divisão seja sempre igual.
- Acurácia: Mostra a porcentagem de previsões corretas. Porém, pode enganar quando existem muito mais exemplos de uma classe do que de outra.
- event_type_idx não pode ser feature: Porque causa vazamento de dados (data leakage). O campo converteu vale 1 exatamente quando o evento é purchase. Como event_type_idx representa o próprio tipo de evento em número, o modelo acaba recebendo a resposta antes de fazer a previsão.
- Overfitting: Acontece quando o modelo aprende muito bem os dados de treinamento, mas não consegue trabalhar tão bem com dados novos.
- Baseline: É um modelo simples usado como comparação. Por exemplo, um modelo que sempre prevê a classe mais comum. A árvore precisa superar esse resultado para mostrar que realmente aprendeu alguma coisa útil.
8. nlp
- Contagem de tokens: Usamos texto.split() para separar o texto pelos espaços em branco e depois contamos quantas palavras foram encontradas.
- Classificação pos, neg e neu: Contamos as palavras positivas e negativas. A classificação com mais ocorrências vence. Se empatar, o resultado é neutro.
- review_id como string: O ID possui letras e números, então não podemos convertê-lo diretamente para inteiro. Como os números possuem zeros à esquerda, a ordenação como texto funciona corretamente.
- .lower().strip(string.punctuation): Transforma o texto em minúsculas e remove pontuações das extremidades das palavras. Porém, pode alterar a forma original dos tokens.
- Limitação do léxico: Na frase "Produto não é ruim", a palavra "não" tem acento e não corresponde a "nao" no léxico. Se escrevermos "nao é ruim", as palavras "nao" e "ruim" podem ser contadas como negativas, mesmo que a frase tenha sentido positivo. Isso mostra que o sistema não entende bem as negações.
9. dw
- -item vs reverse=True: Usamos o valor negativo da receita para ordenar da maior para a menor, mantendo o desempate por categoria em ordem alfabética.
- Menos de 5 categorias: O registros[:5] não dá erro quando existem menos de cinco categorias. Ele simplesmente retorna todas as disponíveis.
- Modelo dimensional:
  - Fato: Guarda os números e as informações principais, como vendas e receitas.
  - Dimensão: Guarda informações que ajudam a entender os dados, como produto, usuário e data.
  - Grão: Define o nível de detalhe de cada registro da tabela fato.
10. viz
- Cálculo do pct_share: Divide a receita de uma categoria pela receita total e multiplica por 100.
- Por que a soma pode não dar exatamente 100%: Porque cada resultado é arredondado para duas casas decimais. Isso pode gerar pequenas diferenças.
- Ordenar novamente por rank: Garante que os dados apareçam na ordem correta, mesmo quando o CSV estiver desorganizado.
- Proteger contra total == 0: Evita erro de divisão por zero quando não existem receitas ou quando todas são iguais a zero.
11. pipeline
- subprocess vs importar funções: Com subprocess, cada estágio roda em um processo separado. Isso ajuda a testar o funcionamento real do run.sh, mas pode demorar mais porque alguns serviços, como o Spark, precisam iniciar novamente.
- Por que SQL recebe uma pasta: Porque ele precisa acessar dois arquivos, events.parquet e products.parquet, para fazer o JOIN. Os outros estágios trabalham com apenas um arquivo.
- sentiment_counts começa com três chaves zeradas: Isso garante que os sentimentos positivo, negativo e neutro apareçam no resultado, mesmo quando algum deles não tiver registros.
- finally com shutil.rmtree: Garante que a pasta temporária seja apagada quando o processamento terminar, mesmo que aconteça algum erro.
- Por que viz não roda no pipeline: Porque o resultado do viz não é necessário para montar o resumo final. As informações necessárias já vêm dos outros estágios.
12. api
- Lista e dicionário: A lista permite devolver todas as categorias em ordem. O dicionário facilita encontrar uma categoria específica.
- Chaves ordenadas: Organizamos as chaves em ordem alfabética para manter o resultado padronizado.
- Requisições simultâneas no FastAPI: O Uvicorn recebe as conexões e o FastAPI executa as rotas escritas com def normal em um conjunto de threads chamado threadpool. Isso permite atender várias requisições ao mesmo tempo.
- 0.0.0.0 vs 127.0.0.1: Dentro do container, 127.0.0.1 representa o próprio container. Se a API escutar somente nele, não conseguiremos acessá-la de fora, mesmo usando -p 8000:8000. O 0.0.0.0 permite que ela escute em todas as interfaces de rede.
- Erros 404 e 405: Criamos tratamentos personalizados para devolver uma mensagem no formato {"erro": "mensagem"}, mantendo o código HTTP correto.
13. Docker e ambiente
- python:3.10-slim-bookworm e jre-headless: A imagem slim é mais leve porque vem com menos ferramentas instaladas. O JRE headless instala o Java sem precisar de recursos gráficos.
- SPARK_LOCAL_HOSTNAME=localhost: Como o container está sem rede, ele pode não conseguir identificar o próprio nome. O Spark precisa de um endereço para funcionar, então usamos localhost para evitar depender dessa identificação.
- COPY requirements.txt antes de COPY . /app/: Ajuda a aproveitar o cache do Docker. Assim, se mudarmos somente o código, não precisamos instalar todas as bibliotecas novamente.
- Versões do FastAPI compatíveis com Python 3.10: Precisamos verificar quais versões funcionam com o Python utilizado no container e deixar essas versões fixadas no requirements.txt.
- Aviso ps: command not found: Acontece porque a imagem slim não possui o comando ps instalado por padrão.
- Aviso UnknownHostException: É um aviso do Java ao tentar identificar o nome do container sem acesso à rede. O uso de localhost ajuda a evitar que isso atrapalhe o Spark.
14. Git
- Quando usar git commit --amend: É seguro quando o último commit ainda não foi enviado para o GitHub ou compartilhado com outras pessoas. Ele permite corrigir a mensagem ou adicionar arquivos que ficaram de fora. Se o commit já foi enviado, é melhor evitar porque o identificador muda e isso pode causar problemas no histórico.
- Por que fazer um commit por estágio: Porque fica mais fácil acompanhar o que foi feito em cada parte da prova. Se aparecer um erro, conseguimos identificar qual estágio teve problema e voltar para uma versão anterior sem precisar desfazer o projeto inteiro.
1. Por que usar try, except ImportError e argparse?
- Local: não temos a biblioteca awsglue. Então o código usa argparse para ler os parâmetros.
- AWS Glue: a biblioteca já existe. Então o código usa getResolvedOptions para ler os parâmetros do Job.
Resumindo: o mesmo código funciona localmente e na AWS.
2. Por que ler tudo como StringType?
Porque assim conseguimos conferir os valores antes de transformar em números.

Exemplo:
- Valor vazio: pode ser campo_nulo.
- Valor "abc" em um campo numérico: pode ser tipo_invalido.
Se o Spark converter direto, os dois podem virar null, dificultando identificar o erro original.

Resumindo: primeiro lemos o valor original, depois validamos e convertemos.
3. Por que usar multiline = true nos produtos?
Porque o arquivo products.json tem vários objetos dentro de um único array, que pode ocupar várias linhas.

Já o events.jsonl tem um objeto JSON por linha.

Resumindo:
- products.json: precisa de multiline = true.
- events.jsonl: não precisa, porque cada linha já contém um registro completo.