import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "openai/gpt-4o-mini"


def generate_revision(topic):

    prompt = f"""
You are MindArena AI Smart Revision.

Topic: {topic}

Create a short revision card and a multiple-choice quiz.

Return ONLY JSON.
Do not use markdown.
Do not use ```.

Use EXACTLY this format:

{{
    "key_points": [
        "point 1",
        "point 2",
        "point 3"
    ],
    "remember": "simple memory tip",
    "quiz": "one short multiple choice question",
    "options": [
        "A) option one",
        "B) option two",
        "C) option three",
        "D) option four"
    ],
    "correct_answer": "A) option one"
}}

IMPORTANT:
- options MUST contain exactly 4 options.
- correct_answer MUST exactly match one of the 4 options.
- Keep English simple.
- Keep answers short.
- Make the quiz directly related to the topic.
"""

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.2
    }

    try:

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )

        if response.status_code != 200:

            return {
                "error": (
                    "OpenRouter Error: "
                    + str(response.status_code)
                )
            }

        result = response.json()

        text = result["choices"][0]["message"]["content"]

        text = text.strip()

        # Remove accidental markdown
        if text.startswith("```json"):
            text = text[7:]

        if text.startswith("```"):
            text = text[3:]

        if text.endswith("```"):
            text = text[:-3]

        text = text.strip()

        data = json.loads(text)

        # Make sure options exist
        if not isinstance(
            data.get("options"),
            list
        ):

            data["options"] = []

        # Make sure exactly 4 options
        if len(data["options"]) != 4:

            data["options"] = []

        return data

    except json.JSONDecodeError:

        return {
            "error": "AI returned invalid JSON."
        }

    except Exception as e:

        return {
            "error": str(e)
        }