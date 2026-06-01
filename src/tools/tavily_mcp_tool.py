"""Tavily MCP search wrapper for company research."""

from agents import Agent, Runner
from agents.mcp import MCPServerStdio

from src.config import AppConfig


TAVILY_MCP_SEARCH_INSTRUCTIONS = """
You are a company research search assistant.

Use the available Tavily MCP tools to search for information about the target company.

Return concise research notes only.
Do not write the outreach email.
Do not invent facts.
Prioritize official company pages and credible sources.
Include source URLs when available.
"""


def build_company_search_query(
    company_name: str,
    website: str | None,
    industry: str,
    pain_point: str,
) -> str:
    """Build a focused company research query."""
    base_query = f"{company_name} {industry} {pain_point}"

    if website:
        clean_site = (
            website.replace("https://", "")
            .replace("http://", "")
            .replace("www.", "")
            .strip("/")
        )
        return f"{base_query} site:{clean_site}"

    return base_query


async def search_company_with_tavily_mcp(
    company_name: str,
    website: str | None,
    industry: str,
    pain_point: str,
    max_results: int = 3,
) -> tuple[str, list[dict]]:
    """Search company information using Tavily MCP through OpenAI Agents SDK."""
    if not AppConfig.tavily_api_key:
        return "", []

    query = build_company_search_query(
        company_name=company_name,
        website=website,
        industry=industry,
        pain_point=pain_point,
    )

    async with MCPServerStdio(
        params={
            "command": "npx",
            "args": ["-y", "tavily-mcp@latest"],
            "env": {
                "TAVILY_API_KEY": AppConfig.tavily_api_key,
                "DEFAULT_PARAMETERS": (
                    '{"max_results": 3, "search_depth": "basic"}'
                ),
            },
        },
        cache_tools_list=True,
    ) as tavily_mcp_server:
        search_agent = Agent(
            name="Tavily MCP Company Search Agent",
            instructions=TAVILY_MCP_SEARCH_INSTRUCTIONS,
            model=AppConfig.openai_model,
            mcp_servers=[tavily_mcp_server],
        )

        prompt = f"""
Search for company research.

Company name: {company_name}
Website: {website or "Not provided"}
Industry: {industry}
Pain point: {pain_point}
Search query: {query}

Return a concise summary of the most useful findings.
Include source URLs.
Limit the answer to the top {max_results} useful findings.
"""

        result = await Runner.run(
            search_agent,
            prompt,
            max_turns=8,
        )

    return (
        query,
        [
            {
                "title": "Tavily MCP research output",
                "url": "",
                "content": str(result.final_output),
            }
        ],
    )