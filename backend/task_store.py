import redis
import os

redis_host = os.getenv("REDIS_HOST", "redis")
redis_port = int(os.getenv("REDIS_PORT", 6379))
r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

def set_status(task_id: str, status: str):
    r.set(task_id, status)

def get_status(task_id: str):
    return r.get(task_id)
