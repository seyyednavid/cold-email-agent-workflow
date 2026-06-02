# Cold Email MCP Assistant

A human-in-the-loop cold outreach assistant that uses an agent workflow to research a company, generate a personalized cold email, review and improve the draft, and create a Gmail draft for final manual review.

The project combines:

* **Tavily MCP** for company research
* **OpenAI Agents SDK** for multi-agent workflow orchestration
* **Gmail API** for reliable Gmail draft creation
* **Gradio** for the user interface
* **OpenAI tracing** for debugging and workflow inspection

The app does **not** send emails automatically. It only creates Gmail drafts after the user has reviewed the final email.

---

## Project Purpose

The purpose of this project is to demonstrate a safer, structured, and human-controlled workflow for B2B cold outreach.

The assistant helps the user:

1. Enter lead and sender information.
2. Research the target company using Tavily MCP.
3. Generate a personalized cold email.
4. Review the email for clarity, spam risk, unsupported claims, and call-to-action quality.
5. Improve the email when needed.
6. Create a Gmail draft after the user reviews the final result.

The final sending decision always remains with the user.

---

## Current Version

This stable version uses:

* **OpenAI Agents SDK** for the agent workflow
* **Tavily MCP server** for company research
* **Gmail API** for Gmail draft creation
* **Pydantic** for structured input and output validation
* **Gradio** for the web interface
* **OpenAI tracing** for workflow debugging and inspection
* A manual approval checkbox for drafts marked as not fully ready

Gmail draft creation is intentionally handled through the Gmail API because it is stable, reliable, and suitable for this local workflow. Tavily is integrated through MCP to demonstrate external tool use via the Model Context Protocol.

---

## User Interface

### Lead and Sender Input

The user enters lead information such as company name, website, industry, target role, pain point, and recipient email. The sender profile includes sender name, company, offer, credibility notes, and an optional calendar link.

![Lead and sender input](docs/images/01-lead-sender.jpg)

---

### Final Email Draft

After the agent workflow runs, the app returns a final subject line and editable email body. The user can manually adjust the subject or body before creating the Gmail draft.

![Generated email draft](docs/images/02-generated-email-draft.jpg)

---

### Gmail Draft Creation

After review, the app creates a Gmail draft using the Gmail API. The email is not sent automatically.

![Gmail draft created](docs/images/03-gmail-draft-created.jpg)

The app also confirms draft creation in the UI.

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
→ Ready-to-send decision
→ Gmail draft creation with Gmail API
```

The manager agent coordinates the workflow and calls the required tools in sequence.

---

## Agents

### Outreach Manager Agent

Coordinates the full workflow. It decides when to research, write, review, improve, and return the final result.

### Company Research Agent

Summarizes the target company, likely challenges, personalization points, and outreach angle using research results from Tavily MCP.

### Email Writer Agent

Creates the first cold email draft using the lead information, sender profile, and company research.

### Email Reviewer Agent

Reviews the email for:

* Unsupported claims
* Spam risk
* CTA quality
* Personalization
* Clarity
* Generic or sales-heavy wording
* Formatting issues
* Whether the email ends correctly

### Email Improver Agent

Improves the draft using reviewer feedback while keeping the message concise, cautious, and relevant.

---

## Tools

The manager agent uses tool wrappers for each step:

* `research_company_tool`
* `write_email_tool`
* `review_email_tool`
* `improve_email_tool`
* `decide_ready_to_send_tool`

Gmail draft creation is handled separately after the final review, so the user can inspect and edit the email before creating a draft.

---

## MCP Usage

This project uses MCP where it provides clear value.

### Tavily MCP

Tavily MCP is used for external company research. It allows the research step to be handled as an external tool integration within the agent workflow.

### Gmail Draft Creation

Gmail draft creation is handled through the Gmail API for reliability and simplicity.

A remote Gmail MCP integration was investigated, but OAuth callback/session handling introduced unnecessary complexity for this local Gradio workflow. A local Gmail MCP wrapper was also tested, but the stable version keeps Gmail draft creation through the Gmail API because it is simpler, reliable, and easier to maintain.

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
* Review the agent’s safety decision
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
* Manual approval before draft creation
* No automatic email sending

The system avoids:

* Guaranteed performance claims
* Fake case studies
* Invented statistics
* Unsupported customer outcomes
* Overly aggressive sales language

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

A passenger operations manager dealing with congestion during busy departure periods and difficulty identifying bottlenecks across waiting areas.

### Queue Management Outreach

A sender from a queue-management company can use the app to prepare cautious, personalized outreach emails for retail, airport, public-sector, or service-environment leads.

---

## Current Limitations

This project does not guarantee email deliverability. Whether an email goes to the inbox or spam depends on external factors such as:

* Sender domain reputation
* SPF, DKIM, and DMARC configuration
* Recipient mailbox filtering
* Email content and links
* Previous communication history

Other limitations:

* Company research can sometimes be generic.
* The reviewer can sometimes be conservative.
* A dedicated recipient name field would improve personalization.
* Gmail draft creation requires local Google OAuth setup.
* The app creates drafts only; it does not send emails.

---

## Roadmap

Planned improvements:

* Add recipient name as a separate input field
* Improve email deliverability guidance
* Add optional saved email history
* Add export to CSV
* Add database support for leads and generated drafts
* Add better UI status indicators
* Add optional guardrails for input validation
* Improve company research summaries and source handling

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
