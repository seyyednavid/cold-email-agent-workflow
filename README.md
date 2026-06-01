# Cold Email MCP-Ready Agent Assistant

A human-in-the-loop cold outreach assistant that uses an agent workflow to research a company, write a cold email, review it, improve it, and create a Gmail draft for manual review.

This version is **MCP-ready**: external actions such as research and Gmail draft creation are isolated behind tool interfaces, so they can later be replaced with official MCP servers.

## Project Purpose

The aim of this project is to demonstrate an agent-based workflow for safer and more structured B2B cold outreach.

The assistant helps a user:

1. Enter lead and sender information.
2. Research the target company.
3. Generate a personalized outreach email.
4. Review the email for clarity, spam risk, unsupported claims, and CTA quality.
5. Improve the email if needed.
6. Create a Gmail draft after manual review.

The app does **not** send emails automatically. It creates a Gmail draft so the user remains in control.

## Current Version

This first stable version uses:

* OpenAI Agents SDK for the agent workflow
* A manager agent to coordinate the workflow
* Specialized agents for research, writing, reviewing, and improving
* Tavily API through a Python tool wrapper for company research
* Gmail API through a Python tool wrapper for Gmail draft creation
* Gradio for the user interface
* OpenAI tracing for debugging and inspecting agent/tool behavior
* Pydantic schemas for structured input/output validation

## Project Structure

```text
cold_email_mcp/
├── app.py
├── requirements.txt
├── README.md
├── src/
│   ├── agents/
│   │   ├── company_research_agent.py
│   │   ├── improve_agent.py
│   │   ├── manager_agent.py
│   │   ├── reviewer_agent.py
│   │   └── writer_agent.py
│   ├── tools/
│   ├── config.py
│   └── schemas.py

## Future MCP Version

The current version is designed so that API-based tools can be replaced with MCP tools later.

Planned MCP upgrades:

* Replace Tavily API wrapper with Tavily MCP server
* Replace Gmail API draft creation with official Gmail MCP server
* Keep the same manager-agent workflow
* Keep the same UI and human review process

## Agent Workflow

The main workflow is:

```text
Lead input
→ Company research
→ Email writing
→ Email review
→ Email improvement if needed
→ Final review
→ Ready-to-send decision
→ Gmail draft creation
```

The manager agent controls this process and calls the available tools in order.

## Agents

### Outreach Manager Agent

Coordinates the full workflow. It decides when to research, write, review, improve, and return the final result.

### Company Research Agent

Summarizes the target company, likely challenges, personalization points, and outreach angle.

### Email Writer Agent

Creates the first cold email draft using the lead, research, and sender profile.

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

Improves the draft using the reviewer’s feedback while keeping the email cautious, concise, and relevant.

## Tools

The manager agent uses tool wrappers for each step:

* `research_company_tool`
* `write_email_tool`
* `review_email_tool`
* `improve_email_tool`
* `decide_ready_to_send_tool`

Gmail draft creation is handled separately from the main generation workflow so that the user can review the final email before creating a draft.

## Human-in-the-Loop Design

The assistant is intentionally designed with manual review.

The user can:

* Edit the final subject
* Edit the final email body
* Review the agent’s safety decision
* Create a Gmail draft only after reviewing the result

If the agent marks the email as not ready, the user can still manually review and approve the draft creation.

## Safety and Quality Controls

The app uses several safeguards:

* Structured Pydantic schemas
* Agent review before draft creation
* Unsupported-claim detection
* Spam-risk assessment
* CTA placement checks
* Manual review before Gmail draft creation
* No automatic email sending

The system avoids claiming guaranteed results, fake case studies, invented statistics, or unsupported customer outcomes.

## Tracing

The project uses OpenAI tracing to inspect the agent workflow.

Tracing helps debug:

* Which tools were called
* How long each step took
* Whether the manager agent followed the expected workflow
* Where errors occurred
* How the final email was produced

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
```

If Gmail draft creation is enabled, also configure the required Gmail credentials according to your local setup.

## Gmail Draft Setup

For the current version, Gmail draft creation uses local Google OAuth files.

Required local files:

- `credentials.json`
- `token.json`

These files are not included in the repository and must not be committed.

If Gmail draft creation is not configured, the rest of the agent workflow can still be tested, but Gmail draft creation will fail until authentication is set up.

## Running the App

Start the Gradio app:

```bash
python app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://127.0.0.1:7860
```

## Example Use Cases

### Retail Example

A store operations manager dealing with long checkout queues and staff allocation challenges.

### Airport Example

A passenger operations manager dealing with congestion during busy departure periods and difficulty identifying bottlenecks across waiting areas.

## Current Limitations

This version does not guarantee email deliverability. Whether an email goes to inbox or spam depends on external factors such as:

* Sender domain reputation
* SPF, DKIM, and DMARC configuration
* Recipient mailbox filtering
* Email content and links
* Previous communication history

The app creates reviewable drafts, but final sending and deliverability are outside the agent workflow.

Other limitations:

* Tavily and Gmail are currently integrated through API/tool wrappers, not MCP servers.
* Company research may sometimes be generic.
* The reviewer may sometimes be conservative.
* A recipient name field could improve personalization.
* The Gmail draft tool requires separate authentication setup.

## Roadmap

Planned improvements:

* Add recipient name input
* Add Tavily MCP integration
* Add official Gmail MCP integration
* Improve deliverability guidance
* Add saved email history
* Add export to CSV or database
* Add better UI status indicators
* Add optional output guardrails

## Security Notes

This project uses local environment variables and Google authentication files.

Do not commit the following files:

- `.env`
- `credentials.json`
- `token.json`
- `.venv/`
- `__pycache__/`

The `.env` file stores API keys such as `OPENAI_API_KEY` and `TAVILY_API_KEY`.

The `credentials.json` and `token.json` files are used for Gmail authentication and must remain private.

## Version Notes

### v0.1.0 — Stable MCP-Ready Version

* Agent workflow implemented
* Company research added
* Email writer/reviewer/improver agents added
* Gmail draft creation added
* Gradio UI improved
* OpenAI tracing enabled
* Manual review workflow included
* Manual approval checkbox added for drafts marked not ready

### Future v0.2.0 — MCP Integration Version

Planned:

* Replace Tavily API wrapper with Tavily MCP server
* Replace Gmail API wrapper with Gmail MCP server
* Keep the same user-facing workflow
* Keep manual approval before sending/draft creation

## Suggested Project Name

**Cold Email MCP-Ready Agent Assistant**

After MCP servers are fully integrated, the project can be renamed to:

**Cold Email MCP Assistant**

## Disclaimer

This project is for educational and workflow demonstration purposes. It helps generate and review cold outreach drafts, but users must manually review all emails before sending.
