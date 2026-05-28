import boto3

sqs = boto3.client(
    "sqs",
    region_name="us-east-1",
    aws_access_key_id="test",
    aws_secret_access_key="test",
    endpoint_url="http://localhost:4566"
)

resp = sqs.create_queue(QueueName="my-queue")
print("Queue URL:", resp["QueueUrl"])
