# Arquitetura Local para Deploy

## Contenedores
- **API**: imagem Python/FastAPI definida em ackend/Dockerfile.
- **Redis**: cache opcional (placeholder).
- **Nginx**: reverse proxy para desenvolvimento local.

Execute tudo com docker-compose up --build.

## Kubernetes (Preparacao)
Manifestos em k8s/ definem namespace, deployment, service, ingress, redis e PVC.
A imagem egistry.example.com/code4cancer/api:latest deve ser atualizada conforme o registry real.

## CI/CD
O Jenkinsfile contem pipeline declarativo para build/test/push/deploy. Ajuste credenciais (egistry-credentials, kubeconfig) e REGISTRY.

## Datalake e ML
Pastas datalake/ (bronze/silver/gold) e ml/ preparados para ingestao futura.

## Proximos Passos
1. Ajustar variaveis de ambiente em ConfigMap/Secret (Kubernetes).
2. Integrar Redis e datalake conforme novos requisitos.
3. Configurar monitoramento (Prometheus/Grafana) e logging centralizado.
