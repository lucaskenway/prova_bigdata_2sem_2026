import argparse
import glob
import os
import shutil
import sys
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType


def main():
    parser = argparse.ArgumentParser(description="Contagem de eventos via Spark Structured Streaming.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo events.jsonl")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    spark = (
        SparkSession.builder
        .appName("StreamEventCount")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    temp_base = tempfile.mkdtemp(prefix="spark_stream_")
    input_dir = os.path.join(temp_base, "input")
    checkpoint_dir = os.path.join(temp_base, "checkpoint")
    temp_output_dir = os.path.join(temp_base, "output")
    os.makedirs(input_dir, exist_ok=True)

    try:
        shutil.copy2(args.input, os.path.join(input_dir, os.path.basename(args.input)))

        schema = StructType([
            StructField("event_type", StringType(), nullable=True)
        ])

        df_stream = (
            spark.readStream
            .schema(schema)
            .json(input_dir)
        )

        df_contagem = (
            df_stream
            .filter(F.col("event_type").isNotNull())
            .groupBy("event_type")
            .agg(F.count("*").alias("count"))
        )

        def salvar_csv_unico(batch_df, batch_id):
            df_ordenado = (
                batch_df
                .orderBy(F.col("event_type").asc())
                .coalesce(1)
            )
            (
                df_ordenado.write
                .mode("overwrite")
                .option("header", "true")
                .csv(temp_output_dir)
            )
            arquivos_part = glob.glob(os.path.join(temp_output_dir, "part-*.csv"))
            if arquivos_part:
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)
                shutil.move(arquivos_part[0], output_path)

        query = (
            df_contagem.writeStream
            .outputMode("complete")
            .option("checkpointLocation", checkpoint_dir)
            .trigger(availableNow=True)
            .foreachBatch(salvar_csv_unico)
            .start()
        )
        query.awaitTermination()

    except Exception as erro:
        print(f"Erro durante o processamento do stream: {erro}", file=sys.stderr)
        sys.exit(1)
    finally:
        shutil.rmtree(temp_base, ignore_errors=True)
        spark.stop()


if __name__ == "__main__":
    main()
