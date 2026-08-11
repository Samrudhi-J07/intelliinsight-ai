terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC setup (simplified for brevity)
resource "aws_vpc" "enterprise_vpc" {
  cidr_block = "10.0.0.0/16"
  enable_dns_hostnames = true
  tags = {
    Name = "IntelliInsight-VPC"
  }
}

# EC2 Instance for Docker Compose deployment
resource "aws_instance" "app_server" {
  ami           = "ami-0c7217cdde317cfec" # Ubuntu 22.04 LTS (us-east-1 example)
  instance_type = "t3.medium" # Need medium for ML tasks
  
  tags = {
    Name = "IntelliInsight-App-Server"
  }
  
  user_data = <<-EOF
              #!/bin/bash
              apt-get update
              apt-get install -y docker.io docker-compose
              systemctl start docker
              systemctl enable docker
              EOF
}

# RDS PostgreSQL Database (Production DB)
resource "aws_db_instance" "postgres" {
  identifier           = "intelliinsight-db"
  allocated_storage    = 20
  engine               = "postgres"
  engine_version       = "15.3"
  instance_class       = "db.t3.micro"
  username             = var.db_username
  password             = var.db_password
  skip_final_snapshot  = true
}
