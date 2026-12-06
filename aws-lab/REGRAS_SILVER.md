# Regras de Qualidade e Transformação – MercadoFacil

## 1. Camadas Raw e Silver

A camada Raw guarda os arquivos originais no S3, sem modificar os dados. Assim, podemos consultar os dados como chegaram, mesmo depois da limpeza.

A Silver recebe os dados da Raw e faz a limpeza.

Nessa etapa, verificamos se os campos estão preenchidos, se os valores estão corretos e se existem registros repetidos.

Os dados que passam pelas verificações são salvos em formato Parquet.

O campo `ts` continua como número inteiro, representando os segundos desde 1970.

Os registros que apresentam erros vão para a quarentena. Eles mantêm os campos originais e recebem uma coluna chamada `motivo_rejeicao`, explicando o motivo do erro.

**Conferência dos dados:**

`Total Raw = Total Silver + Total Quarentena`

Essa conta é feita separadamente para produtos e eventos, para garantir que todos os registros sejam contabilizados.

Quando um registro apresenta mais de um erro, os motivos são separados por `;`.

## 2. Caminhos dos arquivos

Os dados serão organizados no S3 da seguinte forma:

| Dados | Caminho |
|---|---|
| Arquivos originais | `raw/` |
| Produtos limpos | `silver/products/` |
| Eventos limpos | `silver/events/` |
| Produtos rejeitados | `quarentena/products/` |
| Eventos rejeitados | `quarentena/events/` |
| Resultados das análises | `gold/` |

## 3. Ordem das validações

As verificações são feitas primeiro nos produtos e depois nos eventos.

**Produtos (`products`):**

1. `campo_nulo`: verifica se os campos obrigatórios estão preenchidos.
2. `tipo_invalido`: verifica se os valores estão no formato correto.
3. `price_invalido`: verifica se o preço é maior que zero.
4. `product_id_duplicado`: verifica se existem produtos repetidos.

**Eventos (`events`):**

1. `campo_nulo`: verifica se os campos obrigatórios estão preenchidos.
2. `tipo_invalido`: verifica se os valores estão no formato correto.
3. `event_type_invalido`: aceita somente `view`, `add_to_cart` e `purchase`.
4. `price_invalido`: verifica se o preço é maior que zero.
5. `event_id_duplicado`: verifica se existem eventos repetidos.
6. `product_id_inexistente`: verifica se o produto do evento existe na Silver de produtos.

Os produtos são verificados primeiro porque os eventos precisam consultar a lista de produtos já validada.

**Por que verificar os duplicados depois das outras regras?**

Porque uma cópia pode ter algum erro e outra pode estar correta. Assim, evitamos descartar um registro válido.

Se um evento tiver preço negativo e também for repetido, ele será rejeitado por `price_invalido`, pois a deduplicação só acontece depois das validações.

## 4. Regras dos eventos (`events`)

| Regra | Por que existe? | Exemplo rejeitado |
|---|---|---|
| `campo_nulo` | Evita eventos incompletos que podem prejudicar os cálculos. | `{"event_id":"e1","user_id":null}` |
| `tipo_invalido` | Evita valores que não podem ser convertidos para números. | `{"event_id":"e2","price":"abc"}` |
| `event_type_invalido` | Garante que apenas os tipos de eventos aceitos sejam utilizados. | `{"event_id":"e3","event_type":"click"}` |
| `price_invalido` | Impede preços zero ou negativos que podem distorcer a receita. | `{"event_id":"e4","price":-15.0}` |
| `event_id_duplicado` | Evita contar o mesmo evento mais de uma vez. | Segunda ocorrência de `{"event_id":"e5"}` |
| `product_id_inexistente` | Evita eventos ligados a produtos que não existem na Silver. | `{"event_id":"e6","product_id":999999}` |

Na deduplicação, usamos o `ts` em ordem crescente e o hash da linha como desempate. Assim, a escolha do registro segue sempre o mesmo critério.

## 5. Regras dos produtos (`products`)

Os produtos possuem regras próprias. A regra `event_type_invalido` não se aplica, porque produtos não possuem esse campo.

| Regra | Por que existe? | Exemplo rejeitado |
|---|---|---|
| `campo_nulo` | Evita produtos sem informações obrigatórias. | `{"product_id":null,"category":"Eletrônicos"}` |
| `tipo_invalido` | Evita valores que não podem ser convertidos para os tipos corretos. | `{"product_id":"abc","price":50.0}` |
| `price_invalido` | Impede produtos com preço zero ou negativo. | `{"product_id":10,"price":-20.0}` |
| `product_id_duplicado` | Evita que o mesmo produto apareça mais de uma vez. | Segunda ocorrência de `{"product_id":10}` |

## 6. Camada Gold

A camada Gold utiliza os dados limpos da Silver para gerar informações para análise.

### Receita por categoria (`receita_por_categoria`)

- Seleciona somente eventos do tipo `purchase`.
- Junta os eventos com os produtos da Silver.
- Soma o preço registrado no evento, agrupando por categoria.

Usamos o preço do evento porque ele representa o valor registrado na compra, e não necessariamente o preço atual do catálogo.

### Funil de conversão (`funil_conversao_categoria`)

Conta os eventos por categoria:

- `views`: visualizações.
- `add_to_cart`: produtos adicionados ao carrinho.
- `purchases`: compras realizadas.

A taxa de conversão é calculada assim:

`taxa_conversao = purchases / views`

**Decisão:** quando `views` for zero, o resultado será `0.0`, evitando erro na divisão.

Essa escolha tem uma limitação: o resultado pode dar a impressão de que houve visualizações, mas nenhuma compra, quando na verdade não houve nenhuma visualização.

### Limitação do funil

Os eventos não possuem `session_id`, que seria um identificador da sessão de navegação.

Por isso, não conseguimos saber se uma compra veio da mesma jornada em que ocorreu uma visualização ou adição ao carrinho.

A taxa representa uma proporção geral dos eventos, e não a conversão individual de cada sessão.

## 7. Resumo

- **Raw:** guarda os dados originais sem alterações.
- **Silver:** limpa, valida e organiza os dados em Parquet.
- **Quarentena:** guarda os registros rejeitados e seus motivos.
- **Gold:** utiliza os dados limpos para gerar receitas e indicadores.