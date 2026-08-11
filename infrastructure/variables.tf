variable "aws_region" {
  description = "The AWS region to deploy the infrastructure in"
  type        = string
  default     = "us-east-1"
}

variable "db_username" {
  description = "Username for the RDS PostgreSQL instance"
  type        = string
  default     = "dbadmin"
}

variable "db_password" {
  description = "Password for the RDS PostgreSQL instance (Change in production!)"
  type        = string
  sensitive   = true
  default     = "EnterpriseSecureP@ssw0rd!"
}
