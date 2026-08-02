# IAM role for pods to access S3
resource "aws_iam_policy" "pdftools_s3" {
  name        = "${var.cluster_name}-s3-access"
  description = "Allow pods to access S3 bucket"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.pdftools.arn,
          "${aws_s3_bucket.pdftools.arn}/*"
        ]
      }
    ]
  })
}

# Attach policy to node IAM role (simple approach)
resource "aws_iam_role_policy_attachment" "node_s3" {
  policy_arn = aws_iam_policy.pdftools_s3.arn
  role       = module.eks.eks_managed_node_groups["main"].iam_role_name
}
