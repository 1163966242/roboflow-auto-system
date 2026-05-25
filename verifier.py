import requests
from config import BASE_URL, API_KEY

def verify_tags(image_id, expected_tags):
    url = f"{BASE_URL}/{image_id}?api_key={API_KEY}"
    r = requests.get(url)
    data = r.json()
    current_tags = data.get("tags", [])
    return all(t in current_tags for t in expected_tags)
