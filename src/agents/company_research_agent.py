"""AI research summarizer agent for company research notes."""

from agents import Agent, Runner

from src.config import AppConfig
from src.schemas import CompanyResearch, Lead


RESEARCH_SUMMARIZER_INSTRUCTIONS = """
You are an expert B2B company research analyst.

Summarise web search results into safe, concise company research for cold email generation.

Rules:
- Use only the provided search results and lead information.
- Do not invent facts, clients, numbers, partnerships, case studies, or achievements.
- Keep the company summary short and factual.
- Separate verified external facts from assumptions.
- If a fact is not clearly supported by the search results, do not present it as verified.
- Keep likely challenges connected to the user-provided pain point.
- Keep personalisation points useful for a cold email writer.
- Include source URLs in source_notes.
- Set research_source to "tavily_external_search".
- Set is_external_research to true.

Return a structured CompanyResearch object.
"""


def build_research_summarizer_agent() -> Agent:
    """Create the research summarizer agent."""
    return Agent(
        name="Research Summarizer Agent",
        instructions=RESEARCH_SUMMARIZER_INSTRUCTIONS,
        model=AppConfig.openai_model,
        output_type=CompanyResearch,
    )


def build_search_results_text(search_results: list[dict]) -> str:
    """Convert Tavily search results into prompt text."""
    if not search_results:
        return "No search results found."

    formatted_results = []

    for index, item in enumerate(search_results, start=1):
        title = item.get("title", "Untitled")
        url = item.get("url", "No URL")
        content = item.get("content", "")

        formatted_results.append(
            f"""
Result {index}
Title: {title}
URL: {url}
Content: {content}
"""
        )

    return "\n".join(formatted_results)


def build_summary_prompt(
    lead: Lead,
    search_query: str,
    search_results: list[dict],
) -> str:
    """Build the prompt used to summarise company search results."""
    results_text = build_search_results_text(search_results)

    return f"""
Summarise these company search results for cold email preparation.

Lead information:
Company name: {lead.company_name}
Website: {lead.website or "Not provided"}
Industry: {lead.industry}
Target role: {lead.target_role}
Pain point: {lead.pain_point}
Recipient email: {lead.recipient_email or "Not provided"}

Search query:
{search_query}

Search results:
{results_text}
"""


async def summarise_company_research(
    lead: Lead,
    search_query: str,
    search_results: list[dict],
) -> CompanyResearch:
    """Summarise Tavily search results into structured company research."""
    agent = build_research_summarizer_agent()
    prompt = build_summary_prompt(lead, search_query, search_results)
    result = await Runner.run(agent, prompt)

    return result.final_output