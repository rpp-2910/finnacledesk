"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. This tool accepts no fields."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It returns a JSON list of the asker's expense claims,
    newest first (sorted by expense_date). Each claim has these fields:
    - claim_id: the claim's ID (for example EXP-0033)
    - employee_id: the employee who filed it
    - expense_date: when the expense happened, as YYYY-MM-DD
    - vendor: the vendor name
    - category: expense category (for example meal, local_conveyance, client_entertainment)
    - amount: the amount in rupees, as a number
    - status: for example pending or approved
    - decided_by: who approved it, or empty if pending
    - submitted_on: when the claim was submitted, as YYYY-MM-DD

    Returns: a JSON array of claims, or an empty array [] if the employee has no claims.
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker in request metadata.")
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read and filter the CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claims.append(row)
    
    # Sort by expense_date, newest first
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Convert amounts to numbers
    for claim in claims:
        claim["amount"] = float(claim["amount"])
    
    return json.dumps(claims, ensure_ascii=False)
