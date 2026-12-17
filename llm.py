import os
from dataclasses import dataclass

import requests
from dotenv import load_dotenv

load_dotenv(override=False)


@dataclass(frozen=True)
class LLMResult:
    ok: bool
    message: str


def call_llm(dish: str, portions: int, output_format: str) -> str:
    api_key = os.environ.get("LLM_API_KEY")
    base_url = os.environ.get("LLM_BASE_URL")
    model = os.environ.get("LLM_MODEL")

    format_hint = ""
    if output_format == "Список продуктов":
        format_hint = (
            "Выведите список продуктов по строке на каждый ингредиент, "
            "указывая количество."
        )
    elif output_format == "Список + шаги":
        format_hint = (
            "Выведите список продуктов по строке на каждый ингредиент, "
            "затем добавьте 5–8 коротких шагов приготовления."
        )

    prompt = (
        f"Составь список покупок для блюда «{dish}» на {portions} порций.\n"
        f"Формат вывода: {output_format}.\n"
        f"{format_hint}\n"
        f"Ответь кратко, только по делу, на русском языке."
    )

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    response = requests.post(base_url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()

    data = response.json()
    return data["choices"][0]["message"]["content"]


def handle_shopping_list(dish: str, portions: int, output_format: str) -> LLMResult:
    dish = dish.strip()

    if not dish:
        return LLMResult(ok=False, message="Напишите, что хотите приготовить.")
    if len(dish) > 150:
        return LLMResult(ok=False, message="Слишком длинный текст — сократите или разбейте на части.")

    api_key = os.environ.get("LLM_API_KEY")
    base_url = os.environ.get("LLM_BASE_URL")
    model = os.environ.get("LLM_MODEL")

    if not api_key or not base_url or not model:
        return LLMResult(ok=False, message="Не настроен доступ к сервису.")

    demo_debug = os.environ.get("DEMO_DEBUG", "0")

    try:
        result = call_llm(dish, portions, output_format)
    except requests.exceptions.Timeout:
        if demo_debug == "1":
            print(f"[DEMO_DEBUG] Error: TimeoutError")
        return LLMResult(ok=False, message="Не удалось получить ответ. Попробуйте ещё раз.")
    except requests.exceptions.ConnectionError:
        if demo_debug == "1":
            print(f"[DEMO_DEBUG] Error: ConnectionError")
        return LLMResult(ok=False, message="Не удалось получить ответ. Попробуйте ещё раз.")
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response is not None else None
        if demo_debug == "1":
            print(f"[DEMO_DEBUG] Error: HTTPError {status}")

        if status and 400 <= status < 500:
            return LLMResult(ok=False, message="Не настроен доступ к сервису.")
        if status and status >= 500:
            return LLMResult(ok=False, message="Сервис временно недоступен. Попробуйте позже.")

        return LLMResult(ok=False, message="Не настроен доступ к сервису.")
    except Exception as e:
        if demo_debug == "1":
            print(f"[DEMO_DEBUG] Error: {type(e).__name__}: {e}")
        return LLMResult(ok=False, message="Не удалось получить ответ. Попробуйте ещё раз.")

    if not result.strip():
        return LLMResult(ok=False, message="Пустой ответ модели. Попробуйте переформулировать вопрос.")

    return LLMResult(ok=True, message=result.strip())
