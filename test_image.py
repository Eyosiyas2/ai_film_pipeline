import os
import requests
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

# Use the fast free model
MODEL = "@cf/black-forest-labs/flux-1-schnell"   # or flux-2-klein-4b if available

prompt = "Cinematic wide establishing shot of a small rural Ethiopian village at golden hour, dusty path, traditional thatched houses, distant mountains, warm soft golden light, realistic, highly detailed"

url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL}"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
}

# For flux-1-schnell (JSON style)
data = {
    "prompt": prompt,
    "steps": 4
}

print("Generating first image... please wait")
response = requests.post(url, headers=headers, json=data)

if response.status_code == 200:
    result = response.json()
    # The image is usually returned as base64
    image_b64 = result.get("result", {}).get("image")
    
    if image_b64:
        import base64
        Path("outputs").mkdir(exist_ok=True)
        with open("outputs/01_village.jpg", "wb") as f:
            f.write(base64.b64decode(image_b64))
        print("✅ Success! Image saved → outputs/01_village.jpg")
    else:
        print("Response:", result)
else:
    print("❌ Error:", response.status_code, response.text)