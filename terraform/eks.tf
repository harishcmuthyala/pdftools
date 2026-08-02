# EKS Cluster Module - Simple, extensible
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 19.0"

  cluster_name    = var.cluster_name
  cluster_version = var.cluster_version

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  # Cluster access
  cluster_endpoint_public_access = true

  # Managed node group
  eks_managed_node_groups = {
    main = {
      name           = "${var.cluster_name}-node-group"
      instance_types = [var.node_instance_type]

      min_size     = var.node_min_size
      max_size     = var.node_max_size
      desired_size = var.node_desired_size

      # Disk size
      disk_size = 30

      # Labels
      labels = {
        Environment = var.environment
        NodeGroup   = "main"
      }

      # Tags
      tags = {
        NodeGroup = "main"
      }
    }
  }

  # Cluster access entry for current user
  enable_cluster_creator_admin_permissions = true
}
