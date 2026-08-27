import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


def create_decision_battle(choice_a, choice_b, situation):
    return {
        "choice_a": choice_a,
        "choice_b": choice_b,
        "situation": situation,
        "status": "ready"
    }


def generate_battle_prompt(choice_a, choice_b, situation):
    return f"""
You are an AI Decision Battle Judge.

Choice A: {choice_a}

Choice B: {choice_b}

Situation:
{situation}

Compare both choices objectively.

Analyze:
1. Advantages of Choice A
2. Disadvantages of Choice A
3. Advantages of Choice B
4. Disadvantages of Choice B
5. Which choice is better for this situation
6. Why the winner is better
7. When the losing choice would be better

Give a balanced, practical recommendation.

At the end, clearly provide:

WINNER:
REASON:
"""


def ask_openrouter(prompt):

    if not OPENROUTER_API_KEY:
        return "❌ OpenRouter API key not found. Check your .env file."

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