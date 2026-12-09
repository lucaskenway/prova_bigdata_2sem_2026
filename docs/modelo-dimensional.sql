-- Modelo dimensional da MercadoFacil
-- Esquema estrela: quatro dimensões e uma tabela fato.
-- As chaves substitutas são preenchidas durante a carga do Data Warehouse.

CREATE TABLE dim_produto (
    sk_produto INT PRIMARY KEY,
    product_id INT NOT NULL UNIQUE,
    category VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    title VARCHAR(255)
);

CREATE TABLE dim_cliente (
    sk_cliente INT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE
);

CREATE TABLE dim_data (
    sk_data INT PRIMARY KEY,
    data_completa DATE NOT NULL UNIQUE,
    dia INT NOT NULL,
    mes INT NOT NULL,
    ano INT NOT NULL,
    dia_semana VARCHAR(20) NOT NULL,
    CHECK (dia BETWEEN 1 AND 31),
    CHECK (mes BETWEEN 1 AND 12)
);

CREATE TABLE dim_evento (
    sk_evento INT PRIMARY KEY,
    event_type VARCHAR(30) NOT NULL UNIQUE,
    CHECK (event_type IN ('view', 'add_to_cart', 'purchase'))
);

CREATE TABLE fato_evento (
    event_id VARCHAR(100) PRIMARY KEY,
    sk_produto INT NOT NULL,
    sk_cliente INT NOT NULL,
    sk_data INT NOT NULL,
    sk_evento INT NOT NULL,
    quantidade_eventos INT NOT NULL DEFAULT 1,
    indicador_compra INT NOT NULL,
    valor_receita DECIMAL(14, 2) NOT NULL DEFAULT 0,

    CONSTRAINT fk_fato_produto
        FOREIGN KEY (sk_produto) REFERENCES dim_produto(sk_produto),

    CONSTRAINT fk_fato_cliente
        FOREIGN KEY (sk_cliente) REFERENCES dim_cliente(sk_cliente),

    CONSTRAINT fk_fato_data
        FOREIGN KEY (sk_data) REFERENCES dim_data(sk_data),

    CONSTRAINT fk_fato_evento
        FOREIGN KEY (sk_evento) REFERENCES dim_evento(sk_evento),

    CHECK (quantidade_eventos = 1),
    CHECK (indicador_compra IN (0, 1)),
    CHECK (valor_receita >= 0)
);

-- Pergunta de negócio:
-- Quais categorias apresentam mais eventos, compras e receita por ano e mês,
-- e quantos clientes distintos participam dessas atividades?

SELECT
    d.ano,
    d.mes,
    p.category,
    SUM(f.quantidade_eventos) AS total_eventos,
    SUM(f.indicador_compra) AS total_compras,
    COUNT(DISTINCT c.user_id) AS clientes_distintos,
    SUM(
        CASE
            WHEN e.event_type = 'purchase' THEN f.valor_receita
            ELSE 0
        END
    ) AS receita_total
FROM fato_evento f
JOIN dim_produto p
    ON p.sk_produto = f.sk_produto
JOIN dim_cliente c
    ON c.sk_cliente = f.sk_cliente
JOIN dim_data d
    ON d.sk_data = f.sk_data
JOIN dim_evento e
    ON e.sk_evento = f.sk_evento
GROUP BY
    d.ano,
    d.mes,
    p.category
ORDER BY
    d.ano,
    d.mes,
    receita_total DESC;
