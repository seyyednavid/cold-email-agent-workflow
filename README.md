# Cold Email MCP Assistant

A human-in-the-loop cold outreach assistant that uses an AI agent workflow to research a company, generate a personalized cold email, review and improve the draft, and create a Gmail draft for final manual review.

The project combines:

* **Tavily MCP** for company research
* **OpenAI Agents SDK** for multi-agent workflow orchestration
* **Gmail API** for reliable Gmail draft creation
* **Pydantic** for structured validation
* **Gradio** for the user interface
* **OpenAI tracing** for workflow debugging and inspection

The app does **not** send emails automatically. It only creates Gmail drafts after the user has reviewed the final email.

---

## Project Purpose

The purpose of this project is to demonstrate a safer, structured, and human-controlled workflow for B2B cold outreach.

The assistant helps the user:

1. Enter lead and sender information.
2. Research the target company using Tavily MCP.
3. Generate a personalized cold email.
4. Review the email for clarity, spam risk, unsupported claims, personalization, and call-to-action quality.
5. Improve the email when needed.
6. Display the final research source, quality score, spam risk, and readiness decision.
7. Create a Gmail draft after the user reviews the final result.

The final sending decision always remains with the user.

---

## Current Version

This stable version includes:

* Multi-agent workflow using the **OpenAI Agents SDK**
* Company research using **Tavily MCP**
* Gmail draft creation using the **Gmail API**
* Structured data models using **Pydantic**
* A clean **Gradio UI**
* Editable final subject and email body
* Recipient name support for better personalization
* Research source display
* Email quality score display
* Spam risk display
* Ready-for-draft decision
* Manual approval checkbox
* OpenAI tracing for debugging agent behavior

Gmail draft creation is intentionally handled through the Gmail API because it is stable, reliable, and suitable for this local workflow. Tavily is integrated through MCP to demonstrate external tool use via the Model Context Protocol.

---

## User Interface

### Lead and Sender Input

The user enters company information, contact details, pain point, and sender profile details.

The lead section includes:

* Company name
* Company website
* Industry
* Pain point
* Target role
* Recipient name
* Recipient email

The sender profile includes:

* Sender name
* Sender company
* Sender offer
* Credibility notes
* Optional calendar link

![Lead and sender input](docs/images/01-lead-sender.jpg)

---

### Final Email Draft

After the agent workflow runs, the app returns a final subject line and editable email body.

The user can manually adjust the subject or body before creating the Gmail draft.

![Generated email draft](docs/images/02-generated-email-draft.jpg)

---

### Review and Decision

The app displays:

* Research source
* Quality score
* Spam risk
* Ready-for-Gmail-draft decision
* Recommended next action
* Research and final review summary

This helps the user understand whether the draft is safe enough for manual review.

![Gmail draft created](docs/images/03-gmail-draft-created.jpg)

---

### Gmail Draft Creation

After review, the app creates a Gmail draft using the Gmail API.

The email is **not sent automatically**.

![Gmail draft status](docs/images/04-gmail-draft-status.jpg)

---

## Agent Workflow

The main workflow is:

```text
Lead input
→ Company research with Tavily MCP
→ Email writing
→ Email review
→ Email improvement if needed
→ Final review
→ Ready-for-draft decision
→ Gmail draft creation with Gmail API
```

The outreach manager agent coordinates the workflow and calls the required tools in sequence.

---

## Agents

### Outreach Manager Agent

Coordinates the full workflow. It decides when to research, write, review, improve, and return the final result.

It is responsible for:

* Calling the tools in the correct order
* Avoiding repeated unnecessary tool calls
* Returning a structured result for the UI
* Ensuring manual review remains required

### Company Research Agent

Summarizes the target company using Tavily research results.

It produces:

* Company summary
* Likely challenges
* Personalization points
* Email angle
* Source notes
* Research source

### Email Writer Agent

Creates the first cold email draft using:

* Lead information
* Recipient name
* Company research
* Sender profile
* Sender offer
* Credibility notes

The writer is instructed to avoid unsupported claims and keep the tone professional, cautious, and human.

### Email Reviewer Agent

Reviews the email for:

* Unsupported claims
* Spam risk
* CTA clarity
* Personalization
* Clarity
* Generic wording
* Sales-heavy phrasing
* Formatting issues
* Sign-off placement

### Email Improver Agent

Improves the draft using reviewer feedback while keeping the message concise, relevant, and cautious.

---

## Tools

The outreach manager agent uses these tools:

* `research_company_tool`
* `write_email_tool`
* `review_email_tool`
* `improve_email_tool`
* `decide_ready_to_send_tool`

Gmail draft creation is handled separately after the final review so the user can inspect and edit the email before creating a draft.

---

## MCP Usage

This project uses MCP where it provides clear value.

### Tavily MCP

Tavily MCP is used for external company research. It allows the research step to be handled as an external tool integration inside the agent workflow.

The research flow is:

```text
Try Tavily MCP
→ If needed, fall back to Tavily API
→ If needed, use basic user-input fallback
```

This prevents the workflow from failing when external search is unavailable or incomplete.

### Gmail Draft Creation

Gmail draft creation is handled through the Gmail API for reliability and simplicity.

A remote Gmail MCP integration and a local Gmail MCP wrapper were explored during development. The stable version uses Gmail API directly because it is simpler, more reliable, and easier to maintain for this local Gradio application.

This gives the project a practical architecture:

```text
Research: Tavily MCP
Draft creation: Gmail API
```

---

## Human-in-the-Loop Design

The assistant is intentionally designed with manual review.

The user can:

* Edit the final subject
* Edit the final email body
* Review the research source
* Review the quality score
* Review the spam risk
* Review the recommended next action
* Create a Gmail draft only after checking the result

If the agent marks the email as not ready, the user can still manually review and approve draft creation using the manual approval checkbox.

The app never sends emails automatically.

---

## Safety and Quality Controls

The app includes several safeguards:

* Structured Pydantic schemas
* Agent review before Gmail draft creation
* Unsupported-claim detection
* Spam-risk assessment
* CTA placement checks
* Research source visibility
* Quality score display
* Manual approval before draft creation
* No automatic email sending

The system avoids:

* Guaranteed performance claims
* Fake case studies
* Invented statistics
* Unsupported customer outcomes
* Overly aggressive sales language
* Claims of proven results unless evidence is provided

---

## Tracing

The project uses OpenAI tracing to inspect the agent workflow.

Tracing helps debug:

* Which tools were called
* How long each step took
* Whether the manager agent followed the expected workflow
* Where errors occurred
* How the final email was produced

This is useful for understanding and improving multi-agent behavior.

---

## Project Structure

```text
cold_email_mcp/
├── app.py
├── README.md
├── requirements.txt
├── credentials.json              # local only, not committed
├── token.json                    # local only, not committed
├── docs/
│   └── images/
│       ├── 01-lead-sender.jpg
│       ├── 02-generated-email-draft.jpg
│       ├── 03-gmail-draft-created.jpg
│       └── 04-gmail-draft-status.jpg
└── src/
    ├── agents/
    │   ├── company_research_agent.py
    │   ├── improve_agent.py
    │   ├── manager_agent.py
    │   ├── reviewer_agent.py
    │   └── writer_agent.py
    ├── tools/
    │   ├── gmail_draft_tool.py
    │   ├── manager_tools.py
    │   ├── tavily_mcp_tool.py
    │   └── web_search_tool.py
    ├── config.py
    └── schemas.py
```

---

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install requirements:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENAI_MODEL=gpt-4.1-mini
```

---

## Gmail Draft Setup

Gmail draft creation uses local Google OAuth credentials.

Required local files:

```text
credentials.json
token.json
```

These files are not included in the repository and must not be committed.

If Gmail draft creation is not configured, the research and email generation workflow can still be tested, but draft creation will fail until Gmail authentication is set up.

---

## Running the App

Start the Gradio app:

```bash
python app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://127.0.0.1:7860
```

---

## Example Use Cases

### Retail Operations

A store operations manager dealing with long checkout queues, customer-flow issues, and staff allocation challenges.

### Airport Operations

A passenger operations manager dealing with congestion during busy departure periods and difficulty identifying bottlenecks across check-in, security, and waiting areas.

### Queue Management Outreach

A sender from a queue-management company can use the app to prepare cautious, personalized outreach emails for retail, airport, public-sector, or service-environment leads.

---

## Current Limitations

This project does not guarantee email deliverability.

Whether an email goes to the inbox or spam depends on external factors such as:

* Sender domain reputation
* SPF, DKIM, and DMARC configuration
* Recipient mailbox filtering
* Email content and links
* Previous communication history

Other limitations:

* Company research can sometimes be generic.
* The reviewer can sometimes be conservative.
* Gmail draft creation requires local Google OAuth setup.
* The app creates drafts only; it does not send emails.
* The app does not currently store lead history or generated emails in a database.

---

## Roadmap

Possible future improvements:

* Deploy the app to a cloud environment
* Add optional database support for lead and draft history
* Add CSV export for generated drafts
* Add better source display for research results
* Add more detailed deliverability guidance
* Add optional guardrails for input validation
* Add authentication for multi-user deployment
* Add campaign-level lead management

---

## Security Notes

Do not commit sensitive files.

Add these to `.gitignore`:

```gitignore
.env
.venv/
__pycache__/
*.pyc
credentials.json
token.json
*.log
```

The `.env` file stores API keys such as:

```text
OPENAI_API_KEY
TAVILY_API_KEY
```

The `credentials.json` and `token.json` files are used for Gmail authentication and must remain private.

---

## Version Notes

### v0.3.0 — Final UI Polish and Human Review Version

* Added recipient name field
* Moved pain point under company context
* Added research source display
* Added quality score display
* Added spam risk display
* Renamed readiness field to “Ready for Gmail Draft”
* Improved UI layout
* Updated screenshots
* Gmail draft creation remains handled through Gmail API
* Tavily research remains handled through MCP

### v0.2.0 — Tavily MCP + Gmail API Stable Version

* Tavily MCP research integration added
* Gmail draft creation handled through Gmail API
* Agent workflow improved
* Manual approval workflow added
* Gradio UI redesigned
* OpenAI tracing enabled
* Safety review and ready-to-send decision added

### Previous Experiments

A remote Gmail MCP integration and a local Gmail MCP wrapper were tested. The current stable version uses Gmail API directly for draft creation because it is more reliable and simpler for this local application.

---

## Suggested Project Name

**Cold Email MCP Assistant**

Alternative names:

* **Cold Outreach Agent Assistant**
* **Cold Email Agent Workflow**
* **MCP-Powered Outreach Assistant**

---

## Disclaimer

This project is for educational and workflow demonstration purposes. It helps generate and review cold outreach drafts, but users must manually review all emails before sending.
