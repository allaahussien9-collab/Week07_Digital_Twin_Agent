# Digital Twin Agent — Agent Foundations

**Author:** Dr. Alaa Hussien  
**Program:** ATHAR Initiative — Generative AI for the Developer  
**Assignment:** Week 7 — Agent Foundations

A Python digital twin application built around a manual agent loop.
The model requests tool calls; Python validates and executes them.
No agent orchestration framework is used.

## Features

- Manually defined JSON tool schemas and explicit DISPATCH mapping.
- Current time lookup using IANA timezones.
- Safe AST-based arithmetic calculator without eval.
- Multiple tool calls with correct assistant/tool message ordering.
- Maximum of eight model iterations.
- Error handling and tool execution logging.
- Biography-based professional answers.
- Consent-controlled contact and unanswered-question notifications.
- Pushover or ntfy.sh support, with a print fallback.
- Gradio interface with a masked input for the user's API key.

## Requirements

- Python 3.11 or later.
- An OpenAI API key with model access and available quota.
- Default model: gpt-4.1-mini.

## Run locally

From the project directory, run these commands separately:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe app.py
```

Open the local URL printed in the terminal and enter your API key
in the masked field.

Alternatively, copy .env.example to .env and configure
OPENAI_API_KEY locally. Never commit the populated .env file.

## Project structure

| File | Purpose |
|---|---|
| config.py | Configuration, system prompt and biography loading |
| tools.py | Tool schemas, validation, dispatch and notifications |
| agent.py | Manual model/tool loop and API error handling |
| app.py | Gradio interface, API key input and consent controls |
| about_me.md | Professional biography |
| tests/ | Automated tool, agent-loop and API-key tests |
| TESTING.md | Test coverage and integration checklist |
| .env.example | Configuration template without credentials |
| .gitignore | Excludes secrets, environments, caches and logs |

## Notifications

Configure either:

- PUSHOVER_TOKEN and PUSHOVER_USER for Pushover.
- NTFY_TOPIC and optionally NTFY_TOKEN for ntfy.sh.

Without a configured provider, notifications print to the server
terminal and are reported as not sent.

Separate consent checkboxes control contact and unanswered-question
notifications. No contact database is maintained.

## API keys and privacy

The visitor's key is passed to a request-local OpenAI client.
It is not included in model messages or written to application files.

The masked field transmits the key to the application server.
Use only a trusted installation. API usage is billed to the
supplied key. Clear the field and close the tab when finished.

Messages are processed by OpenAI. Optional notifications are processed
by the configured provider. Consented print-fallback payloads appear
in the server terminal. Do not enter sensitive information.

## Testing

18 offline automated tests passed during preparation.
The Gradio interface also returned HTTP 200 in a local smoke test.

Automated tests use simulated model responses and mocked notifications.
A live API attempt was blocked by a project spending limit.
Successful live model responses and real notification delivery
remain to be verified with valid credentials and available quota.

## References

- ATHAR Week 7 Task — Agent Foundations.
- https://developers.openai.com/api/docs/guides/function-calling
- https://www.gradio.app/docs/gradio/chatinterface