---
title: Alaa Digital Twin
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 6.34.0
app_file: app.py
python_version: '3.11'
---

# Week 7 — Agent Foundations

A manual Python agent loop for the ATHAR Initiative. The model requests tools;
Python validates and executes them. No agent framework is used. OpenAI's SDK is
an API client, not the tool executor. Professional bio is a draft for owner review.

## Run locally (Windows PowerShell)

Extract this project and open its folder in VS Code. Run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Enter your own key in the masked field in the app. Optionally set `OPENAI_API_KEY` in `.env` for local use. Never paste it into chat, screenshots,
or a repository. The default model is `gpt-4.1-mini`; change `OPENAI_MODEL` if needed.
Then run:

```powershell
python -m unittest discover -s tests -v
python app.py
```

Open the local URL printed by Gradio. If PowerShell blocks activation, use
`.\.venv\Scripts\python.exe` instead of `python` without activating.
On macOS/Linux: `python3 -m venv .venv`, `source .venv/bin/activate`, and
`cp .env.example .env`; remaining commands are the same.

## Files

| File | Responsibility |
|---|---|
| config.py | Environment configuration, biography and system prompt |
| tools.py | Four manually defined schemas, bounded AST arithmetic, explicit dispatch, notifications |
| agent.py | Model calls, history, assistant/tool ordering, error feedback and 8-iteration guard |
| app.py | ChatInterface, isolated browser chat history and opt-in controls |
| about_me.md | Short professional context; review before publishing |
| tests/test_project.py | Offline tests with a fake model and mocked notification delivery |

## Notifications and privacy

Set `PUSHOVER_TOKEN` and `PUSHOVER_USER` for Pushover, or set `NTFY_TOPIC`
(and optionally `NTFY_TOKEN`) for ntfy.sh. No configured provider means print-only
fallback. Fallback messages can appear in server logs; this is disclosed in the UI.
The tool returns whether a push was accepted or only printed. No contact database
is created. Notification providers may retain messages under their own policies.

Contact and question notifications require separate explicit app checkboxes,
both off by default. Consent is enforced in dispatch, not merely in the prompt.
The contact tool also requires the assistant to obtain a follow-up request and
valid name/email. Ordinary logs redact notification arguments/results; the required
fallback intentionally prints the consented notification. Question email/phone
redaction is best effort; it cannot guarantee removal of all personal information.
Messages and selected chat history are sent to OpenAI. Avoid sensitive data.
A random ntfy topic is an access capability, not a guarantee of private storage;
prefer authenticated notification configuration for personal data.

## Safe execution

Only four explicit DISPATCH entries exist; unknown tools return error strings.
JSON arguments are validated again in Python, including rejecting extra properties.
Arithmetic accepts numeric literals, +, -, *, /, //, %, ** and unary +/- only.
Expression length, AST size, exponent and numeric magnitude are bounded.
No eval, dynamic imports, filesystem tools or globals lookup are used.
There is an 8-model-call guard and a 16-tool-call cap per model response.
The same exact notification call is suppressed within a turn; suppression does
not persist across turns. Tool arguments/results are untrusted. This educational
app still needs service-level cost/rate controls for heavy public traffic.

## GitHub

Create a repository named `Week07_Digital_Twin_Agent`. Before pushing, review
`about_me.md`, the tracked file list, and confirm `.env` is excluded:

```powershell
git init
git add .
git status
git check-ignore .env
git commit -m "Build manual Digital Twin agent with safe tools and tests"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Week07_Digital_Twin_Agent.git
git push -u origin main
```

Do not replace an existing repository or commit private credentials.

## Hugging Face Spaces

1. Create a new public **Gradio** Space under your account.
2. Upload project files, including README, requirements, bio and the four modules.
   Exclude `.env`, `.venv`, caches and private files.
3. Visitors can supply their own key in the UI; no owner API key is required.
   Optional owner fallback OPENAI_API_KEY and notification credentials go in Space
   Secrets only. Set OPENAI_MODEL as a variable if desired.
4. Wait for the build, inspect logs, and test the checklist in TESTING.md.
5. Submit `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE`.

The public URL does not exist until deployment succeeds. No live model or push
notification is verified by the offline unit tests.

## References

- Assignment: Week7_Task.pdf (ITI/ATHAR; primary requirements)
- https://developers.openai.com/api/docs/guides/function-calling
- https://www.gradio.app/docs/gradio/chatinterface
- https://huggingface.co/docs/hub/spaces-config-reference

## Visitor API key edition

No owner key is bundled. Visitors enter a key in a masked textbox. The key is sent
to the hosting server, used by a request-local OpenAI client and is never put in
model messages, environment variables or application files. Do not use an untrusted
host. Clear the field and close the tab afterwards. Chat saving, flagging and
Gradio analytics are disabled. Masking does not make this a browser-only integration.
API visibility is not authentication or abuse protection.

Optional owner-funded fallback keys go in Space Secrets, never in code. This makes
owner-funded calls available to public visitors. Leave it unset for visitor-only use.
The available owner's key reached its project spend limit, so real model responses
remain unverified. Offline tests use a fake model. No public URL exists until deployed.

Review about_me.md before publishing. For hosting, check current account eligibility
on the Space creation page; do not assume a paid plan is required or free hosting
is available until checking your account.
