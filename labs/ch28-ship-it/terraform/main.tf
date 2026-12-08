# Chapter 28: the same deployment, as code. Terraform asks Helm to install the chart
# into your kind cluster, and creates the secret from a variable (never from a file in git).
#   terraform init
#   terraform apply -var="yantra_api_key=$(python -c 'import secrets; print(secrets.token_urlsafe(24))')"
terraform {
  required_version = ">= 1.6"
  required_providers {
    helm       = { source = "hashicorp/helm", version = "~> 3.0" }
    kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.38" }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = var.kube_context
}

provider "helm" {
  kubernetes = {
    config_path    = "~/.kube/config"
    config_context = var.kube_context
  }
}

resource "kubernetes_namespace_v1" "yantra" {
  metadata { name = "yantra" }
}

resource "kubernetes_secret_v1" "yantra" {
  metadata {
    name      = "yantra-secrets"
    namespace = kubernetes_namespace_v1.yantra.metadata[0].name
  }
  data = {
    YANTRA_API_KEY = var.yantra_api_key
    LLM_API_KEY    = var.llm_api_key
  }
}

resource "helm_release" "yantra" {
  name      = "yantra"
  namespace = kubernetes_namespace_v1.yantra.metadata[0].name
  chart     = "${path.module}/../chart/yantra"
  set = [
    { name = "image.tag", value = var.image_tag },
    { name = "replicaCount", value = tostring(var.replicas) },
  ]
  depends_on = [kubernetes_secret_v1.yantra]
}
