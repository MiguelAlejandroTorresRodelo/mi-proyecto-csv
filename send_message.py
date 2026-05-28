import boto3

sqs = boto3.client(
    "sqs",
    region_name="us-east-1",
    aws_access_key_id="test",
    aws_secret_access_key="test",
    endpoint_url="http://localhost:4566"
)

queue_url = "http://localhost:4566/000000000000/my-queue"

resp = sqs.send_message(
    QueueUrl=queue_url,
    MessageBody=str({"task_id": "test123", "file_path": "/tmp/test.csv"})
)
print("MessageId:", resp["MessageId"])
