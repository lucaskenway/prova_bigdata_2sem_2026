import argparse
import os
import sys

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructField, StructType


def ler_parametros() -> dict[str, str]:
    """Lê parâmetros do AWS Glue (nuvem) ou via argparse (execução local)."""
    try:
        from awsglue.utils import getResolvedOptions

        args = getResolvedOptions(
            sys.argv, ["INPUT_PATH", "SILVER_PATH", "GOLD_PATH", "QUARANTINE_PATH"]
        )
        return {
            "input": args["INPUT_PATH"].rstrip("/"),
            "silver": args["SILVER_PATH"].rstrip("/"),
            "gold": args["GOLD_PATH"].rstrip("/"),
            "quarentena": args["QUARANTINE_PATH"].rstrip("/"),
        }
    except ImportError:
        parser = argparse.ArgumentParser(description="ETL Raw -> Silver -> Gold (MercadoFacil)")
        parser.add_argument("--input", required=True, help="Diretório/S3 da camada Raw")
        parser.add_argument("--silver", required=True, help="Diretório/S3 de saída da Silver")
        parser.add_argument("--gold", required=True, help="Diretório/S3 de saída da Gold")
        parser.add_argument("--quarentena", required=True, help="Diretório/S3 da Quarentena")
        args = parser.parse_args()
        return {
            "input": args.input.rstrip("/"),
            "silver": args.silver.rstrip("/"),
            "gold": args.gold.rstrip("/"),
            "quarentena": args.quarentena.rstrip("/"),
        }


def ler_raw(spark: SparkSession, input_path: str) -> tuple[DataFrame, DataFrame]:
    """Lê products.json e events.jsonl da camada Raw mantendo tudo como string para validar tipos."""
    schema_products = StructType([
        StructField("product_id", StringType(), True),
        StructField("category", StringType(), True),
        StructField("brand", StringType(), True),
        StructField("price", StringType(), True),
        StructField("title", StringType(), True),
    ])

    schema_events = StructType([
        StructField("event_id", StringType(), True),
        StructField("user_id", StringType(), True),
        StructField("product_id", StringType(), True),
        StructField("event_type", StringType(), True),
        StructField("price", StringType(), True),
        StructField("ts", StringType(), True),
    ])

    df_products_raw = (
        spark.read
        .option("multiline", "true")
        .schema(schema_products)
        .json(f"{input_path}/products.json")
    )

    df_events_raw = (
        spark.read
        .schema(schema_events)
        .json(f"{input_path}/events.jsonl")
    )

    return df_products_raw, df_events_raw


def _campo_vazio(col_name: str):
    return F.col(col_name).isNull() | (F.trim(F.col(col_name)) == "")


def processar_products_silver(df_raw: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Etapa A: Validação, tipagem e deduplicação determinística de produtos."""
    df = df_raw.withColumn(
        "hash_linha",
        F.sha2(F.concat_ws("|", *[F.coalesce(F.col(c), F.lit("NULL")) for c in df_raw.columns]), 256),
    )

    # Tentativa de conversão (cast)
    df = (
        df.withColumn("product_id_cast", F.col("product_id").cast(LongType()))
        .withColumn("price_cast", F.col("price").cast(DoubleType()))
    )

    # 1. campo_nulo
    cond_nulo = (
        _campo_vazio("product_id")
        | _campo_vazio("category")
        | _campo_vazio("brand")
        | _campo_vazio("price")
        | _campo_vazio("title")
    )

    # 2. tipo_invalido (não era vazio na origem, mas falhou no cast)
    cond_tipo = (
        (~_campo_vazio("product_id") & F.col("product_id_cast").isNull())
        | (~_campo_vazio("price") & F.col("price_cast").isNull())
    )

    # 3. price_invalido
    cond_preco = F.col("price_cast").isNotNull() & (F.col("price_cast") <= 0)

    df_avaliado = df.withColumn(
        "motivo_rejeicao",
        F.concat_ws(
            ";",
            F.when(cond_nulo, F.lit("campo_nulo")),
            F.when(cond_tipo, F.lit("tipo_invalido")),
            F.when(cond_preco, F.lit("price_invalido")),
        ),
    )

    colunas_originais = ["product_id", "category", "brand", "price", "title"]

    df_rej_regras = df_avaliado.filter(F.col("motivo_rejeicao") != "").select(
        *colunas_originais, "motivo_rejeicao"
    )

    df_validos_regras = df_avaliado.filter(F.col("motivo_rejeicao") == "")

    # 4. product_id_duplicado (desempate determinístico por category, title e hash_linha)
    janela_prod = Window.partitionBy("product_id_cast").orderBy(
        F.col("category").asc(), F.col("title").asc(), F.col("hash_linha").asc()
    )
    df_dedup = df_validos_regras.withColumn("rn", F.row_number().over(janela_prod))

    df_rej_dup = (
        df_dedup.filter(F.col("rn") > 1)
        .withColumn("motivo_rejeicao", F.lit("product_id_duplicado"))
        .select(*colunas_originais, "motivo_rejeicao")
    )

    df_silver = df_dedup.filter(F.col("rn") == 1).select(
        F.col("product_id_cast").alias("product_id"),
        F.trim(F.col("category")).alias("category"),
        F.trim(F.col("brand")).alias("brand"),
        F.col("price_cast").alias("price"),
        F.trim(F.col("title")).alias("title"),
    )

    df_quarentena = df_rej_regras.unionByName(df_rej_dup)
    return df_silver, df_quarentena


def processar_events_silver(
    df_raw: DataFrame, df_products_silver: DataFrame
) -> tuple[DataFrame, DataFrame]:
    """Etapa B: Validação, tipagem, deduplicação e integridade referencial de eventos."""
    df = df_raw.withColumn(
        "hash_linha",
        F.sha2(F.concat_ws("|", *[F.coalesce(F.col(c), F.lit("NULL")) for c in df_raw.columns]), 256),
    )

    df = (
        df.withColumn("user_id_cast", F.col("user_id").cast(LongType()))
        .withColumn("product_id_cast", F.col("product_id").cast(LongType()))
        .withColumn("price_cast", F.col("price").cast(DoubleType()))
        .withColumn("ts_cast", F.col("ts").cast(LongType()))
    )

    # 1. campo_nulo
    cond_nulo = (
        _campo_vazio("event_id")
        | _campo_vazio("user_id")
        | _campo_vazio("product_id")
        | _campo_vazio("event_type")
        | _campo_vazio("price")
        | _campo_vazio("ts")
    )

    # 2. tipo_invalido
    cond_tipo = (
        (~_campo_vazio("user_id") & F.col("user_id_cast").isNull())
        | (~_campo_vazio("product_id") & F.col("product_id_cast").isNull())
        | (~_campo_vazio("price") & F.col("price_cast").isNull())
        | (~_campo_vazio("ts") & F.col("ts_cast").isNull())
    )

    # 3. event_type_invalido
    dominios_validos = ["view", "add_to_cart", "purchase"]
    cond_dominio = ~_campo_vazio("event_type") & ~F.col("event_type").isin(dominios_validos)

    # 4. price_invalido
    cond_preco = F.col("price_cast").isNotNull() & (F.col("price_cast") <= 0)

    df_avaliado = df.withColumn(
        "motivo_rejeicao",
        F.concat_ws(
            ";",
            F.when(cond_nulo, F.lit("campo_nulo")),
            F.when(cond_tipo, F.lit("tipo_invalido")),
            F.when(cond_dominio, F.lit("event_type_invalido")),
            F.when(cond_preco, F.lit("price_invalido")),
        ),
    )

    colunas_originais = ["event_id", "user_id", "product_id", "event_type", "price", "ts"]

    df_rej_regras = df_avaliado.filter(F.col("motivo_rejeicao") != "").select(
        *colunas_originais, "motivo_rejeicao"
    )

    df_validos_regras = df_avaliado.filter(F.col("motivo_rejeicao") == "")

    # 5. event_id_duplicado (desempate determinístico por ts ASC e hash_linha ASC)
    janela_ev = Window.partitionBy("event_id").orderBy(
        F.col("ts_cast").asc(), F.col("hash_linha").asc()
    )
    df_dedup = df_validos_regras.withColumn("rn", F.row_number().over(janela_ev))

    df_rej_dup = (
        df_dedup.filter(F.col("rn") > 1)
        .withColumn("motivo_rejeicao", F.lit("event_id_duplicado"))
        .select(*colunas_originais, "motivo_rejeicao")
    )

    df_unicos = df_dedup.filter(F.col("rn") == 1)

    # 6. product_id_inexistente (integridade referencial contra silver/products)
    df_prods_ids = df_products_silver.select(F.col("product_id").alias("prod_ref_id"))
    df_joined = df_unicos.join(
        df_prods_ids, df_unicos["product_id_cast"] == df_prods_ids["prod_ref_id"], how="left"
    )

    df_rej_fk = (
        df_joined.filter(F.col("prod_ref_id").isNull())
        .withColumn("motivo_rejeicao", F.lit("product_id_inexistente"))
        .select(*colunas_originais, "motivo_rejeicao")
    )

    df_silver = df_joined.filter(F.col("prod_ref_id").isNotNull()).select(
        F.trim(F.col("event_id")).alias("event_id"),
        F.col("user_id_cast").alias("user_id"),
        F.col("product_id_cast").alias("product_id"),
        F.trim(F.col("event_type")).alias("event_type"),
        F.col("price_cast").alias("price"),
        F.col("ts_cast").alias("ts"),
    )

    df_quarentena = df_rej_regras.unionByName(df_rej_dup).unionByName(df_rej_fk)
    return df_silver, df_quarentena


def gerar_camada_gold(
    df_events_silver: DataFrame, df_products_silver: DataFrame
) -> tuple[DataFrame, DataFrame]:
    """Etapa C: Gera as duas tabelas analíticas da camada Gold."""
    df_enriquecido = df_events_silver.join(
        df_products_silver.select("product_id", "category"), on="product_id", how="inner"
    )

    # 1. receita_por_categoria (mesma regra do estágio sql: soma price do evento para purchase)
    df_receita = (
        df_enriquecido.filter(F.col("event_type") == "purchase")
        .groupBy("category")
        .agg(F.round(F.sum("price"), 2).alias("revenue"))
        .orderBy(F.col("revenue").desc(), F.col("category").asc())
    )

    # 2. funil_conversao_categoria
    df_funil = (
        df_enriquecido.groupBy("category")
        .agg(
            F.sum(F.when(F.col("event_type") == "view", 1).otherwise(0)).alias("views"),
            F.sum(F.when(F.col("event_type") == "add_to_cart", 1).otherwise(0)).alias("add_to_cart"),
            F.sum(F.when(F.col("event_type") == "purchase", 1).otherwise(0)).alias("purchases"),
        )
        .withColumn(
            "taxa_conversao",
            F.when(F.col("views") > 0, F.round(F.col("purchases") / F.col("views"), 4)).otherwise(0.0),
        )
        .orderBy(F.col("purchases").desc(), F.col("category").asc())
    )

    return df_receita, df_funil


def main():
    caminhos = ler_parametros()

    spark = (
        SparkSession.builder
        .appName("MercadoFacilETL")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    try:
        df_products_raw, df_events_raw = ler_raw(spark, caminhos["input"])

        total_prod_raw = df_products_raw.count()
        total_ev_raw = df_events_raw.count()

        df_products_silver, df_products_quarentena = processar_products_silver(df_products_raw)
        df_products_silver.cache()

        total_prod_silver = df_products_silver.count()
        total_prod_quar = df_products_quarentena.count()
        assert total_prod_raw == total_prod_silver + total_prod_quar, (
            f"Auditoria products falhou: {total_prod_raw} != {total_prod_silver} + {total_prod_quar}"
        )

        df_events_silver, df_events_quarentena = processar_events_silver(
            df_events_raw, df_products_silver
        )
        df_events_silver.cache()

        total_ev_silver = df_events_silver.count()
        total_ev_quar = df_events_quarentena.count()
        assert total_ev_raw == total_ev_silver + total_ev_quar, (
            f"Auditoria events falhou: {total_ev_raw} != {total_ev_silver} + {total_ev_quar}"
        )

        df_receita, df_funil = gerar_camada_gold(df_events_silver, df_products_silver)

        df_products_silver.write.mode("overwrite").parquet(f"{caminhos['silver']}/products")
        df_events_silver.write.mode("overwrite").parquet(f"{caminhos['silver']}/events")

        df_products_quarentena.write.mode("overwrite").parquet(f"{caminhos['quarentena']}/products")
        df_events_quarentena.write.mode("overwrite").parquet(f"{caminhos['quarentena']}/events")

        df_receita.write.mode("overwrite").parquet(f"{caminhos['gold']}/receita_por_categoria")
        df_funil.write.mode("overwrite").parquet(f"{caminhos['gold']}/funil_conversao_categoria")

        print("=== AUDITORIA CONCLUÍDA COM SUCESSO ===")
        print(f"Products -> Raw: {total_prod_raw} | Silver: {total_prod_silver} | Quarentena: {total_prod_quar}")
        print(f"Events   -> Raw: {total_ev_raw} | Silver: {total_ev_silver} | Quarentena: {total_ev_quar}")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
