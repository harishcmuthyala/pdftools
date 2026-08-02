#!/bin/bash
# Deployment script for EKS

set -e

echo "🚀 Deploying PDF Tools to EKS..."

# Get Terraform outputs
CLUSTER_NAME=$(cd terraform && terraform output -raw cluster_name)
AWS_REGION=$(cd terraform && terraform output -raw cluster_region)
S3_BUCKET=$(cd terraform && terraform output -raw s3_bucket)
REDIS_ENDPOINT=$(cd terraform && terraform output -raw redis_endpoint)
REDIS_PORT=$(cd terraform && terraform output -raw redis_port)
ECR_REGISTRY=$(aws sts get-caller-identity --query Account --output text).dkr.ecr.${AWS_REGION}.amazonaws.com

echo "📋 Configuration:"
echo "  Cluster: $CLUSTER_NAME"
echo "  Region: $AWS_REGION"
echo "  S3: $S3_BUCKET"
echo "  Redis: $REDIS_ENDPOINT:$REDIS_PORT"

# Configure kubectl
echo "🔧 Configuring kubectl..."
aws eks update-kubeconfig --region $AWS_REGION --name $CLUSTER_NAME

# Create namespace
echo "📦 Creating namespace..."
kubectl apply -f k8s/namespace.yaml

# Update ConfigMap with actual values
echo "⚙️  Updating ConfigMap..."
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: ConfigMap
metadata:
  name: pdftools-config
  namespace: pdftools
data:
  REDIS_URL: "redis://${REDIS_ENDPOINT}:${REDIS_PORT}/0"
  S3_BUCKET: "${S3_BUCKET}"
  S3_ENDPOINT_URL: ""
  AWS_REGION: "${AWS_REGION}"
  MAX_UPLOAD_BYTES: "52428800"
  MAX_FILES_PER_JOB: "20"
  MAX_PAGES: "2000"
  JOB_TTL_SECONDS: "3600"
  DOWNLOAD_URL_TTL: "900"
EOF

# Update deployments with ECR image references
echo "🐳 Deploying services..."

# Web
sed "s|image: PLACEHOLDER|image: ${ECR_REGISTRY}/pdftools-web:latest|g" k8s/web.yaml | kubectl apply -f -

# Workers
sed "s|image: PLACEHOLDER|image: ${ECR_REGISTRY}/pdftools-worker-light:latest|g" k8s/workers.yaml | kubectl apply -f -

# Wait for deployments
echo "⏳ Waiting for deployments..."
kubectl rollout status deployment/web -n pdftools
kubectl rollout status deployment/worker-light -n pdftools
kubectl rollout status deployment/worker-heavy -n pdftools

# Get LoadBalancer URL
echo ""
echo "✅ Deployment complete!"
echo ""
echo "🌐 Getting service URL..."
kubectl get svc web -n pdftools

echo ""
echo "📊 Pod status:"
kubectl get pods -n pdftools

echo ""
echo "🎉 Done! Access your API at the LoadBalancer EXTERNAL-IP above."
