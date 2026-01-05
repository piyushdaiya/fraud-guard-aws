provider "aws" {
  region = "us-east-1"
}

resource "aws_kinesis_stream" "fraud_stream" {
  name             = "transaction-stream"
  shard_count      = 2
  retention_period = 24
}

resource "aws_elasticache_cluster" "feature_store" {
  cluster_id           = "fraud-feature-store"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  port                 = 6379
}

resource "aws_s3_bucket" "drift_logs" {
  bucket = "fraud-detection-monitoring-logs"
}