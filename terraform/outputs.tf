output "cluster_name" {
  description = "Nombre del clúster creado"
  value       = kind_cluster.tareas.name
}

output "kubectl_context" {
  description = "Contexto que debes usar con kubectl"
  value       = "kind-${kind_cluster.tareas.name}"
}

output "api_endpoint" {
  description = "URL del API server de Kubernetes"
  value       = kind_cluster.tareas.endpoint
}
