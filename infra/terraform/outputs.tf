output "docs_bucket" {
  value = aws_s3_bucket.docs.bucket
}

output "merchants_table" {
  value = aws_dynamodb_table.merchants.name
}

output "transactions_table" {
  value = aws_dynamodb_table.transactions.name
}

output "risk_events_table" {
  value = aws_dynamodb_table.risk_events.name
}
