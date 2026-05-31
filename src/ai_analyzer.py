import json
import time
import random
import requests
from src.config import get_llm_config
from src.constants import LLM_SYSTEM_PROMPT, LLM_USER_PROMPT_TEMPLATE

_RETRY_DELAYS = [5, 15, 30]


def _request_with_retry(url, payload, headers, timeout):
    for attempt, delay in enumerate(_RETRY_DELAYS):
        response = requests.post(url, json=payload, headers=headers, timeout=timeout)

        if response.status_code == 429:
            jitter = random.uniform(0, delay)
            time.sleep(delay + jitter)
            continue

        response.raise_for_status()
        return response

    response = requests.post(url, json=payload, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response


def analyze_term(term: str, country_name: str, api_key: str = "", provider: str = "") -> dict:
    config = get_llm_config(api_key_override=api_key, provider_override=provider)

    if not config["api_key"] and config["provider"] != "ollama":
        return {
            "status": "error",
            "content": (
                "Configure uma chave de API no campo ao lado ou no "
                "arquivo `.env` para usar a análise por IA."
            ),
        }

    prompt = LLM_USER_PROMPT_TEMPLATE.format(pais=country_name, termo=term)

    headers = {"Content-Type": "application/json"}
    if config["api_key"]:
        headers["Authorization"] = f"Bearer {config['api_key']}"

    payload = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": LLM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 350,
        "temperature": 0.7,
    }

    try:
        response = _request_with_retry(
            f"{config['base_url'].rstrip('/')}/chat/completions",
            payload,
            headers,
            60,
        )
        result = response.json()
        return {
            "status": "ok",
            "content": result["choices"][0]["message"]["content"].strip(),
        }

    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "content": "A requisição para a IA excedeu o tempo limite. Tente novamente.",
        }
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response is not None else "?"
        return {
            "status": "error",
            "content": (
                f"Erro HTTP {status} ao chamar a IA. "
                "Verifique sua chave de API e conexão."
            ),
        }
    except (requests.exceptions.ConnectionError, requests.exceptions.RequestException):
        return {
            "status": "error",
            "content": "Erro de conexão com a IA. Verifique sua rede e tente novamente.",
        }
    except (KeyError, json.JSONDecodeError):
        return {
            "status": "error",
            "content": "Resposta inesperada da IA. Tente novamente.",
        }
