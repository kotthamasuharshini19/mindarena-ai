import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "openai/gpt-4o-mini"


def generate_knowledge_gap_prompt(topic, answer):

    return f"""
You are MindArena AI's Knowledge Gap Analyzer.

Topic: {topic}

Student answer:
{answer}

Analyze the student's understanding.

Return ONLY valid JSON in this exact format:

{{
  "missing": ["concept 1", "concept 2"],
  "weak": ["weak area 1", "weak area 2"],
  "learn": ["thing to learn 1", "thing to learn 2"],
  "challenge": "one short question"
}}

Rules:
- Maximum 2 items in each list.
- Use very simple English.
- Keep every item short.
- Do not write explanations.
- Do not use markdown.
- Return JSON only.
"""


def ask_knowledge_gap(topic, answer):

    if not OPENROUTER_API_KEY:
        return {
            "error": "OpenRouter API key not found."
        }

    prompt = generate_knowledge_gap_prompt(
        topic,
        answer
    )

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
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
        "temperature": 0.3
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=60
        )

        if response.status_code != 200:
            return {
                "error": f"OpenRouter Error: {response.status_code}"
            }

        content = response.json()[
            "choices"
        ][0]["message"]["content"]

        # Remove accidental markdown code fences
        content = content.replace(
            "```json", ""
        ).replace(
            "```", ""
        ).strip()

        result = json.loads(content)

        return result

    except json.JSONDecodeError:

        return {
            "error": "AI returned an invalid response. Try again."
        }

    except Exception as e:

        return {
            "error": str(e)
        }