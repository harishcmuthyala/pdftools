# S3 bucket for PDF storage
resource "aws_s3_bucket" "pdftools" {
  bucket = "${var.cluster_name}-storage-${var.environment}"

  tags = {
    Name = "PDF Tools Storage"
  }
}

resource "aws_s3_bucket_versioning" "pdftools" {
  bucket = aws_s3_bucket.pdftools.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "pdftools" {
  bucket = aws_s3_bucket.pdftools.id

  rule {
    id     = "cleanup-old-files"
    status = "Enabled"

    expiration {
      days = 7  # Delete files older than 7 days
    }
  }
}

# Block public access
resource "aws_s3_bucket_public_access_block" "pdftools" {
  bucket = aws_s3_bucket.pdftools.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
