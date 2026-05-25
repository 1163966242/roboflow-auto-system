import os
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("ROBOFLOW_API_KEY", "")
WORKSPACE = os.getenv("ROBOFLOW_WORKSPACE", "")
PROJECT = os.getenv("ROBOFLOW_PROJECT", "")

BASE_URL = f"https://api.roboflow.com/{WORKSPACE}/{PROJECT}"
TEMP_DIR = "temp_images"

MAX_RETRY = 3
SLEEP_PER_TAG = 0.1
SLEEP_PER_PAGE = 1
# 网络请求间隔时间（秒），用于避免请求过于频繁
SLEEP_TIME = 1.0  # 你可以根据需要调整这个值
# 每次获取图像的数量
BATCH_SIZE = 100  # 你可以根据需要调整这个值