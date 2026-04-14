#!/usr/bin/env bash
set -e

echo "🚀 Деплой Неокортекса v12.0..."
cp .env.example .env
docker compose -f docker-compose.yml up -d neo4j weaviate
echo "✅ Инфраструктура поднята"

docker build -t ghcr.io/$(echo $GITHUB_REPOSITORY | tr '[:upper:]' '[:lower:]')/neocortex-agent:latest .
echo "✅ Образ собран"

# Раскомментируйте нужный блок:
# kubectl apply -f k8s/
# gcloud run deploy neocortex-api --source . --platform managed --allow-unauthenticated --use-http2 --websocket

echo "🌐 Агент доступен. Проверьте: curl https://api.yourdomain.com/health"