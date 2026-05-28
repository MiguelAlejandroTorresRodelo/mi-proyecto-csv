import boto3
import csv
import time
import redis
import os
import json
import sys
import traceback

# Config desde entorno
SQS_ENDPOINT = os.getenv("SQS_ENDPOINT", "http://elasticmq:9324")
QUEUE_URL = os.getenv("SQS_QUEUE_URL", "http://elasticmq:9324/000000000000/my-queue")
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "test")

# Cliente SQS
sqs = boto3.client(
    "sqs",
    endpoint_url=SQS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
)

# Cliente Redis
r = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

def set_status(task_id, status):
    r.set(task_id, status)

def get_status(task_id):
    return r.get(task_id)

def ensure_queue_exists(queue_url):
    try:
        sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=["QueueArn"])
        return queue_url
    except Exception:
        try:
            queue_name = queue_url.rstrip("/").split("/")[-1]
            resp = sqs.create_queue(QueueName=queue_name)
            return resp["QueueUrl"]
        except Exception as e:
            print("No se pudo crear/verificar la cola:", e, file=sys.stderr)
            raise

def process_csv(file_path, task_id):
    set_status(task_id, "processing")
    total, count, invalid = 0.0, 0, 0
    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(file_path, newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Buscar cualquier columna numérica (prioridad: valor, cantidad, nota, temperatura)
                val = None
                for col in ["valor", "cantidad", "nota", "temperatura"]:
                    if col in row:
                        val = row[col]
                        break
                if val is None or val == "":
                    invalid += 1
                    continue
                try:
                    num = float(val)
                    total += num
                    count += 1
                except ValueError:
                    invalid += 1

        avg = total / count if count > 0 else 0
        print(f"Tarea {task_id}: promedio={avg}, suma={total}, inválidos={invalid}")
        set_status(task_id, "completed")
    except Exception as e:
        print("Error procesando CSV:", e)
        traceback.print_exc()
        set_status(task_id, "error")

def main_loop():
    try:
        actual_queue_url = ensure_queue_exists(QUEUE_URL)
    except Exception:
        print("Fallo al asegurar la cola. Saliendo.", file=sys.stderr)
        sys.exit(1)

    print(f"Worker listo. Escuchando cola: {actual_queue_url}")
    while True:
        try:
            msgs = sqs.receive_message(QueueUrl=actual_queue_url, MaxNumberOfMessages=1, WaitTimeSeconds=10)
            for msg in msgs.get("Messages", []):
                try:
                    body = msg.get("Body", "")
                    payload = json.loads(body)
                    task_id = payload.get("task_id")
                    file_path = payload.get("file_path")
                    if not task_id or not file_path:
                        print("Mensaje inválido", payload, file=sys.stderr)
                        sqs.delete_message(QueueUrl=actual_queue_url, ReceiptHandle=msg["ReceiptHandle"])
                        continue

                    process_csv(file_path, task_id)
                    sqs.delete_message(QueueUrl=actual_queue_url, ReceiptHandle=msg["ReceiptHandle"])
                except Exception as e:
                    print("Error procesando mensaje:", e, file=sys.stderr)
                    traceback.print_exc()
                    sqs.delete_message(QueueUrl=actual_queue_url, ReceiptHandle=msg["ReceiptHandle"])
            time.sleep(1)
        except Exception as e:
            print("Error en receive_message:", e, file=sys.stderr)
            traceback.print_exc()
            time.sleep(5)

if __name__ == "__main__":
    main_loop()
