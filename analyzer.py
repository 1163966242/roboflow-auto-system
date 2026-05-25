import cv2
import numpy as np
from PIL import Image
from PIL.ExifTags import TAGS

def resolution_label(w, h):
    m = max(w, h)
    if m >= 3840:
        return "4K"
    elif m >= 2560:
        return "2K"
    elif m >= 1920:
        return "1080p"
    elif m >= 1280:
        return "720p"
    else:
        return "low"

def analyze_image(path):
    img = Image.open(path)
    width, height = img.size
    resolution = resolution_label(width, height)

    gray = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    sharp_val = cv2.Laplacian(gray, cv2.CV_64F).var()

    img_cv = cv2.imread(path)
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    bright_val = np.mean(hsv[:,:,2])

    if sharp_val < 100:
        sharpness = "blurry"
    elif sharp_val < 300:
        sharpness = "normal"
    else:
        sharpness = "sharp"

    if bright_val < 50:
        exposure = "underexposed"
    elif bright_val > 180:
        exposure = "overexposed"
    else:
        exposure = "normal"

    device = "unknown"
    try:
        exif = img._getexif()
        if exif:
            for tag, value in exif.items():
                if TAGS.get(tag) == "Model":
                    device = str(value)
    except:
        pass

    return [
        f"resolution:{resolution}",
        f"sharpness:{sharpness}",
        f"exposure:{exposure}",
        f"device:{device}"
    ]
