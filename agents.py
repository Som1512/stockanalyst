import json
import re
from schemas import GraphState, SentimentSchema, SectorSchema, RegulatoryBodySchema
from tools import fetch_stock_news, fetch_regulatory_news
from config import llm
from logger import log_message


def _sanitize_ticker(ticker: str) -> str:
    if not re.fullmatch(r"[A-Z0-9.\-]{1,20}", ticker.strip().upper()):
        raise ValueError(f"Invalid ticker symbol: {ticker!r}")
    return ticker.strip().upper()


def _extract_json(text: str) -> dict | None:
    match = re.search(r"\{[\s\S]*\}", text)
    return json.loads(match.group()) if match else None


def researcher_agent(state: GraphState) -> dict:
    log_message(state.log_file_path, "Researcher", f"Starting for tickers: {', '.join(state.tickers)}")
    print(f"\n[Researcher] Fetching news for: {', '.join(state.tickers)}")
    results = []
    for ticker in (_sanitize_ticker(t) for t in state.tickers):
        news = fetch_stock_news(ticker)
        log_message(state.log_file_path, "Researcher", f"Fetched news for {ticker}: {news[:100]}...")
        results.append({"ticker": ticker, "content": news})
    log_message(state.log_file_path, "Researcher", f"Finished. Found news for {len(results)} tickers.")
    return {"news_data": results}


def sector_agent(state: GraphState) -> dict:
    log_message(state.log_file_path, "SectorAgent", f"Starting to identify sectors for: {', '.join(state.tickers)}")
    print(f"\n[SectorAgent] Identifying sectors for: {', '.join(state.tickers)}")
    results = []
    for ticker in state.tickers:
        prompt = f'What is the primary business sector for the company with stock ticker "{ticker}"? Return ONLY a JSON object: {{"ticker": "{ticker}", "sector": "sector name"}}'
        res = llm.invoke(prompt)
        try:
            parsed = _extract_json(res.content)
            validated = SectorSchema.model_validate(parsed)
            log_message(state.log_file_path, "SectorAgent", f"Identified sector for {validated.ticker}: {validated.sector}")
            results.append(validated)
        except Exception as e:
            log_message(state.log_file_path, "SectorAgent", f"Sector identification failed for {ticker}: {e}")
    log_message(state.log_file_path, "SectorAgent", f"Finished. Identified sectors for {len(results)} tickers.")
    return {"sector_data": results}


def regulatory_body_agent(state: GraphState) -> dict:
    log_message(state.log_file_path, "RegulatoryBodyAgent", "Starting to identify regulatory bodies for sectors.")
    print("\n[RegulatoryBodyAgent] Identifying regulatory bodies...")
    results = []
    for item in state.sector_data:
        prompt = f"""For the "{item.sector}" sector in India, identify the top 5 most critical government regulatory bodies.
Return ONLY a JSON object: {{"ticker": "{item.ticker}", "sector": "{item.sector}", "regulatory_bodies": ["Body 1", "Body 2", "Body 3", "Body 4", "Body 5"]}}"""
        res = llm.invoke(prompt)
        try:
            parsed = _extract_json(res.content)
            validated = RegulatoryBodySchema.model_validate(parsed)
            log_message(state.log_file_path, "RegulatoryBodyAgent", f"Identified bodies for {validated.ticker}: {', '.join(validated.regulatory_bodies)}")
            results.append(validated)
        except Exception as e:
            log_message(state.log_file_path, "RegulatoryBodyAgent", f"Regulatory body identification failed for {item.ticker}: {e}")
    log_message(state.log_file_path, "RegulatoryBodyAgent", f"Finished. Identified regulatory bodies for {len(results)} tickers.")
    return {"regulatory_bodies_data": results}


def regulation_agent(state: GraphState) -> dict:
    tickers_str = ", ".join(i.ticker for i in state.regulatory_bodies_data)
    log_message(state.log_file_path, "RegulationAgent", f"Starting for tickers: {tickers_str}")
    print(f"\n[RegulationAgent] Fetching regulatory news for: {tickers_str}")
    results = []
    for item in state.regulatory_bodies_data:
        news = fetch_regulatory_news(item.ticker, item.sector, item.regulatory_bodies)
        log_message(state.log_file_path, "RegulationAgent", f"Fetched regulatory news for {item.ticker}: {news[:100]}...")
        results.append({"ticker": item.ticker, "content": news})
    log_message(state.log_file_path, "RegulationAgent", f"Finished. Found regulatory news for {len(results)} tickers.")
    return {"regulatory_data": results}


def analyst_agent(state: GraphState) -> dict:
    log_message(state.log_file_path, "Analyst", f"Starting. Processing {len(state.news_data)} news items.")
    print("[Analyst] Processing sentiment with Gemma 4...")
    reports = []
    for item in state.news_data:
        reg_item = next((r for r in state.regulatory_data if r["ticker"] == item["ticker"]), None)
        reg_content = reg_item["content"] if reg_item else "No regulatory information provided."
        sec_item = next((s for s in state.sector_data if s.ticker == item["ticker"]), None)
        sector = sec_item.sector if sec_item else "Unknown"
        reg_bodies_item = next((b for b in state.regulatory_bodies_data if b.ticker == item["ticker"]), None)
        reg_bodies_text = ", ".join(reg_bodies_item.regulatory_bodies) if reg_bodies_item else "relevant bodies"

        prompt = f"""Analyze the stock sentiment for {item['ticker']} (Sector: {sector}) based on the following information.

General News: "{item['content']}"

Regulatory News from bodies like {reg_bodies_text} for the {sector} sector: "{reg_content}"

Return ONLY a JSON object: {{"ticker": "{item['ticker']}", "sentiment": "Bullish"|"Neutral"|"Bearish", "score": number, "reasoning": "string explanation"}}"""

        res = llm.invoke(prompt)
        try:
            parsed = _extract_json(res.content)
            validated = SentimentSchema.model_validate(parsed)
            log_message(state.log_file_path, "Analyst", f"Validated sentiment for {validated.ticker}: {validated.sentiment}")
            reports.append(validated)
        except Exception as e:
            log_message(state.log_file_path, "Analyst", f"Validation failed for {item['ticker']}: {e}")

    log_message(state.log_file_path, "Analyst", f"Finished. Generated {len(reports)} sentiment reports.")
    return {"final_report": reports}
