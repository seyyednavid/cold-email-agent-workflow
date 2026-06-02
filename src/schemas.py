"""Data models for the Cold Email MCP Assistant."""

from pydantic import BaseModel, Field

class Lead(BaseModel):
    """Represent a sales lead used for email generation."""

    company_name: str = Field(
        ...,
        min_length=1,
        description="Name of the target company.",
    )

    website: str | None = Field(
        default=None,
        description="Optional company website.",
    )

    industry: str = Field(
        ...,
        min_length=1,
        description="Industry or business area of the company.",
    )

    target_role: str = Field(
        ...,
        min_length=1,
        description="Job role or persona being contacted.",
    )

    pain_point: str = Field(
        ...,
        min_length=1,
        description="Main business problem to address.",
    )

    recipient_name: str | None = Field(
        default=None,
        description="Optional recipient name used for email personalization.",
    )

    recipient_email: str | None = Field(
        default=None,
        description="Optional recipient email address.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the lead."""
        website_value = self.website or "Not provided"
        recipient_name_value = self.recipient_name or "Not provided"
        email_value = self.recipient_email or "Not provided"

        return f"""
Lead Preview

Company Name:
{self.company_name}

Website:
{website_value}

Industry:
{self.industry}

Target Role:
{self.target_role}

Pain Point:
{self.pain_point}

Recipient Name:
{recipient_name_value}

Recipient Email:
{email_value}
"""


class EmailDraft(BaseModel):
    """Represent a generated cold email draft."""

    subject: str = Field(
        ...,
        min_length=1,
        description="Email subject line.",
    )
    body: str = Field(
        ...,
        min_length=1,
        description="Plain text email body.",
    )
    cta: str = Field(
        ...,
        min_length=1,
        description="Main call to action in the email.",
    )
    personalisation_reason: str = Field(
        ...,
        min_length=1,
        description="Reason why the email is relevant to the lead.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the email draft."""
        return f"""
Subject:
{self.subject}

Email Body:
{self.body}

CTA:
{self.cta}

Personalisation Reason:
{self.personalisation_reason}
"""


class EmailReview(BaseModel):
    """Represent a quality review for a generated email."""

    word_count: int = Field(
        ...,
        ge=0,
        description="Approximate number of words in the email body.",
    )
    has_clear_cta: bool = Field(
        ...,
        description="Whether the email has a clear call to action.",
    )
    personalisation_score: int = Field(
        ...,
        ge=1,
        le=5,
        description="Personalisation quality score from 1 to 5.",
    )
    clarity_score: int = Field(
        ...,
        ge=1,
        le=5,
        description="Clarity score from 1 to 5.",
    )
    spam_risk: str = Field(
        ...,
        description="Spam risk level: low, medium, or high.",
    )
    unsupported_claims: list[str] = Field(
        default_factory=list,
        description="Claims that may be unsupported or risky.",
    )
    improvement_notes: list[str] = Field(
        default_factory=list,
        description="Actionable notes for improving the email.",
    )
    overall_score: int = Field(
        ...,
        ge=1,
        le=10,
        description="Overall email quality score from 1 to 10.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the email review."""
        unsupported = (
            "\n".join(f"- {claim}" for claim in self.unsupported_claims)
            if self.unsupported_claims
            else "None"
        )

        notes = (
            "\n".join(f"- {note}" for note in self.improvement_notes)
            if self.improvement_notes
            else "None"
        )

        return f"""
Email Review

Word Count:
{self.word_count}

Has Clear CTA:
{self.has_clear_cta}

Personalisation Score:
{self.personalisation_score}/5

Clarity Score:
{self.clarity_score}/5

Spam Risk:
{self.spam_risk}

Unsupported Claims:
{unsupported}

Improvement Notes:
{notes}

Overall Score:
{self.overall_score}/10
"""



class CompanyResearch(BaseModel):
    """Represent research notes about a target company."""

    company_summary: str = Field(
        ...,
        min_length=1,
        description="Short summary of the company.",
    )
    likely_challenges: list[str] = Field(
        default_factory=list,
        description="Likely business challenges related to the lead.",
    )
    personalisation_points: list[str] = Field(
        default_factory=list,
        description="Useful points for personalising outreach.",
    )
    email_angle: str = Field(
        ...,
        min_length=1,
        description="Recommended angle for the cold email.",
    )
    source_notes: list[str] = Field(
        default_factory=list,
        description="Notes about where the research came from.",
    )
    research_source: str = Field(
        default="user_input_only",
        description="Source type for the research notes.",
    )
    is_external_research: bool = Field(
        default=False,
        description="Whether external company research was performed.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the company research."""
        challenges = (
            "\n".join(f"- {item}" for item in self.likely_challenges)
            if self.likely_challenges
            else "None"
        )

        personalisation = (
            "\n".join(f"- {item}" for item in self.personalisation_points)
            if self.personalisation_points
            else "None"
        )

        sources = (
            "\n".join(f"- {item}" for item in self.source_notes)
            if self.source_notes
            else "None"
        )

        return f"""
Company Research

Company Summary:
{self.company_summary}

Likely Challenges:
{challenges}

Personalisation Points:
{personalisation}

Email Angle:
{self.email_angle}

Research Source:
{self.research_source}

External Research Performed:
{self.is_external_research}

Source Notes:
{sources}
"""


class SenderProfile(BaseModel):
    """Represent the sender's outreach profile."""

    sender_name: str | None = Field(
        default=None,
        description="Name of the person sending the email.",
    )
    sender_company: str | None = Field(
        default=None,
        description="Name of the sender's company.",
    )
    sender_offer: str | None = Field(
        default=None,
        description="What the sender can offer to the lead.",
    )
    credibility_notes: str | None = Field(
        default=None,
        description="Evidence, experience, or proof the sender can safely mention.",
    )
    calendar_link: str | None = Field(
        default=None,
        description="Optional link for booking a meeting.",
    )

    def to_prompt_text(self) -> str:
        """Return sender profile details for an agent prompt."""
        return f"""
Sender name: {self.sender_name or "Not provided"}
Sender company: {self.sender_company or "Not provided"}
Sender offer: {self.sender_offer or "Not provided"}
Credibility notes: {self.credibility_notes or "Not provided"}
Calendar link: {self.calendar_link or "Not provided"}
"""



class OutreachManagerResult(BaseModel):
    """Represent the full result of an outreach workflow."""

    company_research: CompanyResearch = Field(
        ...,
        description="Structured company research used for the email.",
    )
    original_draft: EmailDraft = Field(
        ...,
        description="Initial email draft generated by the writer.",
    )
    first_review: EmailReview = Field(
        ...,
        description="Review of the initial email draft.",
    )
    improved_draft: EmailDraft = Field(
        ...,
        description="Improved email draft after review feedback.",
    )
    final_review: EmailReview = Field(
        ...,
        description="Final review of the improved draft.",
    )
    ready_to_send: bool = Field(
        ...,
        description="Whether the improved draft appears safe enough for review by the user.",
    )
    recommended_next_action: str = Field(
        ...,
        min_length=1,
        description="Recommended next action for the user.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the full workflow result."""
        return (
            "Original AI Draft\n"
            + "=" * 50
            + "\n"
            + self.original_draft.to_preview_text()
            + "\n\n"
            + "First Review\n"
            + "=" * 50
            + "\n"
            + self.first_review.to_preview_text()
            + "\n\n"
            + "Improved AI Draft\n"
            + "=" * 50
            + "\n"
            + self.improved_draft.to_preview_text()
            + "\n\n"
            + "Final Review\n"
            + "=" * 50
            + "\n"
            + self.final_review.to_preview_text()
            + "\n\n"
            + "Workflow Decision\n"
            + "=" * 50
            + "\n"
            + f"Ready To Send:\n{self.ready_to_send}\n\n"
            + f"Recommended Next Action:\n{self.recommended_next_action}"
            + "\n\n"
            + "Research Used\n"
            + "=" * 50
            + "\n"
            + self.company_research.to_preview_text()
        )
        
        
        
class OutreachManagerDecision(BaseModel):
    """Represent the manager agent's workflow decision."""

    should_research: bool = Field(
        ...,
        description="Whether company research should be performed.",
    )
    should_write_email: bool = Field(
        ...,
        description="Whether an email should be generated.",
    )
    should_review_email: bool = Field(
        ...,
        description="Whether the generated email should be reviewed.",
    )
    should_improve_email: bool = Field(
        ...,
        description="Whether the email should be improved after review.",
    )
    reason: str = Field(
        ...,
        min_length=1,
        description="Reason for the workflow decision.",
    )
    recommended_workflow: list[str] = Field(
        default_factory=list,
        description="Ordered workflow steps recommended by the manager.",
    )

    def to_preview_text(self) -> str:
        """Return a readable text summary of the manager decision."""
        workflow = (
            "\n".join(f"- {step}" for step in self.recommended_workflow)
            if self.recommended_workflow
            else "None"
        )

        return f"""
Manager Decision

Should Research:
{self.should_research}

Should Write Email:
{self.should_write_email}

Should Review Email:
{self.should_review_email}

Should Improve Email:
{self.should_improve_email}

Reason:
{self.reason}

Recommended Workflow:
{workflow}
"""


class OutreachManagerUIResult(BaseModel):
    """Represent final manager output for the UI."""

    research_summary: str = Field(
        ...,
        description="Brief company research summary.",
    )

    research_source: str = Field(
        ...,
        description="Source used for company research, such as tavily_mcp, tavily_api, or user_input_only.",
    )

    final_subject: str = Field(
        ...,
        description="Final email subject.",
    )

    final_body: str = Field(
        ...,
        description="Final email body.",
    )

    review_summary: str = Field(
        ...,
        description="Short final review summary.",
    )

    email_quality_score: int = Field(
        ...,
        ge=1,
        le=10,
        description="Final email quality score from 1 to 10.",
    )

    spam_risk: str = Field(
        ...,
        description="Final spam risk level: low, medium, or high.",
    )

    ready_to_send: bool = Field(
        ...,
        description="Whether the email is safe for manual review.",
    )

    recommended_next_action: str = Field(
        ...,
        description="Recommended next user action.",
    )