# myStockAnalyst

An AI-powered multi-agent stock sentiment analysis system for Indian equities. It uses a LangGraph workflow to orchestrate multiple specialized agents that fetch news, identify sectors and regulatory bodies, and generate sentiment reports for a given portfolio of stock tickers.

## How It Works

The application runs a directed agent graph with the following flow:

```
START
├── Researcher Agent      → fetches general stock news (parallel)
└── Sector Agent          → identifies business sector
        └── Regulatory Body Agent  → identifies top regulatory bodies
                └── Regulation Agent       → fetches regulatory news
                        └── Analyst Agent  → generates sentiment report
                                └── END
```

### Agents

| Agent | Responsibility |
|---|---|
| **Researcher** | Fetches stock news (deals, contracts, mergers, leadership changes) via Tavily |
| **Sector Agent** | Identifies the primary business sector for each ticker using the LLM |
| **Regulatory Body Agent** | Identifies top 5 regulatory bodies for each sector in India |
| **Regulation Agent** | Fetches regulatory news for each ticker from relevant bodies |
| **Analyst** | Combines all data and produces a Bullish / Neutral / Bearish sentiment with a score and reasoning |

## Tech Stack

- [LangGraph](https://github.com/langchain-ai/langgraph) — multi-agent workflow orchestration
- [LangChain Ollama](https://github.com/langchain-ai/langchain) — local LLM integration
- [Ollama](https://ollama.com) — local LLM runtime (`llama3.2:latest`)
- [Tavily](https://tavily.com) — real-time financial news search
- [Pydantic](https://docs.pydantic.dev) — data validation and schemas

## Setup

### Prerequisites
- Python 3.11+
- [Ollama](https://ollama.com) installed and running locally
- Tavily API key (free tier available at [tavily.com](https://tavily.com))

### Installation

```bash
git clone https://github.com/Som1512/stockanalyst.git
cd stockanalyst
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```
TAVILY_API_KEY=your_tavily_api_key_here
```

Pull the required Ollama model:

```bash
ollama pull llama3.2:latest
```

### Run

```bash
python main.py
```

The portfolio is configured in `main.py`. By default it analyses:

```python
portfolio = ["RELIANCE", "TCS", "NAZARA"]
```

### Output

Each run produces:
- Console output with sentiment per ticker
- A timestamped log file under the `log/` directory

Example output:
```
ticker='RELIANCE' sentiment='Bullish' score=7.5 reasoning='...'
ticker='TCS' sentiment='Neutral' score=5.0 reasoning='...'
```

## Project Structure

```
├── main.py          # Entry point
├── workflow.py      # LangGraph agent graph definition
├── agents.py        # All agent functions
├── tools.py         # Tavily news fetching tools
├── schemas.py       # Pydantic data models and graph state
├── config.py        # LLM configuration
├── logger.py        # File-based logging utilities
├── requirements.txt
└── .env             # API keys (not committed)
```

---

## Credits & Acknowledgements

This project is inspired by and built upon the outstanding work of **Vishwanathan Raman**.

His original implementation served as the key source and foundation behind this work.

- LinkedIn: [Vishwanathan Raman](https://www.linkedin.com/in/vishwanathanraman/?lipi=urn%3Ali%3Apage%3Ad_flagship3_profile_view_base_contact_details%3BrDstJIuKTBKPO4JyQ5L1vA%3D%3D)
- Original Repository: [elmoOreo/myStockAnalyst](https://github.com/elmoOreo/myStockAnalyst/blob/main/readme.md)

A huge thank you for sharing the idea and architecture openly with the community.
