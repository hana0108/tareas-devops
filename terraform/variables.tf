variable "cluster_name" {
  description = "Nombre del clúster kind (el contexto de kubectl será kind-<nombre>)"
  type        = string
  default     = "tareas"
}

variable "node_image" {
  description = "Imagen de nodo de kind (versión de Kubernetes), fijada con digest"
  type        = string
  default     = "kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed"
}

variable "worker_count" {
  description = "Cantidad de nodos worker"
  type        = number
  default     = 2

  validation {
    condition     = var.worker_count >= 1 && var.worker_count <= 4
    error_message = "worker_count debe estar entre 1 y 4."
  }
}
