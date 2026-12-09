# Análise dos resultados

## 1. Resultados na amostra e em escala

Na amostra, foram analisados 60 eventos, distribuídos em 40 visualizações (`view`), 14 adições ao carrinho (`add_to_cart`) e 6 compras (`purchase`). A categoria livros concentrou a maior parte da receita, com 48,76%, seguida por eletrônicos, com 37,42%, e moda, com 13,83%.

A análise de sentimento também foi realizada na amostra, considerando 15 avaliações. Foram identificados 10 sentimentos negativos, 3 neutros e 2 positivos. O modelo de classificação apresentou acurácia de 94,44% no conjunto de teste da amostra.

Em escala, foi executado o processamento dos dados pelo AWS Glue, utilizando 1 milhão de eventos. O Job terminou com status `SUCCEEDED`, em aproximadamente 135 segundos, utilizando dois workers G.1X. Os resultados de receita e conversão apresentados a seguir são referentes a esse processamento em escala. O modelo de classificação e a análise de sentimento não foram executados nesse conjunto de 1 milhão de eventos.

A receita por categoria em escala apresentou a seguinte distribuição:

| Categoria | Receita (unidades monetárias) |
|---|---:|
| Moda | 5.131.745,77 |
| Esporte | 5.084.259,08 |
| Eletrônicos | 5.083.652,57 |
| Casa | 5.040.652,12 |
| Livros | 5.040.458,20 |

As taxas de conversão por categoria foram:

| Categoria | Taxa de conversão |
|---|---:|
| Eletrônicos | 16,72% |
| Esporte | 16,71% |
| Moda | 16,70% |
| Livros | 16,57% |
| Casa | 16,45% |

A comparação entre os dois conjuntos mostra uma diferença importante. Na amostra, livros liderava a receita, concentrando 48,76% do total. Em escala, porém, livros apresentou a menor receita entre as cinco categorias. Moda passou a ocupar a primeira posição, enquanto as receitas ficaram relativamente próximas, variando de aproximadamente 5,04 milhões a 5,13 milhões de unidades monetárias.

Essa diferença também deve ser analisada considerando a quantidade de categorias: a amostra possui apenas três categorias, enquanto o conjunto em escala possui cinco. Portanto, além do aumento do volume de dados, a variedade de categorias também influencia a distribuição da receita.

Os resultados demonstram que uma amostra pequena pode não representar adequadamente a distribuição do conjunto completo. A concentração observada em livros na amostra não se confirmou quando foram processados 1 milhão de eventos. Por isso, conclusões sobre o desempenho das categorias e a distribuição de receita precisam considerar o volume e a representatividade dos dados analisados.

## 2. Avaliação crítica do modelo

O modelo de classificação apresentou acurácia de 94,44% no conjunto de teste, equivalente a 17 acertos em 18 registros. Entretanto, esse resultado precisa ser comparado com uma linha de base calculada sobre o mesmo conjunto de teste.

Foi utilizado `train_test_split` com `test_size=0.3`, `random_state=42` e `shuffle=True`. O conjunto de teste ficou com 18 registros, sendo 16 da classe 0 e 2 da classe 1.

Um modelo de referência que sempre previsse a classe majoritária, nesse caso a classe 0, acertaria 16 dos 18 registros, alcançando 88,89% de acurácia.

| Avaliação | Acertos | Acurácia |
|---|---:|---:|
| Baseline: sempre prever 0 | 16 de 18 | 88,89% |
| Modelo de classificação | 17 de 18 | 94,44% |

O modelo obteve um acerto a mais que o baseline, com uma diferença de aproximadamente 5,56 pontos percentuais. Isso representa uma melhora em relação à previsão pela classe majoritária, mas a diferença é pequena e foi observada em um conjunto de teste com apenas 18 registros.

Além disso, o conjunto original apresenta desbalanceamento entre as classes: são 54 registros da classe 0 e apenas 6 da classe 1. Esse desequilíbrio exige cuidado na interpretação da acurácia, pois o modelo pode ter dificuldade para identificar os casos positivos mesmo apresentando um percentual elevado de acertos.

Para uma avaliação mais completa, seria necessário analisar a matriz de confusão, precisão, recall e F1-score, principalmente para a classe positiva. Também seria importante utilizar mais dados e uma estratégia adequada de validação para verificar se o desempenho se mantém em outros conjuntos.

Assim, o resultado de 94,44% supera o baseline calculado no mesmo conjunto de teste, mas não é suficiente, isoladamente, para comprovar que o modelo possui boa capacidade de generalização.

## 3. Sentimento calculado × rating

A análise de sentimento foi realizada sobre 15 avaliações. Para comparar o sentimento calculado com a nota atribuída pelo usuário, os resultados de `sentiment.csv` foram cruzados com os registros de `reviews.jsonl`, utilizando o campo `review_id` como chave de ligação.

O resultado apresentou a seguinte distribuição:

| Sentimento | Quantidade | Nota média |
|---|---:|---:|
| Negativo | 10 | 1,50 |
| Neutro | 3 | 3,00 |
| Positivo | 2 | 4,00 |

O cruzamento entre o sentimento calculado e as notas numéricas mostrou a seguinte distribuição:

| Sentimento | Nota 1 | Nota 2 | Nota 3 | Nota 4 |
|---|---:|---:|---:|---:|
| Negativo | 5 | 5 | 0 | 0 |
| Neutro | 0 | 0 | 3 | 0 |
| Positivo | 0 | 0 | 0 | 2 |

As avaliações classificadas como negativas receberam notas 1 ou 2. As neutras receberam nota 3, enquanto as positivas receberam nota 4.

Nesse conjunto, houve correspondência entre o sentimento identificado pelo algoritmo e as notas das avaliações. Entretanto, como foram utilizadas somente 15 avaliações, não é possível afirmar que essa correspondência será mantida em uma base maior.

## 4. Limitações do sentimento e melhorias

A classificação de sentimento utilizada é baseada em análise lexical, ou seja, identifica palavras associadas a sentimentos positivos ou negativos. Essa abordagem é simples e permite processar avaliações sem utilizar um modelo complexo, mas possui limitações.

Uma das principais limitações é o tratamento de negações. Por exemplo, no léxico utilizado, a palavra `nao` está na lista de termos negativos, assim como `quebrou`. Dessa forma, uma frase como "não quebrou" pode ser contabilizada como duas palavras negativas, mesmo que seu sentido seja positivo. Isso mostra que a análise baseada apenas na contagem de palavras não compreende necessariamente o significado da frase.

O método também pode não interpretar corretamente ironia, sarcasmo ou palavras cujo significado depende do contexto. Outra limitação é a quantidade reduzida de avaliações utilizadas. Com apenas 15 registros, os resultados não são suficientes para avaliar de forma abrangente a qualidade da classificação.

Como melhorias, seria possível ampliar o vocabulário utilizado, implementar tratamento de negações e expressões comuns em avaliações de produtos e utilizar modelos de processamento de linguagem natural treinados para português.

Também seria importante criar uma base de avaliações classificadas manualmente para comparar as previsões do algoritmo com resultados revisados por pessoas. Dessa forma, seria possível medir precisão, recall e F1-score e verificar se as melhorias realmente aumentam a qualidade da classificação.

## 5. Por que `event_type_idx` não pode ser feature

A coluna `event_type_idx` não deve ser utilizada como variável de entrada do modelo porque representa diretamente o tipo de evento, que está relacionado à variável que se deseja prever, `converteu`.

No projeto, a variável `converteu` indica se ocorreu uma conversão. Quando o evento é do tipo `purchase`, o valor de conversão é 1. Para os demais tipos de evento, o valor é 0.

Dessa forma, utilizar `event_type_idx` como feature permitiria ao modelo obter indiretamente a resposta que deveria prever. Isso caracteriza vazamento de dados (*data leakage*), pois o modelo teria acesso a uma informação que revela o resultado esperado.

Além disso, em uma situação real de previsão, o objetivo seria estimar a possibilidade de conversão antes da compra acontecer. Nesse momento, não seria possível conhecer o tipo de evento futuro como `purchase`.

Por esse motivo, `event_type_idx` deve ser removida das variáveis de entrada. O modelo precisa utilizar apenas informações disponíveis antes do resultado que pretende prever, permitindo uma avaliação mais realista de sua capacidade de generalização.