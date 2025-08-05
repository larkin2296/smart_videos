import redis
import os

# ========== 连接对象 ==========
pool = redis.ConnectionPool(
    host=os.environ.get('REDIS_HOST'),
    port=os.environ.get('REDIS_PORT'),
    username=os.environ.get('REDIS_USER'),
    password=os.environ.get('REDIS_PASSWORD'),
    db=os.environ.get('REDIS_DB'),
    decode_responses=True  # 自动解码为str
)
rds = redis.Redis(connection_pool=pool)

# ========== 公共方法 ==========

def redis_set(key, value, expire=None):
    """
    写入Redis
    :param key: redis key
    :param value: 要存储的值(str/int/float/可json序列化)
    :param expire: 有效期，秒（可选）
    """
    try:
        if expire:
            rds.set(key, value, ex=expire)
        else:
            rds.set(key, value)
        return True
    except Exception as e:
        print(f"[Redis-Set] Error: {e}")
        return False

def redis_get(key):
    """
    读取Redis
    :param key: redis key
    :return: value (str) 或 None
    """
    try:
        return rds.get(key)
    except Exception as e:
        print(f"[Redis-Get] Error: {e}")
        return None

# ========== 示例 ==========

if __name__ == "__main__":
    print("Set:", redis_set("hello", "world", expire=60))
    print("Get:", redis_get("hello"))
