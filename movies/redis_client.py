import redis
import os

from dotenv import load_dotenv

load_dotenv()
url=os.getenv("REDIS_URL")
print(url)
redis_client = redis.from_url(
    url,
    decode_responses=True
)