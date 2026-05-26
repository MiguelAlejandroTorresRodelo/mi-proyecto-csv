# Proyecto Cloud Native CSV

## Arquitectura
- **Frontend**: HTML/CSS/JS simple.
- **Backend**: FastAPI con endpoints `/upload-csv/` y `/task-status/{task_id}`.
- **Cola**: AWS SQS (real o Localstack).
- **Workers**: 3 contenedores que procesan CSV y actualizan estado en Redis.
- **Redis**: almacén compartido de estados.

## Levantar localmente
```bash
docker-compose up --build
