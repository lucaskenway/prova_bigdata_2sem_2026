# Modelo Dimensional da MercadoFacil

## 1. Processo de negócio

O modelo dimensional representa o comportamento dos clientes na MercadoFacil por meio dos eventos registrados na plataforma: visualização de produtos (`view`), adição ao carrinho (`add_to_cart`) e compra (`purchase`).

O objetivo é permitir análises do funil de conversão, da quantidade de eventos, do comportamento dos clientes e da receita por categoria de produto ao longo do tempo.

## 2. Grão da tabela fato

O grão definido é **uma linha por evento registrado**.

Essa escolha permite analisar todas as etapas do funil de conversão, incluindo visualizações, adições ao carrinho e compras. Se o grão fosse uma linha por compra, os eventos anteriores à compra não seriam representados diretamente na tabela fato, dificultando a análise do funil.

Cada registro da tabela fato corresponde a um `event_id` único.

## 3. Dimensões

O modelo possui quatro dimensões:

### 3.1. dim_produto

Armazena informações descritivas dos produtos.

| Coluna | Descrição |
|---|---|
| sk_produto | Chave substituta da dimensão |
| product_id | Identificador original do produto |
| category | Categoria do produto |
| brand | Marca |
| title | Título do produto |

### 3.2. dim_cliente

Armazena a identificação dos clientes que realizaram eventos.

| Coluna | Descrição |
|---|---|
| sk_cliente | Chave substituta da dimensão |
| user_id | Identificador original do cliente |

### 3.3. dim_data

Permite agrupar e filtrar os eventos por períodos.

| Coluna | Descrição |
|---|---|
| sk_data | Chave substituta da dimensão |
| data_completa | Data do evento |
| dia | Dia do mês |
| mes | Mês |
| ano | Ano |
| dia_semana | Dia da semana |

### 3.4. dim_evento

Armazena os tipos de eventos registrados.

| Coluna | Descrição |
|---|---|
| sk_evento | Chave substituta da dimensão |
| event_type | Tipo do evento: view, add_to_cart ou purchase |

## 4. Tabela fato

### fato_evento

Registra os eventos realizados pelos clientes e suas medidas.

| Coluna | Descrição |
|---|---|
| event_id | Identificador único do evento |
| sk_produto | Chave estrangeira para dim_produto |
| sk_cliente | Chave estrangeira para dim_cliente |
| sk_data | Chave estrangeira para dim_data |
| sk_evento | Chave estrangeira para dim_evento |
| quantidade_eventos | Quantidade representada pela linha, sempre 1 |
| indicador_compra | 1 quando o evento é uma compra; caso contrário, 0 |
| valor_receita | Valor de receita associado à compra; 0 para os demais eventos |

## 5. Chaves

As dimensões utilizam chaves substitutas (`sk_produto`, `sk_cliente`, `sk_data` e `sk_evento`) como chaves primárias.

A escolha das chaves substitutas permite separar a identificação interna do Data Warehouse dos identificadores originais dos sistemas de origem. Também facilita futuras alterações nos dados de origem sem exigir mudanças nas chaves utilizadas pelas tabelas analíticas.

Os identificadores naturais `product_id`, `user_id` e `event_type` são mantidos nas dimensões. Os identificadores `product_id`, `user_id` e `event_type` são únicos em suas respectivas dimensões.

A tabela fato possui quatro chaves estrangeiras, uma para cada dimensão. O campo `event_id` identifica unicamente o evento registrado.

## 6. Medidas

As medidas foram definidas para permitir análises quantitativas:

- **quantidade_eventos:** vale 1 por linha e pode ser somada para contar os eventos.
- **indicador_compra:** vale 1 para compras e 0 para os demais eventos. Sua soma representa a quantidade de compras.
- **valor_receita:** registra o valor associado a uma compra. Para eventos que não são compras, o valor é 0. Sua soma representa a receita.

A receita é calculada a partir do preço registrado no evento de compra, seguindo a regra utilizada no processamento dos dados.

## 7. Pergunta de negócio

**Quais categorias de produtos apresentam mais eventos, compras e receita ao longo do tempo, e quantos clientes distintos participam dessas atividades?**

A consulta analítica correspondente está no arquivo `docs/modelo-dimensional.sql`. Ela agrupa os resultados por ano, mês e categoria, utilizando as dimensões de produto, cliente, data e evento.

## 8. Esquema estrela

```text
                  dim_produto
                       |
                       |
dim_cliente ---- fato_evento ---- dim_data
                       |
                       |
                  dim_evento
```

A `fato_evento` fica no centro do modelo e se relaciona com as quatro dimensões por meio de chaves estrangeiras.
