import json
import requests
from openrouter_config import OPENROUTER_BASE_URL, DEFAULT_CHAT_MODEL, get_openrouter_api_key

response = requests.post(
  url=f"{OPENROUTER_BASE_URL}/chat/completions",
  headers={
    "Authorization": f"Bearer {get_openrouter_api_key()}",
    "Content-Type": "application/json",
  },
  data=json.dumps({
    "model": DEFAULT_CHAT_MODEL,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "What is in this image?"
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "https://live.staticflickr.com/3851/14825276609_098cac593d_b.jpg"
            }
          }
        ]
      }
    ]
  }),
  timeout=30,
)

print(response.status_code)
print(response.json())