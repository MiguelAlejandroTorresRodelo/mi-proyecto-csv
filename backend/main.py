from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import StreamingResponse
import uuid, boto3, os
from task_store import set_status, get_status

app = FastAPI()

sqs = boto3.client("sqs",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
)
queue_url = os.getenv("SQS_QUEUE_URL")

@app.post("/upload-csv/")
async def upload_csv(file: UploadFile):
    task_id = str(uuid.uuid4())
    filepath = f"/tmp/{task_id}.csv"
    with open(filepath, "wb") as f:
        f.write(await file.read())

    set_status(task_id, "pending")

    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=str({"task_id": task_id, "file_path": filepath})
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
    return StreamingResponse(event_generator(), media_type="text/event-stream")
