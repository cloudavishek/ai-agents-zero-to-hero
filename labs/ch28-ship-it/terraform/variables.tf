variable "kube_context" {
  description = "Which cluster to deploy to (kind names it kind-<cluster name>)"
  type        = string
  default     = "kind-yantra"
}

variable "image_tag" {
  type    = string
  default = "0.1.0"
}

variable "replicas" {
  type    = number
  default = 2
}

variable "yantra_api_key" {
  description = "The key callers send in X-API-Key"
  type        = string
  sensitive   = true
}

variable "llm_api_key" {
  type      = string
  default   = "ollama"
  sensitive = true
}
