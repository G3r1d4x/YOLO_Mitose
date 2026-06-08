@echo off

cd /d "%~dp0"

docker compose build --no-cache
docker compose up -d

docker ps

docker logs yolo_mitosis_dock -f --tail 30
