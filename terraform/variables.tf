variable "environment" {
  description = "Environment name (e.g., dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "call-quality-analysis"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "call-quality-analyzer"
}

variable "ecr_repository_name" {
  description = "Container registry repository name"
  type        = string
  default     = "call-quality-analyzer"
}

variable "storage_bucket" {
  description = "Storage bucket name"
  type        = string
  default     = "call-recordings"
}

variable "database_name" {
  description = "Database name"
  type        = string
}

variable "database_host" {
  description = "Database host"
  type        = string
}

variable "database_user" {
  description = "Database user"
  type        = string
}

variable "database_password" {
  description = "Database password"
  type        = string
  sensitive   = true
}

variable "api_key" {
  description = "API Key for external services"
  type        = string
  sensitive   = true
}
