variable "bucket_name" {
  description = "Nome unico global do bucket S3 para o data lake"
  type        = string
}

variable "lab_role_arn" {
  description = "ARN da IAM Role pre-existente (LabRole) no AWS Learner Lab"
  type        = string
}

variable "project_prefix" {
  description = "Prefixo padrao para nomear os recursos do projeto"
  type        = string
  default     = "mercadofacil"
}
