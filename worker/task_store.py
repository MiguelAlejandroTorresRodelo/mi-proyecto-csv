import redis
import time
import os

def get_redis():
    host = os.getenv("REDIS_HOST", "redis")
    port = int(os.getenv("REDIS_PORT", 6379))
    for _ in range(10):
        try:
            r = redis.Redis(host=host, port=port, decode_responses=True)
            r.ping()
            return r
        except:
            time.sleep(1)
    raise Exception("No se pudo conectar a Redis")

r = get_redis()

def set_status(task_id: str, status: str):
    r.set(task_id, status)

def get_status(task_id: str):
    return r.get(task_id)