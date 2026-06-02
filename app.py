"""Gradio entry point for the Cold Email MCP Assistant."""

import gradio as gr
from pydantic import ValidationError

from src.agents.manager_agent import run_outreach_manager
from src.config import AppConfig
from src.schemas import Lead, SenderProfile
from src.tools.gmail_draft_tool import create_gmail_draft


CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;800&display=swap');

html,
body,
.gradio-container,
.gradio-container * {
    font-family: 'Roboto', sans-serif !important;
}

body,
.gradio-container {
    background: #ffffff !important;
}

.gradio-container {
    max-width: 1180px !important;
    margin: 0 auto !important;
    padding-top: 24px !important;
}

/* Header */
#app-header {
    background: #0f172a !important;
    padding: 32px 36px;
    border-radius: 18px;
    color: white;
    margin-bottom: 24px;
    text-align: center;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.18);
}

#app-header h1 {
    color: white !important;
    margin: 0 0 10px 0;
    font-size: 36px;
    font-weight: 800 !important;
    text-align: center;
}

#app-header p {
    color: #ffffff !important;
    font-size: 16px;
    font-weight: 700 !important;
    margin: 0;
    text-align: center;
}

/* Section cards */
.section-card {
    border: 1px solid #e5e7eb !important;
    border-radius: 18px !important;
    padding: 18px !important;
    background: #ffffff !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
    margin-bottom: 20px !important;
}

/* Remove gray backgrounds from Gradio containers */
.gr-column,
.gr-row,
.gr-group,
.gr-box,
.gr-form,
.block,
.form,
.panel,
.contain,
fieldset {
    background: transparent !important;
    background-color: transparent !important;
}

/* Keep cards white */
.section-card,
.section-card .gr-group,
.section-card .gr-box,
.section-card .gr-form,
.section-card .block,
.section-card .form {
    background: #ffffff !important;
    background-color: #ffffff !important;
}

/* Remove gray background behind section headings */
.markdown,
.markdown h1,
.markdown h2,
.markdown h3,
.markdown p {
    background: transparent !important;
    background-color: transparent !important;
}

/* Labels: keep blue text, remove only light-blue background */
label,
label span,
.block-title,
.gr-form > label,
span[data-testid="block-info"],
div[data-testid="block-label"],
.label-wrap,
.label-wrap span {
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    border: none !important;
}

label span,
.block-title,
span[data-testid="block-info"],
div[data-testid="block-label"],
.label-wrap span {
    color: #2563eb !important;
    font-weight: 700 !important;
    padding: 0 !important;
}

/* Make all inner card layout areas white */
.section-card,
.section-card > div,
.section-card .gradio-row,
.section-card .gradio-column,
.section-card .gr-row,
.section-card .gr-column,
.section-card .wrap,
.section-card .gap,
.section-card .form,
.section-card .block,
.section-card .contain,
.section-card .input-container,
.section-card [data-testid="block-wrap"],
.section-card [data-testid="textbox"],
.section-card fieldset {
    background: #ffffff !important;
    background-color: #ffffff !important;
}

/* Bigger labels */
.section-card label,
.section-card label span,
.section-card .block-title,
.section-card span[data-testid="block-info"],
.section-card div[data-testid="block-label"],
.section-card .label-wrap span {
    font-size: 15px !important;
    line-height: 1.4 !important;
    color: #2563eb !important;
    font-weight: 800 !important;
}

/* Inputs */
textarea,
input {
    font-size: 15px !important;
    background: #ffffff !important;
    background-color: #ffffff !important;
}

.gr-textbox,
.gr-textbox textarea,
.gr-textbox input,
.section-card .gr-textbox,
.section-card .gr-textbox textarea,
.section-card .gr-textbox input {
    background: #ffffff !important;
    background-color: #ffffff !important;
}

/* Make textboxes feel a little bigger and cleaner */
.section-card textarea,
.section-card input {
    min-height: 46px !important;
    padding: 12px 14px !important;
    border-radius: 8px !important;
}

/* Gmail draft instruction spacing */
.gmail-draft-note {
    font-size: 15px !important;
    line-height: 1.55 !important;
    color: #334155 !important;
    margin: 4px 0 22px 0 !important;
    background: #ffffff !important;
}

/* Buttons - dark blue */
button,
.primary-button,
.primary-button button {
    background: #0f172a !important;
    background-color: #0f172a !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 44px !important;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.16) !important;
}

button:hover,
.primary-button:hover,
.primary-button button:hover {
    background: #1e293b !important;
    background-color: #1e293b !important;
    color: #ffffff !important;
}

/* Hide/remove secondary note style if any old note remains */
.secondary-note {
    display: none !important;
}

/* Manual approval checkbox container */
#manual-approval-checkbox {
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
    margin: 14px 0 18px 0 !important;
}

/* Checkbox row layout */
#manual-approval-checkbox label {
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
    color: #0f172a !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    background: transparent !important;
}

/* Label text */
#manual-approval-checkbox label span {
    color: #0f172a !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    background: transparent !important;
}

/* Native checkbox */
#manual-approval-checkbox input[type="checkbox"] {
    appearance: none !important;
    -webkit-appearance: none !important;
    width: 24px !important;
    height: 24px !important;
    min-width: 24px !important;
    border: 2px solid #0f172a !important;
    border-radius: 6px !important;
    background: #ffffff !important;
    background-color: #ffffff !important;
    cursor: pointer !important;
    position: relative !important;
    padding: 0 !important;
    margin: 0 !important;
}

/* Checked checkbox */
#manual-approval-checkbox input[type="checkbox"]:checked {
    background: #0f172a !important;
    background-color: #0f172a !important;
    border-color: #0f172a !important;
}

/* White tick mark */
#manual-approval-checkbox input[type="checkbox"]:checked::after {
    content: "✓" !important;
    color: #ffffff !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    position: absolute !important;
    left: 4px !important;
    top: -2px !important;
}

/* Remove Gradio blue focus outline */
#manual-approval-checkbox input[type="checkbox"]:focus,
#manual-approval-checkbox input[type="checkbox"]:focus-visible {
    outline: none !important;
    box-shadow: 0 0 0 3px rgba(15, 23, 42, 0.15) !important;
}

/* If Gradio uses a custom checkbox role */
#manual-approval-checkbox [role="checkbox"] {
    border: 2px solid #0f172a !important;
    border-radius: 6px !important;
    background: #ffffff !important;
}

#manual-approval-checkbox [role="checkbox"][aria-checked="true"] {
    background: #0f172a !important;
    border-color: #0f172a !important;
}
"""


def clean_optional_text(value: str) -> str | None:
    """Return cleaned text or None when input is empty."""
    if not value or not value.strip():
        return None

    return value.strip()


def build_lead_from_input(
    company_name: str,
    website: str,
    industry: str,
    target_role: str,
    pain_point: str,
    recipient_name: str,
    recipient_email: str,
) -> Lead:
    """Create a validated lead from Gradio input."""
    return Lead(
        company_name=company_name.strip(),
        website=clean_optional_text(website),
        industry=industry.strip(),
        target_role=target_role.strip(),
        pain_point=pain_point.strip(),
        recipient_name=clean_optional_text(recipient_name),
        recipient_email=clean_optional_text(recipient_email),
    )


def build_sender_from_input(
    sender_name: str,
    sender_company: str,
    sender_offer: str,
    credibility_notes: str,
    calendar_link: str,
) -> SenderProfile:
    """Create a sender profile from Gradio input."""
    return SenderProfile(
        sender_name=clean_optional_text(sender_name),
        sender_company=clean_optional_text(sender_company),
        sender_offer=clean_optional_text(sender_offer),
        credibility_notes=clean_optional_text(credibility_notes),
        calendar_link=clean_optional_text(calendar_link),
    )


def format_validation_error(error: ValidationError) -> str:
    """Format Pydantic validation errors for the UI."""
    messages = []

    for item in error.errors():
        field_name = item["loc"][0]
        messages.append(f"- {field_name}: {item['msg']}")

    return "Please fix the following fields:\n\n" + "\n".join(messages)


async def run_manager_agent_from_ui(
    company_name: str,
    website: str,
    industry: str,
    target_role: str,
    pain_point: str,
    recipient_name: str,
    recipient_email: str,
    sender_name: str,
    sender_company: str,
    sender_offer: str,
    credibility_notes: str,
    calendar_link: str,
) -> tuple[str, str, str, str, str, str, str, str, str]:
    """Run the outreach manager agent and return UI fields."""
    if not AppConfig.has_openai_key():
        message = "Please add a valid OPENAI_API_KEY in your .env file."
        return "", "", message, "Unknown", "N/A", "N/A", "No", message, "❌ Missing OpenAI API key."

    try:
        lead = build_lead_from_input(company_name=company_name, website=website, industry=industry, target_role=target_role, pain_point=pain_point, recipient_name=recipient_name, recipient_email=recipient_email)
    except ValidationError as error:
        message = format_validation_error(error)
        return "", "", message, "Unknown", "N/A", "N/A", "No", message, "❌ Lead validation failed."

    try:
        sender = build_sender_from_input(sender_name=sender_name, sender_company=sender_company, sender_offer=sender_offer, credibility_notes=credibility_notes, calendar_link=calendar_link)
    except ValidationError as error:
        message = format_validation_error(error)
        return "", "", message, "Unknown", "N/A", "N/A", "No", message, "❌ Sender validation failed."

    try:
        result = await run_outreach_manager(lead, sender)
    except Exception as error:
        message = f"Something went wrong while running the manager agent:\n\n{error}"
        return "", "", message, "Unknown", "N/A", "N/A", "No", message, "❌ Agent workflow failed."

    ready_text = "Yes" if result.ready_to_send else "No"

    review_text = (
        "Research Summary:\n"
        + result.research_summary
        + "\n\nFinal Review:\n"
        + result.review_summary
    )

    research_source_text = result.research_source or "Unknown"
    quality_text = f"{result.email_quality_score}/10"
    spam_risk_text = result.spam_risk.capitalize()

    status_message = (
        "✅ Final draft is ready for manual review."
        if result.ready_to_send
        else "⚠️ Final draft needs manual review before creating a Gmail draft."
    )

    return result.final_subject, result.final_body, review_text, research_source_text, quality_text, spam_risk_text, ready_text, result.recommended_next_action, status_message


def create_draft_from_ui(
    recipient_email: str,
    subject: str,
    body: str,
    ready_to_send: str,
    manual_approval: bool,
) -> str:
    """Create a Gmail draft from the reviewed or manually approved email fields."""
    is_ready = ready_to_send.strip().lower() == "yes"

    if not is_ready and not manual_approval:
        return "⚠️ Draft was not created because the agent marked this email as not ready.\n\nIf you have manually reviewed and edited the subject/body, tick the manual approval checkbox and try again."

    if not recipient_email or not recipient_email.strip():
        return "❌ Please enter a recipient email before creating a Gmail draft."

    if not subject or not subject.strip():
        return "❌ Please enter a subject before creating a Gmail draft."

    if not body or not body.strip():
        return "❌ Please enter an email body before creating a Gmail draft."

    try:
        result = create_gmail_draft(recipient_email=recipient_email.strip(), subject=subject.strip(), body=body.strip())

        if is_ready:
            return f"✅ Gmail draft created using **Gmail API**.\n\n{result}"

        return f"✅ Gmail draft created after manual approval using **Gmail API**.\n\nNote: The agent marked this email as not fully ready, but you approved it manually.\n\n{result}"

    except Exception as error:
        return f"❌ Could not create Gmail draft: {error}"


def load_waitrose_example() -> tuple[str, str, str, str, str, str, str, str, str, str, str, str]:
    """Load a retail example into the UI."""
    return (
        "Waitrose",
        "https://www.waitrose.com",
        "Retail grocery and supermarket operations",
        "Store Operations Manager",
        "Long checkout queues during peak shopping hours and difficulty balancing staff allocation with customer demand",
        "Sarah Ahmed",
        "test@example.com",
        "Navid Hejazi",
        "Tensator",
        "We help organisations improve queue visibility, customer flow, and waiting-area management using queue management systems, call-forward technology, virtual queueing, and structured operational reporting.",
        "Tensator is a queue-management and crowd-control specialist. Avoid guaranteed performance claims unless site-specific evidence is available.",
        "",
    )


def load_airport_example() -> tuple[str, str, str, str, str, str, str, str, str, str, str, str]:
    """Load an airport example into the UI."""
    return (
        "Birmingham Airport",
        "https://www.birminghamairport.co.uk",
        "Airport passenger flow and terminal operations",
        "Passenger Operations Manager",
        "Passenger congestion during busy departure periods and difficulty identifying bottlenecks across check-in, security, and waiting areas",
        "James Taylor",
        "test@example.com",
        "Navid Hejazi",
        "Tensator",
        "We help airport teams improve queue visibility, passenger flow, and waiting-area management using queue management systems, call-forward technology, virtual queueing, and structured operational reporting.",
        "Tensator is a queue-management and crowd-control specialist. Avoid guaranteed performance claims unless site-specific evidence is available.",
        "https://calendar.app.google/your-link",
    )


with gr.Blocks(
    title=AppConfig.app_name,
    css=CUSTOM_CSS,
    theme=gr.themes.Soft(
        primary_hue="blue",
        neutral_hue="slate",
    ),
) as demo:
    gr.HTML(
        f"""
        <div id="app-header">
            <h1>{AppConfig.app_name}</h1>
            <p>
                AI-assisted outreach workflow for company research, cold email drafting,
                review, improvement, and Gmail draft creation.
            </p>
        </div>
        """
    )

    status_output = gr.Markdown("")

    with gr.Row():
        waitrose_example_button = gr.Button("Load Retail Example")
        airport_example_button = gr.Button("Load Airport Example")
        clear_button = gr.Button("Clear Form")

    with gr.Group(elem_classes=["section-card"]):
        gr.Markdown("## 1. Lead Information")

        with gr.Row(equal_height=False):
            with gr.Column(scale=1):
                company_name_input = gr.Textbox(
                    label="Company Name",
                    placeholder="Example: Birmingham Airport",
                )

                website_input = gr.Textbox(
                    label="Company Website",
                    placeholder="Example: https://www.birminghamairport.co.uk",
                )

                industry_input = gr.Textbox(
                    label="Industry",
                    placeholder="Example: Airport passenger flow and terminal operations",
                )

                pain_point_input = gr.Textbox(
                    label="Pain Point",
                    lines=3,
                    placeholder=(
                        "Example: Passenger congestion during busy departure periods "
                        "and difficulty identifying bottlenecks across waiting areas"
                    ),
                )

            with gr.Column(scale=1):
                target_role_input = gr.Textbox(
                    label="Target Role",
                    placeholder="Example: Passenger Operations Manager",
                )

                recipient_name_input = gr.Textbox(
                    label="Recipient Name",
                    placeholder="Example: Sarah Ahmed",
                )

                recipient_email_input = gr.Textbox(
                    label="Recipient Email",
                    placeholder="Example: test@example.com",
                )

    with gr.Group(elem_classes=["section-card"]):
        gr.Markdown("## 2. Sender Profile")

        with gr.Row(equal_height=False):
            with gr.Column(scale=1):
                sender_name_input = gr.Textbox(
                    label="Sender Name",
                    placeholder="Example: Navid Hejazi",
                )

                sender_company_input = gr.Textbox(
                    label="Sender Company",
                    placeholder="Example: Tensator",
                )

                sender_offer_input = gr.Textbox(
                    label="Sender Offer",
                    lines=5,
                    placeholder=(
                        "Example: We help organisations improve queue visibility, "
                        "customer flow, and waiting-area management."
                    ),
                )

            with gr.Column(scale=1):
                credibility_notes_input = gr.Textbox(
                    label="Credibility Notes",
                    lines=5,
                    placeholder=(
                        "Example: Tensator is a queue-management and crowd-control "
                        "specialist. Avoid guaranteed claims unless evidence is available."
                    ),
                )

                calendar_link_input = gr.Textbox(
                    label="Calendar Link",
                    placeholder="Example: https://calendar.app.google/your-link",
                )

    run_manager_button = gr.Button(
        "Generate Final Email Draft",
        elem_classes=["primary-button"],
    )

    with gr.Group(elem_classes=["section-card"]):
        gr.Markdown("## 3. Final Email Draft")

        final_subject_output = gr.Textbox(
            label="Subject",
            lines=1,
            interactive=True,
        )

        final_body_output = gr.Textbox(
            label="Email Body",
            lines=14,
            interactive=True,
        )

    with gr.Group(elem_classes=["section-card"]):
        gr.Markdown("## 4. Review and Decision")

        with gr.Row():
            research_source_output = gr.Textbox(
                label="Research Source",
                lines=1,
                interactive=False,
            )

            quality_score_output = gr.Textbox(
                label="Quality Score",
                lines=1,
                interactive=False,
            )

            spam_risk_output = gr.Textbox(
                label="Spam Risk",
                lines=1,
                interactive=False,
            )

            ready_output = gr.Textbox(
                label="Ready for Gmail Draft",
                lines=1,
                interactive=False,
            )

        next_action_output = gr.Textbox(
            label="Recommended Next Action",
            lines=3,
            interactive=False,
        )

        review_output = gr.Textbox(
            label="Research and Final Review",
            lines=10,
            interactive=False,
        )

    with gr.Group(elem_classes=["section-card"]):
        gr.Markdown("## 5. Gmail Draft")

        gr.HTML(
            """
            <div class="gmail-draft-note">
                Review the final email first. This button creates a Gmail draft only;
                it will not send the email automatically.
            </div>
            """
        )

        manual_approval_checkbox = gr.Checkbox(
            label="I manually reviewed this email and approve creating a Gmail draft.",
            value=False,
            elem_id="manual-approval-checkbox",
        )

        create_draft_button = gr.Button(
            "Create Gmail Draft",
            elem_classes=["primary-button"],
        )

        draft_status_output = gr.Markdown()

    lead_inputs = [
        company_name_input,
        website_input,
        industry_input,
        target_role_input,
        pain_point_input,
        recipient_name_input,
        recipient_email_input,
    ]

    sender_inputs = [
        sender_name_input,
        sender_company_input,
        sender_offer_input,
        credibility_notes_input,
        calendar_link_input,
    ]

    all_inputs = lead_inputs + sender_inputs

    run_manager_button.click(
        fn=run_manager_agent_from_ui,
        inputs=all_inputs,
        outputs=[
            final_subject_output,
            final_body_output,
            review_output,
            research_source_output,
            quality_score_output,
            spam_risk_output,
            ready_output,
            next_action_output,
            status_output,
        ],
    )

    create_draft_button.click(
        fn=create_draft_from_ui,
        inputs=[
            recipient_email_input,
            final_subject_output,
            final_body_output,
            ready_output,
            manual_approval_checkbox,
        ],
        outputs=draft_status_output,
    )

    waitrose_example_button.click(
        fn=load_waitrose_example,
        inputs=[],
        outputs=all_inputs,
    )

    airport_example_button.click(
        fn=load_airport_example,
        inputs=[],
        outputs=all_inputs,
    )

    clear_button.click(
        fn=lambda: ("", "", "", "", "", "", "", "", "", "", "", ""),
        inputs=[],
        outputs=all_inputs,
    )


if __name__ == "__main__":
    demo.launch()