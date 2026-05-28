import redis

r = redis.Redis(host="redis", port=6379, decode_responses=True)

def set_status(task_id: str, status: str):
    r.set(task_id, status)

def get_status(task_id: str):
    return r.get(task_id)
