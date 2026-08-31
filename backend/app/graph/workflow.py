import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph

from app.core.config import settings

from .edges import build_edges
from .nodes import (
    chief_of_staff_node,
    reflection_node,
    final_report_node,
    marketing_node,
    risk_assessment_node,
    technical_node,
)

from .state import StartupState
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

builder = StateGraph(StartupState)


# ============================================================
# LANGGRAPH WORKFLOW WITH FAN OUT, FAN IN, AND LOOP PATTERNS
# ============================================================
#
# Graph Structure:
#
#                      ┌─→ technical_agent (3 retries) ──┐
#                      │                                  │
#    START ────────→ [FAN OUT] ──→ marketing_agent (3 retries) ──┐
#                      │                                  │[FAN IN]→ chief_of_staff (2 retries) ──→ (conditional)
#                      └─→ risk_assessment (2 retries) ──┘                                        /|\
#                                                                                                  │
#                                                          ┌───────────────────────────────────────┘
#                                                          │
#                                      ┌──────────────── conditional refine ──────────────┐
#                                      │ (LOOP BACK)                                       │
#                                      │ max 2 iterations                               (no loop)
#                                      ↓                                                   ↓
#                                 technical_agent                                   final_report (1 retry)
#                                      │                                                   │
#                                      └───────────────────────────→ final_report ←────────┘
#                                                                         │
#                                                                         ↓
#                                                                        END
#
# Key Patterns:
# 1. FAN OUT: START routes to 3 agents in parallel (technical, marketing, risk_assessment)
# 2. FAN IN: All agents converge at chief_of_staff node
# 3. LOOP: chief_of_staff conditionally routes back to technical_agent for refinement,
#    or proceeds to final_report generation
# 4. RETRY: Each node has configurable max retries with exponential backoff
#    - technical_agent: max 3 retries
#    - marketing_agent: max 3 retries
#    - risk_assessment: max 2 retries
#    - chief_of_staff: max 2 retries
#    - final_report: max 1 retry
#
# ============================================================


# ============================================================
# Nodes: Define processing units for each agent
# ============================================================

builder.add_node(
    "technical_agent",
    technical_node,
)

builder.add_node(
    "marketing_agent",
    marketing_node,
)

builder.add_node(
    "risk_assessment",
    risk_assessment_node,
)

builder.add_node(
    "chief_of_staff",
    chief_of_staff_node,
)

builder.add_node(
    "reflection",
    reflection_node,
)

builder.add_node(
    "final_report",
    final_report_node,
)



# ============================================================
# Edges: Define routing logic (fan out, fan in, loops)
# ============================================================

builder = build_edges(builder)


# ============================================================
# Persistent SQLite checkpointer for state management
# ============================================================

checkpoint_connection = sqlite3.connect(
    settings.CHECKPOINT_DATABASE_PATH,
    check_same_thread=False,
)

checkpointer = SqliteSaver(
    checkpoint_connection,
)


# ============================================================
# Compile graph with persistence
# ============================================================

graph = builder.compile(
    checkpointer=checkpointer,
)