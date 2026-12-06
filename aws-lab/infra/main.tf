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
