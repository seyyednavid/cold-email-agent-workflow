"""Tools used by the outreach manager agent."""

import json
from typing import Any

from agents import function_tool

from src.agents.company_research_agent import summarise_company_research
from src.agents.improve_agent import improve_email_draft
from src.agents.reviewer_agent import review_email_draft
from src.agents.writer_agent import generate_ai_email
from src.schemas import CompanyResearch, EmailDraft, EmailReview, Lead, SenderProfile
from src.tools.web_search_tool import research_company_basic, search_company_with_tavily
from src.tools.tavily_mcp_tool import search_company_with_tavily_mcp


def parse_tool_json(value: str | dict[str, Any]) -> dict[str, Any]:
    """Parse JSON passed by the manager agent.

    The manager may pass JSON strings that contain raw email line breaks.
    Using strict=False allows those control characters inside JSON string values.
    """
    if isinstance(value, dict):
        return value

    return json.loads(value, strict=False)


def build_email_draft_from_data(email_draft_data: dict[str, Any]) -> EmailDraft:
    """Build an EmailDraft safely, even when optional fields are missing."""
    return EmailDraft(
        subject=email_draft_data.get("subject", ""),
        body=email_draft_data.get("body", ""),
        cta=email_draft_data.get("cta", ""),
        personalisation_reason=email_draft_data.get(
            "personalisation_reason",
            "",
        ),
    )


@function_tool
async def research_company_tool(
    company_name: str,
    website: str | None,
    industry: str,
    target_role: str,
    pain_point: str,
    recipient_name: str | None = None,
    recipient_email: str | None = None,
) -> str:
    """Research a company using Tavily MCP first, Tavily API second, and basic fallback last."""
    lead = Lead(
        company_name=company_name,
        website=website,
        industry=industry,
        target_role=target_role,
        pain_point=pain_point,
        recipient_name=recipient_name,
        recipient_email=recipient_email,
    )

    research = None

    # 1. Try Tavily MCP first
    try:
        query, search_results = await search_company_with_tavily_mcp(
            company_name=lead.company_name,
            website=lead.website,
            industry=lead.industry,
            pain_point=lead.pain_point,
            max_results=3,
        )

        if search_results:
            research = await summarise_company_research(
                lead=lead,
                search_query=query,
                search_results=search_results,
            )

            if research and research.company_summary and research.email_angle:
                return research.model_dump_json()

        print("[non-fatal] Tavily MCP returned no usable research results.")

    except Exception as error:
        print(f"[non-fatal] Tavily MCP research failed: {error}")

    # 2. Try Tavily API fallback
    try:
        query, search_results = search_company_with_tavily(
            company_name=lead.company_name,
            website=lead.website,
            industry=lead.industry,
            pain_point=lead.pain_point,
            max_results=3,
        )

        if search_results:
            research = await summarise_company_research(
                lead=lead,
                search_query=query,
                search_results=search_results,
            )

            if research and research.company_summary and research.email_angle:
                return research.model_dump_json()

        print("[non-fatal] Tavily API returned no usable research results.")

    except Exception as error:
        print(f"[non-fatal] Tavily API research failed: {error}")

    # 3. Final fallback only if both Tavily MCP and Tavily API fail
    print("[non-fatal] Using basic company research fallback.")
    research = research_company_basic(lead)

    return research.model_dump_json()


@function_tool
async def write_email_tool(
    lead_json: str,
    sender_json: str,
    research_json: str,
) -> str:
    """Write a cold email using lead, sender, and research data."""
    lead = Lead.model_validate_json(lead_json)
    sender = SenderProfile.model_validate_json(sender_json)

    try:
        research_data = parse_tool_json(research_json)

        if not research_data:
            raise ValueError("research_json is empty")

        research = CompanyResearch.model_validate(research_data)

        if not research.company_summary or not research.email_angle:
            raise ValueError("research_json is missing required research content")

    except Exception as error:
        print(f"[non-fatal] Invalid research_json in write_email_tool, using basic fallback: {error}")
        research = research_company_basic(lead)

    email_draft = await generate_ai_email(
        lead=lead,
        research=research,
        sender=sender,
    )

    return email_draft.model_dump_json()


@function_tool
async def review_email_tool(
    lead_json: str,
    email_draft_json: str,
) -> str:
    """Review a generated cold email draft."""
    lead = Lead.model_validate_json(lead_json)

    email_draft_data = parse_tool_json(email_draft_json)
    email_draft = build_email_draft_from_data(email_draft_data)

    review = await review_email_draft(
        lead=lead,
        email_draft=email_draft,
    )

    return review.model_dump_json()


@function_tool
async def improve_email_tool(
    lead_json: str,
    sender_json: str,
    research_json: str,
    email_draft_json: str,
    email_review_json: str,
) -> str:
    """Improve an email draft using review feedback."""
    lead = Lead.model_validate_json(lead_json)
    sender = SenderProfile.model_validate_json(sender_json)
    research = CompanyResearch.model_validate_json(research_json)

    email_draft_data = parse_tool_json(email_draft_json)
    email_review_data = parse_tool_json(email_review_json)

    email_draft = build_email_draft_from_data(email_draft_data)
    email_review = EmailReview.model_validate(email_review_data)

    improved_draft = await improve_email_draft(
        lead=lead,
        email_draft=email_draft,
        email_review=email_review,
        sender=sender,
        research=research,
    )

    return improved_draft.model_dump_json()


@function_tool
def decide_ready_to_send_tool(final_review_json: str) -> str:
    """Decide whether the final draft is safe enough for manual review."""
    final_review_data = parse_tool_json(final_review_json)
    final_review = EmailReview.model_validate(final_review_data)

    ready_to_send = (
        not final_review.unsupported_claims
        and final_review.spam_risk.lower() == "low"
        and final_review.overall_score >= 8
    )

    if ready_to_send:
        next_action = (
            "The draft looks safe for manual review. Check recipient details, "
            "sender details, and wording before sending."
        )
    else:
        next_action = (
            "The draft needs more review before sending. Check unsupported claims, "
            "sender credibility, CTA clarity, or personalisation."
        )

    return json.dumps(
        {
            "ready_to_send": ready_to_send,
            "recommended_next_action": next_action,
        }
    )


MANAGER_TOOLS = [
    research_company_tool,
    write_email_tool,
    review_email_tool,
    improve_email_tool,
    decide_ready_to_send_tool,
]