"""
legal_aid package init — expose the public API surface.
"""

from .orchestrator import run_orchestrator, OrchestratorResult, AgentResult
from .rag_loader import build_context

__all__ = [
    "run_orchestrator",
    "OrchestratorResult",
    "AgentResult",
    "build_context",
]
