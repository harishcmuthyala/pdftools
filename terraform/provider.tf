terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Optional: Store state in S3 (comment out for now, enable later)
  # backend "s3" {
  #   bucket = "pdftools-terraform-state"
  #   key    = "eks/terraform.tfstate"
  #   region = "us-east-1"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "pdftools"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
