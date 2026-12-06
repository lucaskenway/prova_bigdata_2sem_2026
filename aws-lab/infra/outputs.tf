output "bucket_name" {
  description = "Nome do bucket S3 criado para o data lake"
  value       = awscc_s3_bucket.datalake.bucket_name
}

output "glue_database_name" {
  description = "Nome do banco criado no AWS Glue Data Catalog"
  value       = aws_glue_catalog_database.mercadofacil_db.name
}

output "glue_job_name" {
  description = "Nome do AWS Glue Job para execucao via CLI"
  value       = aws_glue_job.etl_job.name
}

output "glue_crawler_name" {
  description = "Nome do AWS Glue Crawler que cataloga a camada Gold"
  value       = aws_glue_crawler.gold_crawler.name
}
