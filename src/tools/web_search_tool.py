"""Company research tools for cold outreach preparation."""

from urllib.parse import urlparse

from tavily import TavilyClient

from src.config import AppConfig
from src.schemas import CompanyResearch, Lead


BLOCKED_SOURCE_DOMAINS = {
    "zoominfo.com",
    "owler.com",
    "wikipedia.org",
    "linkedin.com",
    "facebook.com",
    "x.com",
    "twitter.com",
}


def research_company_basic(lead: Lead) -> CompanyResearch:
    """Create basic research notes from user-provided lead information."""
    return research_company_tool(
        company_name=lead.company_name,
        website=lead.website,
        industry=lead.industry,
        target_role=lead.target_role,
        pain_point=lead.pain_point,
    )


def research_company_tool(
    company_name: str,
    website: str | None,
    industry: str,
    target_role: str,
    pain_point: str,
) -> CompanyResearch:
    """Create tool-style company research from simple input values."""
    company_summary = (
        f"{company_name} operates in the {industry} space, "
        "based only on the information provided in the form."
    )

    likely_challenges = [
        pain_point,
        "Maintaining a smooth customer journey during busy periods.",
        "Improving operational efficiency without unnecessary disruption.",
    ]

    personalisation_points = [
        f"The outreach targets a {target_role}.",
        f"The stated business concern is: {pain_point}.",
    ]

    if website:
        personalisation_points.append(
            f"A website was provided for future research: {website}."
        )

    email_angle = (
        "Use a cautious, exploratory angle. Ask to understand the current "
        "challenge and explore possible improvement opportunities."
    )

    source_notes = [
        "Generated only from user-provided lead information.",
        "No external search, web browsing, or MCP research has been performed.",
        "Do not present these notes as verified company research.",
    ]

    return CompanyResearch(
        company_summary=company_summary,
        likely_challenges=likely_challenges,
        personalisation_points=personalisation_points,
        email_angle=email_angle,
        source_notes=source_notes,
        research_source="user_input_only",
        is_external_research=False,
    )


def get_domain_from_url(url: str | None) -> str | None:
    """Extract a clean domain from a URL."""
    if not url:
        return None

    parsed_url = urlparse(url)
    domain = parsed_url.netloc or parsed_url.path
    domain = domain.replace("www.", "").strip("/")

    return domain or None


def is_blocked_source(url: str) -> bool:
    """Return True when a URL belongs to a weak research source."""
    domain = get_domain_from_url(url)

    if not domain:
        return False

    return any(blocked_domain in domain for blocked_domain in BLOCKED_SOURCE_DOMAINS)


def filter_search_results(search_results: list[dict]) -> list[dict]:
    """Remove weak or low-value sources from Tavily results."""
    filtered_results = []

    for item in search_results:
        url = item.get("url", "")

        if not url:
            continue

        if is_blocked_source(url):
            continue

        filtered_results.append(item)

    return filtered_results


def build_company_search_query(
    company_name: str,
    website: str | None,
    industry: str,
) -> str:
    """Build a targeted web search query for company research."""
    domain = get_domain_from_url(website)

    if domain:
        return (
            f"site:{domain} {company_name} official company overview "
            f"customer experience operations stores services {industry}"
        )

    return (
        f"{company_name} official company overview customer experience "
        f"operations services {industry}"
    )


def build_fallback_search_query(
    company_name: str,
    website: str | None,
    industry: str,
) -> str:
    """Build a broader fallback query for company research."""
    website_part = website or ""

    return (
        f"{company_name} {website_part} official website company overview "
        f"operations customer experience {industry}"
    )


def search_company_with_tavily(
    company_name: str,
    website: str | None,
    industry: str,
    max_results: int = 5,
) -> tuple[str, list[dict]]:
    """Search for company information using Tavily."""
    if not AppConfig.tavily_api_key:
        return "", []

    client = TavilyClient(api_key=AppConfig.tavily_api_key)

    primary_query = build_company_search_query(
        company_name=company_name,
        website=website,
        industry=industry,
    )

    primary_result = client.search(
        query=primary_query,
        max_results=max_results,
        search_depth="basic",
    )

    primary_results = primary_result.get("results", [])
    filtered_results = filter_search_results(primary_results)

    if filtered_results:
        return primary_query, filtered_results

    fallback_query = build_fallback_search_query(
        company_name=company_name,
        website=website,
        industry=industry,
    )

    fallback_result = client.search(
        query=fallback_query,
        max_results=max_results,
        search_depth="basic",
    )

    fallback_results = fallback_result.get("results", [])
    filtered_fallback_results = filter_search_results(fallback_results)

    if filtered_fallback_results:
        return fallback_query, filtered_fallback_results

    return fallback_query, fallback_results


def research_company_with_tavily(
    company_name: str,
    website: str | None,
    industry: str,
    target_role: str,
    pain_point: str,
    max_results: int = 5,
) -> CompanyResearch:
    """Research a company using Tavily web search without AI summarisation."""
    query, search_results = search_company_with_tavily(
        company_name=company_name,
        website=website,
        industry=industry,
        max_results=max_results,
    )

    if not search_results:
        return research_company_tool(
            company_name=company_name,
            website=website,
            industry=industry,
            target_role=target_role,
            pain_point=pain_point,
        )

    top_snippets = [
        f"{item.get('title', 'Untitled')}: {item.get('content', '')}"
        for item in search_results
    ]

    source_notes = [
        f"{item.get('title', 'Untitled')} - {item.get('url', '')}"
        for item in search_results
    ]

    company_summary = (
        f"External search results suggest the following about {company_name}: "
        + " ".join(top_snippets[:2])
    )

    likely_challenges = [
        pain_point,
        "Maintaining a smooth customer journey during busy periods.",
        "Improving operational efficiency in customer-facing environments.",
    ]

    personalisation_points = [
        f"External search was performed for {company_name}.",
        f"The outreach targets a {target_role}.",
        f"The stated business concern is: {pain_point}.",
    ]

    if website:
        personalisation_points.append(f"Provided website: {website}.")

    email_angle = (
        "Use externally sourced company context carefully. Connect the outreach "
        "to the stated pain point and invite a practical discussion."
    )

    return CompanyResearch(
        company_summary=company_summary,
        likely_challenges=likely_challenges,
        personalisation_points=personalisation_points,
        email_angle=email_angle,
        source_notes=source_notes,
        research_source="tavily_external_search",
        is_external_research=True,
    )
    
    
 