import time
import random
import re
import xml.etree.ElementTree as ET
import requests
import pandas as pd
from src.constants import RSS_ENTERTAINMENT_TOPIC_ID, BLOCKLIST

RSS_BASE_URL = (
    f"https://news.google.com/rss/topics/{RSS_ENTERTAINMENT_TOPIC_ID}"
)

REQUEST_DELAY_MIN = 3
REQUEST_DELAY_MAX = 6

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

_BLOCKLIST_REGEX = re.compile(
    "|".join(BLOCKLIST),
    re.IGNORECASE,
)


def _rate_limit_delay():
    time.sleep(random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX))


def _clean_title(title: str) -> str:
    cleaned = re.sub(r"\s*-\s*[^-]+$", "", title).strip()
    return cleaned


def _is_blocked(term: str) -> bool:
    return bool(_BLOCKLIST_REGEX.search(term))


def fetch_trending_searches(country_code: str, country_info: dict) -> pd.DataFrame:
    params = {
        "hl": country_info["rss_hl"],
        "gl": country_info["rss_gl"],
        "ceid": country_info["rss_ceid"],
    }

    _rate_limit_delay()

    try:
        response = requests.get(
            RSS_BASE_URL,
            params=params,
            headers=_HEADERS,
            timeout=15,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        raise ValueError(
            f"Tempo limite excedido ao buscar tendências para '{country_code}'."
        )
    except requests.exceptions.HTTPError as e:
        raise ValueError(
            f"Erro HTTP {e.response.status_code} ao acessar o Google News "
            f"para '{country_code}'."
        )
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Erro de conexão ao buscar tendências: {e}")

    try:
        root = ET.fromstring(response.text)
    except ET.ParseError as e:
        raise ValueError(f"Erro ao processar resposta do Google News: {e}")

    items = root.findall(".//item")
    if not items:
        raise ValueError(
            f"Nenhuma tendência encontrada para '{country_code}' no momento."
        )

    terms = []
    seen = set()
    for item in items:
        title_el = item.find("title")
        if title_el is None or not title_el.text:
            continue

        clean = _clean_title(title_el.text)
        if not clean or clean in seen or len(clean) <= 5:
            continue

        if _is_blocked(clean):
            continue

        seen.add(clean)
        terms.append(clean)

    if not terms:
        raise ValueError(
            f"Nenhuma tendência de entretenimento encontrada para "
            f"'{country_code}' no momento."
        )

    result = pd.DataFrame({"#": range(1, len(terms) + 1), "Termo": terms})
    return result
