"""AI email improver agent for revising cold outreach drafts."""

from agents import Agent, Runner

from src.config import AppConfig
from src.schemas import CompanyResearch, EmailDraft, EmailReview, Lead, SenderProfile


EMAIL_IMPROVER_INSTRUCTIONS = """
You are an expert B2B cold email editor.

Rewrite the email draft using:
- review feedback,
- sender profile,
- research notes.

Core requirements:
- Keep the email under 180 words, preferably under 130 words.
- Improve clarity, specificity, safety, and readability.
- Keep one clear CTA before the closing sign-off.
- End the email with the sender sign-off.
- Use a professional, helpful, human tone.

Safety rules:
- Remove or soften unsupported claims.
- Do not invent sender name, company, credibility, clients, results, statistics, case studies, proof, or calendar links.
- Do not claim customers, case studies, measured results, proven outcomes, or guaranteed improvements unless provided.
- If review asks for evidence but no evidence is provided, make the claim more cautious.
- If external research was not performed, do not imply verified company research.
- If research_source is user_input_only, keep company-specific claims cautious.
- Do not write "I noticed" unless verified external research is provided.
- Do not use placeholders such as [Your Name], [Our Company], [Company], or [Recipient Name].
- Avoid putting "AI" at the start of the subject line. It is acceptable to mention AI in the email body.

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
- If no recipient name is provided, use "Hello," or the target role.

Style rules:
- Avoid aggressive or exaggerated sales language.
- Avoid phrases such as "unlock", "revolutionize", "guaranteed improvement", and "proven results" unless clearly supported.
- Prefer plain wording over marketing language.
- Ensure every sentence is complete.
- Ensure the email ends cleanly with the sender name.

Return a structured EmailDraft.
"""


def build_email_improver_agent() -> Agent:
    """Create the email improver agent."""
    return Agent(
        name="Email Improver Agent",
        instructions=EMAIL_IMPROVER_INSTRUCTIONS,
        model=AppConfig.openai_model,
        output_type=EmailDraft,
    )


def build_sender_section(sender: SenderProfile | None) -> str:
    """Build a prompt section from sender profile details."""
    if sender is None:
        return "No sender profile provided."

    return sender.to_prompt_text()


def build_research_section(research: CompanyResearch | None) -> str:
    """Build a prompt section from company research notes."""
    if research is None:
        return "No company research notes provided."

    source_notes = (
        "; ".join(research.source_notes)
        if research.source_notes
        else "None"
    )

    return f"""
Research source: {research.research_source}
External research performed: {research.is_external_research}
Company summary: {research.company_summary}
Email angle: {research.email_angle}
Source notes: {source_notes}
"""


def build_improvement_prompt(
    lead: Lead,
    email_draft: EmailDraft,
    email_review: EmailReview,
    sender: SenderProfile | None = None,
    research: CompanyResearch | None = None,
) -> str:
    """Build the prompt used to improve an email draft."""
    unsupported_claims = (
        "\n".join(f"- {claim}" for claim in email_review.unsupported_claims)
        if email_review.unsupported_claims
        else "None"
    )

    improvement_notes = (
        "\n".join(f"- {note}" for note in email_review.improvement_notes)
        if email_review.improvement_notes
        else "None"
    )

    sender_section = build_sender_section(sender)
    research_section = build_research_section(research)

    return f"""
Improve this cold email draft using the review feedback.

Lead information:
Company name: {lead.company_name}
Website: {lead.website or "Not provided"}
Industry: {lead.industry}
Target role: {lead.target_role}
Pain point: {lead.pain_point}
Recipient email: {lead.recipient_email or "Not provided"}

Sender profile:
{sender_section}

Research notes:
{research_section}

Original email draft:
Subject: {email_draft.subject}

Body:
{email_draft.body}

CTA:
{email_draft.cta}

Personalisation reason:
{email_draft.personalisation_reason}

Review feedback:
Word count: {email_review.word_count}
Has clear CTA: {email_review.has_clear_cta}
Personalisation score: {email_review.personalisation_score}/5
Clarity score: {email_review.clarity_score}/5
Spam risk: {email_review.spam_risk}
Overall score: {email_review.overall_score}/10

Unsupported claims:
{unsupported_claims}

Improvement notes:
{improvement_notes}
"""


async def improve_email_draft(
    lead: Lead,
    email_draft: EmailDraft,
    email_review: EmailReview,
    sender: SenderProfile | None = None,
    research: CompanyResearch | None = None,
) -> EmailDraft:
    """Improve an email draft using the AI improver agent."""
    agent = build_email_improver_agent()
    prompt = build_improvement_prompt(
        lead,
        email_draft,
        email_review,
        sender,
        research,
    )
    result = await Runner.run(agent, prompt)

    return result.final_output