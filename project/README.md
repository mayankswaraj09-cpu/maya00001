# LexisMultiAgent — AI Legal Aid Orchestrator

A Python multi-agent system powered by **Groq** that routes a legal problem
through four specialist AI agents and synthesizes an Executive Master Summary.

## Agent Pipeline

| # | Agent | Role |
|---|-------|------|
| 1 | **Contract Reviewer** | Identifies hidden obligations, asymmetric terms, and risk factors |
| 2 | **Compliance Checker** | Matches the scenario against federal/state regulatory standards |
| 3 | **Q&A RAG** | Answers legal questions using only verifiable, context-grounded facts |
| 4 | **Case Researcher** | Finds analogous judicial precedents and statutory authorities |
| ★ | **Master Orchestrator** | Synthesizes all four reports into a plain-language executive summary |

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure your API key
cp .env.example .env
# Edit .env and set GROQ_API_KEY=your_real_key_here
```

## Usage

```bash
# Basic — scenario as argument
python main.py --scenario "My landlord is withholding my $2,000 security deposit after I moved out."

# With a RAG context directory (plain .txt or .md files)
python main.py --scenario "..." --context-dir ./context_docs

# With an inline context string
python main.py --scenario "..." --context "California Civil Code 1950.5 requires..."

# Save report to Markdown file
python main.py --scenario "..." --output report.md

# Pipe scenario from stdin
cat problem.txt | python main.py --stdin --output report.md

# Use a different Groq model
python main.py --scenario "..." --model mixtral-8x7b-32768

# Suppress progress logs, print report only
python main.py --scenario "..." --quiet
```

## Project Structure

```
.
├── main.py                     # CLI entry point
├── requirements.txt
├── .env.example
├── legal_aid/
│   ├── __init__.py             # Public API: run_orchestrator, build_context
│   ├── orchestrator.py         # Multi-agent routing & synthesis logic
│   ├── llm_client.py           # Groq API wrapper (env-key secured)
│   ├── rag_loader.py           # Context loader (inline string + file directory)
│   └── agents/
│       ├── __init__.py
│       └── prompts.py          # All agent prompt templates
└── context_docs/               # (optional) Drop .txt/.md context files here
```

## Programmatic API

```python
from legal_aid import run_orchestrator, build_context

context = build_context(context_dir="./context_docs")
result = run_orchestrator(
    scenario="My employer fired me one week after I filed an OSHA complaint.",
    context=context,
)

# Print full Markdown report
print(result.render_markdown())

# Access individual agent outputs
print(result.contract_review.output)
print(result.compliance_check.output)
print(result.qa_rag.output)
print(result.case_research.output)
print(result.executive_summary.output)
print(f"Total tokens used: {result.total_tokens:,}")
```

## Security Note

- API keys are **never** accepted as CLI arguments or code parameters.
- They are loaded exclusively from the `GROQ_API_KEY` environment variable.
- Do **not** commit your `.env` file — add it to `.gitignore`.

## Disclaimer

This tool is an informational AI assistant. Outputs do not constitute legal
advice, representation, or an attorney-client relationship. Consult a
qualified, licensed legal practitioner for definitive counsel.
