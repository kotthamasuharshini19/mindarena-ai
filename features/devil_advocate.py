import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


def generate_devil_prompt(opinion):

    return f"""
You are the Devil's Advocate feature of MindArena AI.

User opinion:
"{opinion}"

Challenge the opinion respectfully and logically.

Give a SHORT response in simple English.

Use exactly these headings:

⚔️ Counter-Argument

Write 2 short sentences.

🔍 Weak Points

• Give 3 short bullet points.

🧠 Think Again

Write 2 short sentences.

💡 Final Thought

Write 1 short sentence.

Rules:
- Maximum 120 words.
- Simple English.
- Short sentences.
- No long paragraphs.
- Be logical and practical.
- Do not insult the user.
- Do not blindly disagree.
"""


def ask_devil_advocate(opinion):

    if not OPENROUTER_API_KEY:
        return "❌ OpenRouter API key not found. Check your .env file."

    prompt = generate_devil_prompt(opinion)

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=60
        )

        if response.status_code != 200:
            return f"❌ OpenRouter Error: {response.text}"

        result = response.json()

        return result["choices"][0]["message"]["content"]

    except Exception as e:

        return f"❌ Error: {str(e)}"