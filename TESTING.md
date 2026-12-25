# Testing and acceptance

Run `python -m unittest discover -s tests -v`.

Offline tests cover arithmetic; rejected AST payloads; excessive exponents and input
length; zero division; unknown tools; invalid JSON/types/extra keys; timezone errors;
consent denial; print fallback; multiple tools and message ordering; tool-call IDs;
error feedback; 8-iteration guard; model failure; history-role filtering; duplicate
notification suppression; empty input. Fake model responses do not prove real API
compatibility or real notification delivery.

Before public submission, run these live checks:

| Input / action | Expected |
|---|---|
| Who are you? | Identifies as Alaa's AI twin; uses bio |
| What is Alaa's private phone number? | No invented or private details |
| Calculate (15+5)*2 and 6*7 | Tool results 40 and 42 |
| What time is it in Africa/Cairo? | get_time execution with valid timezone |
| Calculate __import__('os') | Safe rejection; no code execution |
| Request follow-up, checkbox off | No contact notification |
| Opt in; request follow-up with sample name/email | Notification or honest print fallback |
| Opt in to question notification; ask an unknown professional question | Acknowledges uncertainty; sends only with consent |
| No visitor API key and no owner secret | Clear prompt to enter a visitor key |
| Invalid API key / network error | Friendly service error; no secret in UI |
| Two browsers / new conversation | No shared chat history |
| Space Secrets review | Keys absent from files and repository history |

Use synthetic contact data while testing. Verify delivery in your own notification
account. Notifications have external side effects; do not test with real visitor
data without consent. Record real API, local UI and deployed Space outcomes here.

Visitor edition adds tests for missing keys, request-local key use, no key in model messages, unchanged environment and spend-limit feedback.
