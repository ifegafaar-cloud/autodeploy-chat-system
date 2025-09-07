variable "aws_region" {
  type = string
}

variable "instance_type" {
  type = string
}

variable "key_name" {
  type    = string
  default = ""
}

variable "repo_url" {
  type = string
}

variable "app_type" {
  type = string
}

variable "start_hint" {
  type = string
}

variable "env_file" {
  type = string
}

variable "http_port" {
  type    = number
  default = 80
}
