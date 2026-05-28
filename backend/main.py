from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uuid
import boto3
import json
import asyncio
import os
from task_store import set_status, get_status

app = FastAPI()

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite todas las origins (para desarrollo)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Config desde entorno
SQS_ENDPOINT = os.getenv("SQS_ENDPOINT", "http://elasticmq:9324")
QUEUE_URL = os.getenv("SQS_QUEUE_URL", "http://elasticmq:9324/000000000000/my-queue")
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "test")

sqs = boto3.client(
    "sqs",
    endpoint_url=SQS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
)

DATA_DIR = "/data"
os.makedirs(DATA_DIR, exist_ok=True)

@app.post("/upload-csv/")
async def upload_csv(file: UploadFile):
    task_id = str(uuid.uuid4())
    filepath = os.path.join(DATA_DIR, f"{task_id}.csv")
    with open(filepath, "wb") as f:
        f.write(await file.read())
    set_status(task_id, "pending")
    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps({"task_id": task_id, "file_path": filepath})
    )
    return {"task_id": task_id}

@app.get("/task-status/{task_id}")
async def task_status(task_id: str):
    async def event_generator():
        while True:
            status = get_status(task_id)
            if status:
                yield f"data: {status}\n\n"
                if status in ["completed", "error"]:
                    break
            await asyncio.sleep(1)
    return StreamingResponse(event_generator(), media_type="text/event-stream")
