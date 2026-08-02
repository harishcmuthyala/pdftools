# Terraform Infrastructure

This directory contains Infrastructure as Code for deploying PDF Tools to AWS EKS.

## What Gets Created

- **VPC** - Network infrastructure with public/private subnets
- **EKS Cluster** - Kubernetes control plane (v1.28)
- **Node Group** - 2x t3.medium EC2 instances (auto-scaling 1-4)
- **S3 Bucket** - PDF file storage with 7-day lifecycle
- **ElastiCache Redis** - Job queue (cache.t3.micro)
- **IAM Roles** - Permissions for pods to access S3

## Prerequisites

```bash
# Install Terraform
choco install terraform

# Install AWS CLI
choco install awscli

# Configure AWS credentials
aws configure
```

## Cost Estimate

| Resource | Monthly Cost |
|----------|--------------|
| EKS Control Plane | $72 |
| 2x t3.medium nodes | ~$60 |
| ElastiCache t3.micro | ~$15 |
| S3 + Data Transfer | ~$10 |
| **Total** | **~$157/month** |

## Deployment

### 1. Initialize Terraform

```bash
cd terraform
terraform init
```

### 2. Review Plan

```bash
terraform plan
```

### 3. Create Infrastructure (~20 minutes)

```bash
terraform apply
```

Type `yes` when prompted.

### 4. Get Outputs

```bash
terraform output
```

Save these values - you'll need them for deployment.

### 5. Configure kubectl

```bash
aws eks update-kubeconfig --region us-east-1 --name pdftools
kubectl get nodes
```

## Deploy Application

After infrastructure is ready:

```bash
cd ..
./scripts/deploy.sh
```

Or manually:

```bash
# Update ConfigMap with Terraform outputs
REDIS_ENDPOINT=$(cd terraform && terraform output -raw redis_endpoint)
S3_BUCKET=$(cd terraform && terraform output -raw s3_bucket)

# Deploy
kubectl apply -f k8s/
```

## Customization

### Change Node Size

```bash
# In terraform.tfvars
node_instance_type = "t3.small"  # Smaller/cheaper
node_desired_size  = 3           # More nodes
```

### Change Region

```bash
# In terraform.tfvars
aws_region = "us-west-2"
```

### Enable Terraform Remote State

```bash
# 1. Create S3 bucket for state
aws s3 mb s3://pdftools-terraform-state

# 2. Uncomment backend in provider.tf
# 3. Run:
terraform init -migrate-state
```

## Destroy Infrastructure

**Warning:** This deletes everything!

```bash
terraform destroy
```

## Extending

### Add RDS Database

```hcl
# Create terraform/rds.tf
resource "aws_db_instance" "postgres" {
  identifier        = "${var.cluster_name}-db"
  engine            = "postgres"
  instance_class    = "db.t3.micro"
  allocated_storage = 20
  # ...
}
```

### Add CloudWatch Monitoring

```hcl
# Create terraform/monitoring.tf
resource "aws_cloudwatch_log_group" "eks" {
  name              = "/aws/eks/${var.cluster_name}"
  retention_in_days = 7
}
```

### Add Auto-Scaling

```hcl
# In eks.tf, add to node group:
scaling_config {
  desired_size = 2
  max_size     = 10
  min_size     = 1
}
```

## Troubleshooting

### Terraform Init Fails

```bash
# Clear cache
rm -rf .terraform
rm .terraform.lock.hcl
terraform init
```

### AWS Credentials Issues

```bash
aws sts get-caller-identity
# Should show your account ID
```

### EKS Cluster Not Accessible

```bash
# Update kubeconfig
aws eks update-kubeconfig --region us-east-1 --name pdftools

# Test
kubectl get nodes
```

### Terraform State Locked

```bash
# Force unlock (use carefully!)
terraform force-unlock <LOCK_ID>
```

## Architecture Diagram

```
┌─────────────────────────────────────────────┐
│ VPC (10.0.0.0/16)                           │
│                                             │
│  ┌────────────────┐   ┌────────────────┐   │
│  │ Public Subnet  │   │ Public Subnet  │   │
│  │ 10.0.101.0/24  │   │ 10.0.102.0/24  │   │
│  │                │   │                │   │
│  │  NAT Gateway   │   │                │   │
│  └────────┬───────┘   └────────────────┘   │
│           │                                 │
│  ┌────────┴───────┐   ┌────────────────┐   │
│  │ Private Subnet │   │ Private Subnet │   │
│  │ 10.0.1.0/24    │   │ 10.0.2.0/24    │   │
│  │                │   │                │   │
│  │  EKS Nodes     │   │  EKS Nodes     │   │
│  │  ElastiCache   │   │                │   │
│  └────────────────┘   └────────────────┘   │
│                                             │
└─────────────────────────────────────────────┘
        │                   │
        └─────────┬─────────┘
                  │
           ┌──────▼──────┐
           │  EKS Control│
           │    Plane    │
           └─────────────┘
                  │
           ┌──────▼──────┐
           │  S3 Bucket  │
           └─────────────┘
```

## Module Sources

- **VPC**: [terraform-aws-modules/vpc/aws](https://registry.terraform.io/modules/terraform-aws-modules/vpc/aws)
- **EKS**: [terraform-aws-modules/eks/aws](https://registry.terraform.io/modules/terraform-aws-modules/eks/aws)

These are well-maintained, production-ready modules.
