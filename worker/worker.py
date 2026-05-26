import boto3, os, csv, time
import redis
from task_store import set_status

sqs = boto3.client("sqs",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
)
queue_url = os.getenv("SQS_QUEUE_URL")

redis_host = os.getenv("REDIS_HOST", "redis")
redis_port = int(os.getenv("REDIS_PORT", 6379))
r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

def process_csv(file_path, task_id):
    set_status(task_id, "processing")
    total, count, invalid = 0, 0, 0
    try:
        with open(file_path, newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                val = row.get("valor")
                try:
                    num = float(val)
                    total += num
                    count += 1
                except:
                    invalid += 1
        avg = total / count if count > 0 else 0
        print(f"Tarea {task_id}: promedio={avg}, suma={total}, inválidos={invalid}")
        set_status(task_id, "completed")
    except Exception as e:
        print("Error:", e)
        set_status(task_id, "error")

while True:
    msgs = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=1, WaitTimeSeconds=10)
    for msg in msgs.get("Messages", []):
        body = eval(msg["Body"])
        task_id, file_path = body["task_id"], body["file_path"]
        process_csv(file_path, task_id)
        sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"])
    time.sleep(1)
