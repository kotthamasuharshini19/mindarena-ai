import os
import json
import random

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


MODEL = "openai/gpt-4o-mini"


def ask_ai(prompt):

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert quiz generator. "
                        "Return ONLY valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.9
        )

        text = response.choices[0].message.content.strip()

        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

        return json.loads(text)

    except Exception as e:

        return {
            "error": str(e)
        }


def generate_memory_challenge(topic):

    prompt = f"""
Create ONE multiple-choice question about:

{topic}

Return ONLY JSON.

Use this exact structure:

{{
    "question": "question here",
    "options": [
        "first option",
        "second option",
        "third option",
        "fourth option"
    ],
    "correct_answer": "one exact option from the list"
}}

Rules:

- Exactly 4 options.
- All options must be plausible.
- Only ONE option must be correct.
- The correct answer should NOT always be the first option.
- Randomly choose which option is correct.
- Do not add A/B/C/D labels.
"""

    result = ask_ai(prompt)

    if "error" in result:
        return result

    options = result.get(
        "options",
        []
    )

    correct_answer = result.get(
        "correct_answer",
        ""
    )

    if len(options) != 4:

        return {
            "error": "AI generated an invalid number of options."
        }

    if correct_answer not in options:

        return {
            "error": "Correct answer does not match the options."
        }

    # -----------------------------------------------------
    # RANDOMIZE THE FOUR OPTIONS
    # -----------------------------------------------------

    random.shuffle(options)

    result["options"] = options

    return result


def evaluate_memory_answer(
    topic,
    question,
    selected_answer,
    correct_answer
):

    if selected_answer == correct_answer:

        return {
            "status": "REMEMBERED",
            "message": (
                "Excellent! You remembered "
                "the concept correctly."
            )
        }

    return {
        "status": "FORGOTTEN",
        "message": (
            "Not quite. Review this concept "
            "and try again."
        )
    }