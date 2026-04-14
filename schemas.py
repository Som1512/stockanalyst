from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field
from langgraph.graph import add_messages


class SentimentSchema(BaseModel):
    ticker: str
    sentiment: Literal["Bullish", "Neutral", "Bearish"]
    score: float
    reasoning: str


class SectorSchema(BaseModel):
    ticker: str
    sector: str


class RegulatoryBodySchema(BaseModel):
    ticker: str
    sector: str
    regulatory_bodies: list[str] = Field(max_length=5)


class GraphState(BaseModel):
    tickers: list[str] = []
    news_data: list[dict] = []
    regulatory_data: list[dict] = []
    sector_data: list[SectorSchema] = []
    regulatory_bodies_data: list[RegulatoryBodySchema] = []
    log_file_path: str = ""
    final_report: Annotated[list[SentimentSchema], lambda x, y: list({r.ticker: r for r in (x + y)}.values()) if y else x] = []
