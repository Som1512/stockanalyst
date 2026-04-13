import os
import requests
from concurrent.futures import ThreadPoolExecutor
#load .env variables
from dotenv import load_dotenv
load_dotenv()



TAVILY_URL = "https://api.tavily.com/search"
api_key = os.getenv("TAVILY_API_KEY")

def _tavily_search(query: str, max_results: int = 5, time_range: str = None) -> list[dict]:
    payload = {
        "api_key": api_key,
        "query": query,
        "topic": "finance",
        "search_depth": "advanced",
        "max_results": max_results,
    }
    if time_range:
        payload["time_range"] = time_range
    r = requests.post(TAVILY_URL, json=payload)
    return r.json().get("results", [])


def _format_results(results: list[dict]) -> str:
    unique = list({r["url"]: r for r in results}.values())
    sorted_results = sorted(unique, key=lambda r: r.get("score", 0), reverse=True)
    return "\n\n".join(
        f"Date: {r.get('published_date', 'Recent')}\nScore: {r.get('score')}\nSource: {r.get('title')}\nContent: {r.get('content')}"
        for r in sorted_results
    )


def fetch_stock_news(ticker: str) -> str:
    queries = [
        f"{ticker} stock large deal wins new contracts",
        f"{ticker} stock partnerships acquisitions mergers",
        f"{ticker} stock leadership changes layoffs restructuring",
    ]
    with ThreadPoolExecutor() as ex:
        all_results = [r for results in ex.map(lambda q: _tavily_search(q, 5, "m"), queries) for r in results]
    return _format_results(all_results)


def fetch_regulatory_news(ticker: str, sector: str, regulatory_bodies: list[str]) -> str:
    queries = [
        f"{body} regulations or updates affecting the {sector} sector or {ticker} in India"
        for body in regulatory_bodies
    ]
    queries.append(f"Indian government financial regulations for {ticker} and the {sector} sector")
    with ThreadPoolExecutor() as ex:
        all_results = [r for results in ex.map(lambda q: _tavily_search(q, 3), queries) for r in results]
    return _format_results(all_results) or "No specific regulatory news found."
