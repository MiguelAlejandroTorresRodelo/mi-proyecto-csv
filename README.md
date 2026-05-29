# Procesador CSV Cloud Native

## Arquitectura
- **Frontend:** HTML/CSS/JS puro con Drag & Drop
- **Backend:** FastAPI (asíncrono)
- **Cola de mensajes:** ElasticMQ (compatible con AWS SQS)
- **Workers:** 3 contenedores Docker procesando en paralelo
- **Estado:** Redis para almacenamiento compartido
- **Actualizaciones:** Server-Sent Events (SSE)

## Requisitos previos
- Docker y Docker Compose
- Python 3.10+
- AWS CLI (opcional, para pruebas)

## Instalación y ejecución

### 1. Clonar el repositorio
```bash
git clone <tu-repo-url>
cd mi-proyecto-csv


