import requests
import os

def download_image(url, path):
    r = requests.get(url)
    with open(path, "wb") as f:
        f.write(r.content)
