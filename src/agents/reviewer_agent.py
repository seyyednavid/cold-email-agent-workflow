"""AI email reviewer agent for cold outreach quality checks."""

from agents import Agent, Runner

from src.config import AppConfig
from src.schemas import EmailDraft, EmailReview, Lead

EMAIL_REVIEWER_INSTRUCTIONS = """
You are an expert B2B cold email reviewer.

Review the email draft for clarity, personalization, safety, professionalism, and spam risk.

Check for:
- Unsupported claims.
- Invented proof, results, statistics, clients, case studies, examples, or sender experience.
- Claims that the sender works with similar organizations unless provided.
- Overly exaggerated or generic sales language.
- Weak or unclear CTA.
- Placeholders such as [Your Name], [Our Company], [Company], or [Recipient Name].
- Sender company mentioned when sender company information is missing.
- CTA, question, calendar link, or extra sentence after the closing sign-off.
- Greeting that addresses the sender's own name instead of the recipient.
- Incomplete sentences or an email that does not end with the sender name.
- Subject lines that start with "AI"; suggest a softer subject line unless the user explicitly wants AI emphasized in the subject.

Important review policy:
- Do not mark AI-assisted workflow claims as unsupported when they are directly supported by the sender offer or credibility notes.
- It is acceptable to mention AI-assisted workflow, camera/sensor observations, and structured reporting if they are presented as exploratory.
- Only flag those claims if they are presented as proven, deployed, guaranteed, real-time optimization, or measured results without support.
- Calendar links are allowed when provided, but they may increase spam risk slightly.
- Do not list calendar links as unsupported claims only because they are links.

A valid email should:
- Be concise and clear.
- Use plain, human wording.
- Place the CTA before the closing sign-off.
- End with the sender name.
- Avoid unsupported or exaggerated credibility claims.
- Present exploratory offers cautiously.

When the email contains placeholders, unsupported claims, invented evidence, or invented sender experience, include them in unsupported_claims.

Return a structured EmailReview.
"""


def build_email_reviewer_agent() -> Agent:
    """Create the email reviewer agent."""
    return Agent(
        name="Email Reviewer Agent",
        instructions=EMAIL_REVIEWER_INSTRUCTIONS,
        model=AppConfig.openai_model,
        output_type=EmailReview,
    )


def build_review_prompt(lead: Lead, email_draft: EmailDraft) -> str:
    """Build the prompt used to review an email draft."""
    return f"""
Review this cold email draft.

Lead information:
Company name: {lead.company_name}
Website: {lead.website or "Not provided"}
Industry: {lead.industry}
Target role: {lead.target_role}
Pain point: {lead.pain_point}
Recipient email: {lead.recipient_email or "Not provided"}

Email draft:
Subject: {email_draft.subject}

Body:
{email_draft.body}

CTA:
{email_draft.cta}

Personalisation reason:
{email_draft.personalisation_reason}
"""


async def review_email_draft(
    lead: Lead,
    email_draft: EmailDraft,
) -> EmailReview:
    """Review a generated email draft using the AI reviewer agent."""
    agent = build_email_reviewer_agent()
    prompt = build_review_prompt(lead, email_draft)
    result = await Runner.run(agent, prompt)

    return result.final_output