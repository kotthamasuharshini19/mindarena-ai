import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "openai/gpt-4o-mini"


# =========================================================
# GENERATE NEW CHALLENGE
# =========================================================

def generate_challenge_prompt(topic, difficulty):

    return f"""
You are MindArena AI's Adaptive Challenge engine.

Topic: {topic}
Difficulty: {difficulty}

Create ONE short question for the student.

Return ONLY valid JSON.

{{
    "question": "one short question",
    "difficulty": "{difficulty}",
    "hint": "one short hint"
}}

Rules:
- Keep the question short.
- Use simple English.
- Match the requested difficulty.
- Do not provide the answer.
- Return JSON only.
"""


# =========================================================
# EVALUATE ANSWER
# =========================================================

def evaluate_answer_prompt(
    topic,
    difficulty,
    question,
    answer
):

    return f"""
You are MindArena AI's Adaptive Challenge evaluator.

Topic: {topic}

Difficulty: {difficulty}

Question:
{question}

Student's Answer:
{answer}

Evaluate the student's answer carefully.

Return ONLY valid JSON in exactly this format:

{{
    "status": "CORRECT",
    "feedback": "Short explanation of why the answer is correct or wrong.",
    "correct_answer": "The correct answer."
}}

The status MUST be exactly ONE of:

"CORRECT"

"WRONG"

"PARTIALLY CORRECT"

Rules:

1. If the student's answer is completely correct:
   status = "CORRECT"

2. If the student's answer is completely incorrect:
   status = "WRONG"

3. If the answer contains some correct information but is incomplete:
   status = "PARTIALLY CORRECT"

4. Judge the meaning, not exact wording.

5. Do not be unnecessarily strict.

6. Give a short and clear feedback.

7. Give the correct answer.

8. Return JSON only.
"""


# =========================================================
# CALL OPENROUTER
# =========================================================

def call_openrouter(prompt):

    if not OPENROUTER_API_KEY:

        return {
            "error": "OpenRouter API key not found."
        }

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
                "error": (
                    f"OpenRouter Error: "
                    f"{response.status_code}"
                )
            }

        result = response.json()

        content = result[
            "choices"
        ][0]["message"]["content"]

        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        return json.loads(content)

    except json.JSONDecodeError:

        return {
            "error": "AI returned an invalid JSON response."
        }

    except Exception as e:

        return {
            "error": str(e)
        }


# =========================================================
# ADAPTIVE CHALLENGE
# =========================================================

def ask_adaptive_challenge(
    topic,
    difficulty,
    answer=None,
    question=None
):

    # -----------------------------------------------------
    # MODE 1: CREATE NEW QUESTION
    # -----------------------------------------------------

    if answer is None:

        prompt = generate_challenge_prompt(
            topic,
            difficulty
        )

        return call_openrouter(prompt)


    # -----------------------------------------------------
    # MODE 2: EVALUATE ANSWER
    # -----------------------------------------------------

    if question is None:

        return {
            "error": "Question is required for evaluation."
        }

    prompt = evaluate_answer_prompt(
        topic,
        difficulty,
        question,
        answer
    )

    evaluation = call_openrouter(prompt)

    return evaluation