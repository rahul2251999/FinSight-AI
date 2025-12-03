terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.region
}

locals {
  project = var.project
}

resource "aws_s3_bucket" "docs" {
  bucket = "${local.project}-docs"
}

resource "aws_dynamodb_table" "merchants" {
  name         = "${local.project}-merchants"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "merchant_id"

  attribute {
    name = "merchant_id"
    type = "S"
  }
}

resource "aws_dynamodb_table" "transactions" {
  name         = "${local.project}-transactions"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "merchant_id"
  range_key    = "txn_date"

  attribute {
    name = "merchant_id"
    type = "S"
  }

  attribute {
    name = "txn_date"
    type = "S"
  }
}

resource "aws_dynamodb_table" "risk_events" {
  name         = "${local.project}-risk-events"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "event_id"

  attribute {
    name = "event_id"
    type = "S"
  }
}

# Placeholders for OpenSearch, ECS, Cognito, SageMaker IAM; add detailed config as needed.
