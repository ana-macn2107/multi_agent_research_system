# Multi-Agent Research System

A multi-agent pipeline that automates research on any topic. Four specialized agents work in sequence — searching the web, scraping sources, writing a structured report, and critiquing it — orchestrated through a single pipeline with a Streamlit frontend.

## Architecture

```
app.py  (Streamlit UI — runs each agent step with live progress)
main.py (CLI entry point — runs the full pipeline in one call)

src/
├── agents/agents.py      # Agent & chain definitions
│   ├── build_search_agent()   → LangGraph agent with web_search tool
│   ├── build_reader_agent()   → LangGraph agent with scrape_url tool
│   ├── writer_chain           → Prompt | LLM | StrOutputParser
│   └── critic_chain           → Prompt | LLM | StrOutputParser
│
├── tools/tools.py        # Tool implementations
│   ├── web_search()      → Tavily API search (top 5 results)
│   └── scrape_url()      → Requests + readability + BeautifulSoup scraper
│
└── pipelines/pipeline.py # Orchestrates the 4-step flow via a shared state dict
```

### Pipeline flow

1. **Search Agent** — queries the web via Tavily and returns the top results with titles, URLs, and snippets.
2. **Reader Agent** — picks the most relevant URL from the search results and scrapes its full content.
3. **Writer Chain** — takes the combined search + scraped data and produces a structured report (intro, key findings, conclusion, sources).
4. **Critic Chain** — reviews the report and returns a score, strengths, areas to improve, and a one-line verdict.

The pipeline state is a plain Python `dict` that accumulates each step's output and is returned to the caller at the end.

### Key technology

| Component | Library |
|-----------|---------|
| LLM | OpenAI GPT-4o via `langchain-openai` |
| Agents | LangChain `create_agent` (LangGraph) |
| Chains | LangChain `ChatPromptTemplate \| LLM \| StrOutputParser` |
| Web search | Tavily API |
| Web scraping | Requests, readability-lxml, BeautifulSoup, trafilatura |
| Frontend | Streamlit |

## Setup

### Prerequisites

- Python 3.10+
- An [OpenAI API key](https://platform.openai.com/api-keys)
- A [Tavily API key](https://tavily.com/)

### Installation

```bash
git clone <repo-url>
cd multi_agent_research_system

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### Environment variables

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...
```

## Usage

### Streamlit app

```bash
streamlit run app.py
```

Enter a topic, click **Launch Pipeline**, and watch each agent execute in real time. Results are displayed in collapsible sections.

### CLI

```bash
python main.py
```

Edit the `topic` variable in `main.py` to change the research subject.

## Contributing

### Project structure conventions

- **Tools** go in `src/tools/tools.py` — each tool is a function decorated with `@tool` from LangChain.
- **Agents and chains** go in `src/agents/agents.py` — agents use `create_agent()` with tools; chains are prompt-LLM-parser pipelines.
- **Pipeline orchestration** lives in `src/pipelines/pipeline.py` — it wires agents together via the shared `state` dict.
- **Frontend** is `app.py` — it runs the same agent steps individually (not via `run_research_pipeline`) so it can show live progress.

### Adding a new agent or chain

1. Define the tool in `src/tools/tools.py` if it needs external access.
2. Create the agent or chain in `src/agents/agents.py`.
3. Add the step to `src/pipelines/pipeline.py` (store its output in `state`).
4. Add the corresponding step to `app.py` following the existing pattern (progress card, invoke, error handling, expander for output).

### Running locally

Make sure your `.env` is in place, activate the virtualenv, and use either entry point. The Streamlit app gives you visual feedback; `main.py` prints to stdout.
