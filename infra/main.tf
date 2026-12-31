provider "aws" {
  region = "ap-south-1"
}

terraform {
  backend "local" {
    path = "/var/lib/jenkins/tfstate/rds.tfstate"
  }
}

variable "db_password" {
  type      = string
  sensitive = true
}

data "aws_vpc" "default" {
  default = true
}

resource "aws_security_group" "backend" {
  name   = "backend-sg"
  vpc_id = data.aws_vpc.default.id
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "db" {
  name   = "db-sg"
  vpc_id = data.aws_vpc.default.id
  ingress {
    from_port       = 3306
    to_port         = 3306
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }
}

resource "aws_db_instance" "mysql" {
  identifier              = "ecommerce-db"
  engine                  = "mysql"
  engine_version          = "8.4"
  instance_class          = "db.t4g.micro"
  allocated_storage       = 20
  storage_type            = "gp3"
  db_name                 = "ecommerce"
  username                = "appadmin"
  password                = var.db_password
  availability_zone       = "ap-south-1a"
  vpc_security_group_ids  = [aws_security_group.db.id]
  publicly_accessible     = false
  backup_retention_period = 1
  skip_final_snapshot     = true
  deletion_protection     = true
}

output "db_endpoint" {
  value = aws_db_instance.mysql.address
}