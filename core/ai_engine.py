import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openai/gpt-oss-20b"


def ask_ai(message):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    }

    response = requests.post(
        API_URL,
        headers=headers,
        json=data
    )

    if response.status_code != 200:
        return f"Error: {response.text}"

    result = response.json()

    return result["choices"][0]["message"]["content"]