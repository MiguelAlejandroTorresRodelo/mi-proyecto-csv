#!/usr/bin/env bash
set -e

ENDPOINT="http://localhost:4566"
REGION="us-east-1"
QUEUE_NAME="my-queue"

echo "Esperando a que LocalStack responda..."
for i in {1..30}; do
  if curl -s ${ENDPOINT}/_localstack/health >/dev/null 2>&1; then
    echo "LocalStack responde"
    break
  fi
  echo "esperando... ($i)"
  sleep 2
done

echo "Creando cola SQS ${QUEUE_NAME}..."
aws --endpoint-url=${ENDPOINT} --region ${REGION} sqs create-queue --queue-name ${QUEUE_NAME}
echo "Listando colas..."
aws --endpoint-url=${ENDPOINT} --region ${REGION} sqs list-queues

