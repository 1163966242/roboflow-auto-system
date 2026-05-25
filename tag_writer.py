import requests
from config import BASE_URL, API_KEY

def add_tag(image_id, tag):
    url = f"{BASE_URL}/{image_id}/tags?api_key={API_KEY}"
    r = requests.post(url, json={"tag": tag})
    return r.status_code == 200
