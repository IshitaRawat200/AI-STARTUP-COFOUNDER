# server.py

import os

import pandas as pd
from datasets import load_dataset
from mcp.server.fastmcp import FastMCP
from langfuse import observe
from app.llm import get_llm


mcp = FastMCP("Startup Risk MCP Server")


# -----------------------------------------
# Load startup dataset
# -----------------------------------------

hf_token = os.getenv("HF_TOKEN")

try:
    dataset = load_dataset(
        "khanhTran03/50_startup",
        split="train",
        token=hf_token,
    )

    df = pd.DataFrame(dataset)

except Exception:
    df = pd.DataFrame(
        columns=[
            "R&D Spend",
            "Administration",
            "Marketing Spend",
            "State",
            "Profit",
        ]
    )


# -----------------------------------------
# Query startup metrics
# -----------------------------------------

@mcp.tool()
def query_startup_metrics(min_profit: float = 0.0) -> str:
    filtered_df = df[df["Profit"] >= min_profit]

    if filtered_df.empty:
        return f"No startups found with profit >= ${min_profit:,.0f}"

    avg_rd = filtered_df["R&D Spend"].mean()
    avg_marketing = filtered_df["Marketing Spend"].mean()
    avg_profit = filtered_df["Profit"].mean()
    count = len(filtered_df)

    return (
        f"Total startups: {count}\n"
        f"Avg R&D spend: ${avg_rd:,.2f}\n"
        f"Avg marketing spend: ${avg_marketing:,.2f}\n"
        f"Avg profit: ${avg_profit:,.2f}"
    )


# -----------------------------------------
# Assess startup risk
# -----------------------------------------
@observe()
@mcp.tool()
def assess_startup_risk(startup_details: str) -> str:
    system_prompt = (
        "You are a venture capital risk analyst. "
        "Provide a concise risk assessment covering market risk, "
        "financial risk, and founder risk."
    )

    # Use the application's configured LLM provider.
    # If LLM_PROVIDER=groq, this uses Groq.
    # If LLM_PROVIDER=openai, this uses OpenAI.
    # If LLM_PROVIDER=ollama, this uses Ollama.
    llm = get_llm()

    response = llm.invoke(
        f"{system_prompt}\n\n"
        f"Startup details: {startup_details}"
    )

    return response.content


# -----------------------------------------
# Start MCP server
# -----------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")