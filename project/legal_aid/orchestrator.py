"""
Orchestrator — routes the legal scenario through all four specialist agents
sequentially, then synthesizes an Executive Master Summary.
"""

from __future__ import annotations

import textwrap
from dataclasses import dataclass, field

from .agents.prompts import (
    SYSTEM_DISCLAIMER,
    CONTRACT_REVIEWER_PROMPT,
    COMPLIANCE_CHECKER_PROMPT,
    QA_RAG_PROMPT,
    CASE_RESEARCHER_PROMPT,
    EXECUTIVE_SUMMARY_PROMPT,
)
from .llm_client import chat_complete


# ─── Data structures ──────────────────────────────────────────────────────────

@dataclass
class AgentResult:
    agent_name: str
    output: str
    tokens_used: int


@dataclass
class OrchestratorResult:
    scenario: str
    context: str
    contract_review: AgentResult = field(default_factory=lambda: AgentResult("", "", 0))
    compliance_check: AgentResult = field(default_factory=lambda: AgentResult("", "", 0))
    qa_rag: AgentResult = field(default_factory=lambda: AgentResult("", "", 0))
    case_research: AgentResult = field(default_factory=lambda: AgentResult("", "", 0))
    executive_summary: AgentResult = field(default_factory=lambda: AgentResult("", "", 0))

    @property
    def total_tokens(self) -> int:
        return (
            self.contract_review.tokens_used
            + self.compliance_check.tokens_used
            + self.qa_rag.tokens_used
            + self.case_research.tokens_used
            + self.executive_summary.tokens_used
        )

    def render_markdown(self) -> str:
        """Return the full structured Markdown report."""
        sep = "\n\n---\n\n"
        return "\n\n".join([
            f"> ⚠️ SYSTEM DISCLAIMER: {SYSTEM_DISCLAIMER}",
            "## ⚖️ Executive Master Summary",
            self.executive_summary.output or "_No summary generated._",
            sep,
            "## 📜 Contract Analysis & Risk Matrix",
            self.contract_review.output or "_No contract review generated._",
            sep,
            "## 🛡️ Regulatory Compliance Assessment",
            self.compliance_check.output or "_No compliance report generated._",
            sep,
            "## 💬 Q&A RAG — Contextual Legal Answers",
            self.qa_rag.output or "_No Q&A response generated._",
            sep,
            "## 🏛️ Case Research & Judicial Precedents",
            self.case_research.output or "_No case research generated._",
            sep,
            f"_Total tokens consumed across all agents: **{self.total_tokens:,}**_",
        ])


# ─── Individual agent runners ─────────────────────────────────────────────────

def _run_agent(
    agent_name: str,
    prompt_template: str,
    scenario: str,
    context: str,
    model: str,
) -> AgentResult:
    """Fill the prompt template and call the LLM, returning an AgentResult."""
    print(f"  [{agent_name}] Running…")
    filled_prompt = prompt_template.format(
        scenario=scenario,
        context=context if context else "No additional context provided.",
    )
    output, tokens = chat_complete(
        system_prompt=filled_prompt,
        user_content=scenario,
        model=model,
    )
    print(f"  [{agent_name}] Done. Tokens used: {tokens}")
    return AgentResult(agent_name=agent_name, output=output.strip(), tokens_used=tokens)


# ─── Main orchestrator ────────────────────────────────────────────────────────

def run_orchestrator(
    scenario: str,
    context: str = "",
    model: str = "llama3-70b-8192",
) -> OrchestratorResult:
    """
    Execute all four specialist agents sequentially, then produce the
    Executive Master Summary. Returns a fully populated OrchestratorResult.

    Args:
        scenario:  The raw legal problem description from the user.
        context:   Optional RAG context chunks (plaintext).
        model:     Groq model identifier to use for all agents.
    """
    if not scenario.strip():
        raise ValueError("Scenario text cannot be empty.")

    result = OrchestratorResult(scenario=scenario, context=context)

    # ── Agent 1: Contract Reviewer ──
    result.contract_review = _run_agent(
        agent_name="Contract Reviewer",
        prompt_template=CONTRACT_REVIEWER_PROMPT,
        scenario=scenario,
        context=context,
        model=model,
    )

    # ── Agent 2: Compliance Checker ──
    result.compliance_check = _run_agent(
        agent_name="Compliance Checker",
        prompt_template=COMPLIANCE_CHECKER_PROMPT,
        scenario=scenario,
        context=context,
        model=model,
    )

    # ── Agent 3: Q&A RAG ──
    result.qa_rag = _run_agent(
        agent_name="Q&A RAG",
        prompt_template=QA_RAG_PROMPT,
        scenario=scenario,
        context=context,
        model=model,
    )

    # ── Agent 4: Case Researcher ──
    result.case_research = _run_agent(
        agent_name="Case Researcher",
        prompt_template=CASE_RESEARCHER_PROMPT,
        scenario=scenario,
        context=context,
        model=model,
    )

    # ── Synthesis: Executive Master Summary ──
    print("  [Master Orchestrator] Synthesizing executive summary…")
    summary_prompt = EXECUTIVE_SUMMARY_PROMPT.format(
        contract_report=result.contract_review.output,
        compliance_report=result.compliance_check.output,
        qa_report=result.qa_rag.output,
        case_report=result.case_research.output,
    )
    summary_text, summary_tokens = chat_complete(
        system_prompt=summary_prompt,
        user_content="Generate the Executive Master Summary now.",
        model=model,
    )
    result.executive_summary = AgentResult(
        agent_name="Master Orchestrator",
        output=summary_text.strip(),
        tokens_used=summary_tokens,
    )
    print(f"  [Master Orchestrator] Complete. Total tokens: {result.total_tokens:,}")

    return result
