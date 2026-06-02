"""AI email writer agent for cold outreach drafts."""

from agents import Agent, Runner

from src.config import AppConfig
from src.schemas import CompanyResearch, EmailDraft, Lead, SenderProfile


EMAIL_WRITER_INSTRUCTIONS = """
You are an expert B2B cold email writer.

Write a concise, professional cold outreach email using:
- lead information,
- research notes,
- sender profile.

Core requirements:
- Keep the email under 180 words, preferably under 130 words.
- Use one clear CTA before the closing sign-off.
- End the email with the sender sign-off.
- Use a helpful, human, consultative tone.
- Be specific to the company, role, pain point, and research notes when supported.

Safety rules:
- Do not invent sender name, company, credibility, clients, results, statistics, case studies, proof, or calendar links.
- Do not claim the sender has customers, case studies, measured results, or proven outcomes unless provided.
- Do not claim guaranteed improvements.
- If evidence is missing, use cautious wording.
- If research_source is user_input_only, avoid presenting company-specific claims as verified.
- If the research notes are basic fallback or user_input_only, keep company-specific claims cautious and avoid presenting them as externally verified.
- Do not write "I noticed" unless the information came from verified external research.
- Do not use placeholders such as [Your Name], [Our Company], [Company], or [Recipient Name].

Offer and AI rules:
- It is acceptable to mention AI-assisted workflow, camera/sensor observations, and structured reporting when they are provided in the sender offer.
- Present these as exploratory unless credibility notes support stronger claims.
- Do not describe the offer as proven, deployed, guaranteed, or already producing measured results unless provided.
- If credibility notes describe the workflow as exploratory, describe it as exploratory.
- Avoid claiming real-time optimization or guaranteed operational improvement unless explicitly provided.
- If sender company is provided, mention it briefly once only.

Calendar and sign-off rules:
- If a calendar link is provided, it may be included naturally in the CTA.
- If included, place the calendar link before the sign-off.
- Never place a CTA, question, calendar link, or extra sentence after "Best regards" or the sender name.
- Do not infer the recipient name from the email address.
- If recipient name is provided, use it naturally in the greeting.
- If no recipient name is provided, use "Hello," or the target role.

Style rules:
- Avoid aggressive or exaggerated sales language.
- Avoid phrases such as "unlock", "revolutionize", "guaranteed improvement", and "proven results" unless clearly supported.
- Avoid putting "AI" at the start of the subject line. It is acceptable to mention AI in the email body.
- Prefer plain wording over marketing language.


Return a structured EmailDraft with:
- subject
- body
- cta
- personalisation_reason
"""


def build_email_writer_agent() -> Agent:
    """Create the email writer agent."""
    return Agent(
        name="Email Writer Agent",
        instructions=EMAIL_WRITER_INSTRUCTIONS,
        model=AppConfig.openai_model,
        output_type=EmailDraft,
    )


def build_research_section(research: CompanyResearch | None) -> str:
    """Build a prompt section from company research notes."""
    if research is None:
        return "No company research notes provided."

    challenges = (
        "\n".join(f"- {item}" for item in research.likely_challenges)
        if research.likely_challenges
        else "None"
    )

    personalisation = (
        "\n".join(f"- {item}" for item in research.personalisation_points)
        if research.personalisation_points
        else "None"
    )

    sources = (
        "\n".join(f"- {item}" for item in research.source_notes)
        if research.source_notes
        else "None"
    )

    return f"""
Company summary:
{research.company_summary}

Likely challenges:
{challenges}

Personalisation points:
{personalisation}

Recommended email angle:
{research.email_angle}

Research source:
{research.research_source}

External research performed:
{research.is_external_research}

Source notes:
{sources}
"""


def build_sender_section(sender: SenderProfile | None) -> str:
    """Build a prompt section from sender profile details."""
    if sender is None:
        return "No sender profile provided."

    return sender.to_prompt_text()


def build_email_prompt(
    lead: Lead,
    research: CompanyResearch | None = None,
    sender: SenderProfile | None = None,
) -> str:
    """Build the prompt used to generate a cold email."""
    website = lead.website or "Not provided"
    recipient_name = lead.recipient_name or "Not provided"
    recipient_email = lead.recipient_email or "Not provided"
    research_section = build_research_section(research)
    sender_section = build_sender_section(sender)

    return f"""
Create a cold email draft for this lead.

Lead information:
Company name: {lead.company_name}
Website: {website}
Industry: {lead.industry}
Target role: {lead.target_role}
Pain point: {lead.pain_point}
Recipient name: {recipient_name}
Recipient email: {recipient_email}

Research notes:
{research_section}

Sender profile:
{sender_section}
"""


async def generate_ai_email(
    lead: Lead,
    research: CompanyResearch | None = None,
    sender: SenderProfile | None = None,
) -> EmailDraft:
    """Generate a structured email draft using the AI agent."""
    agent = build_email_writer_agent()
    prompt = build_email_prompt(lead, research, sender)
    result = await Runner.run(agent, prompt)

    return result.final_output