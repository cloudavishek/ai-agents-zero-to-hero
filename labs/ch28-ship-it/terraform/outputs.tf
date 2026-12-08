output "try_it" {
  value = "curl -H 'X-API-Key: <your key>' -H 'Content-Type: application/json' -d '{\"question\": \"Which store has the most refunds?\"}' http://localhost:8080/ask"
}
