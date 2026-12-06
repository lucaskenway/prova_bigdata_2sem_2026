resource "awscc_s3_bucket" "datalake" {
  bucket_name = var.bucket_name

  public_access_block_configuration = {
    block_public_acls       = true
    block_public_policy     = true
    ignore_public_acls      = true
    restrict_public_buckets = true
  }
}

resource "null_resource" "esvazia_bucket" {
  triggers = {
    bucket_name = awscc_s3_bucket.datalake.bucket_name
  }

  provisioner "local-exec" {
    when    = destroy
    command = "aws s3 rm s3://${self.triggers.bucket_name} --recursive"
  }
}

resource "aws_glue_catalog_database" "mercadofacil_db" {
  name = "${var.project_prefix}_db"
}

resource "aws_s3_object" "script_etl" {
  bucket = awscc_s3_bucket.datalake.bucket_name
  key    = "scripts/etl_mercadofacil.py"
  source = "${path.module}/../job/etl_mercadofacil.py"
  etag   = filemd5("${path.module}/../job/etl_mercadofacil.py")
}

resource "aws_glue_job" "etl_job" {
  name              = "${var.project_prefix}-etl-job"
  role_arn          = var.lab_role_arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 15

  command {
    name            = "glueetl"
    script_location = "s3://${awscc_s3_bucket.datalake.bucket_name}/${aws_s3_object.script_etl.key}"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"    = "python"
    "--INPUT_PATH"      = "s3://${awscc_s3_bucket.datalake.bucket_name}/raw"
    "--SILVER_PATH"     = "s3://${awscc_s3_bucket.datalake.bucket_name}/silver"
    "--GOLD_PATH"       = "s3://${awscc_s3_bucket.datalake.bucket_name}/gold"
    "--QUARANTINE_PATH" = "s3://${awscc_s3_bucket.datalake.bucket_name}/quarentena"
  }
}

resource "aws_glue_crawler" "gold_crawler" {
  name          = "${var.project_prefix}-gold-crawler"
  database_name = aws_glue_catalog_database.mercadofacil_db.name
  role          = var.lab_role_arn

  s3_target {
    path = "s3://${awscc_s3_bucket.datalake.bucket_name}/gold/"
  }
}
