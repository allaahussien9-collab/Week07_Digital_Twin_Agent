# Testing

## Automated tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

18 offline tests passed during preparation. Coverage includes:

- Arithmetic operations and rejection of unsafe expressions.
- Numeric limits and division by zero.
- Unknown tools and invalid JSON arguments.
- Timezone lookup and invalid timezone handling.
- Notification consent and print fallback.
- Multiple tool calls, message ordering and tool-call IDs.
- Tool error feedback and the eight-iteration guard.
- Model-service failures and history-role filtering.
- Duplicate notification suppression and empty input.
- Visitor API-key selection and spending-limit feedback.

Model responses and external notifications are simulated or mocked
in the automated tests.

## Interface verification

The Gradio interface was launched locally and returned HTTP 200.
This confirms interface availability, not successful model inference.

## Manual integration checklist

| Test | Expected result |
|---|---|
| Ask who the assistant represents | Identifies as Alaa's AI twin |
| Calculate (15+5)*2 | Returns 40 through the calculator tool |
| Request time in Africa/Cairo | Executes timezone-aware time lookup |
| Submit unsupported code as arithmetic | Rejects it without execution |
| Request a notification without consent | Dispatch denies execution |
| Request a notification with consent | Sends it or reports print fallback |
| Leave the API key blank with no environment key | Requests a visitor key |
| Supply an invalid key | Displays an authentication error |
| Reach an API spending limit | Displays an appropriate usage-limit message |

## Live-test status

A live API request returned project_spend_limit_exceeded.
Successful live model responses and real push-notification delivery
remain unverified. These require a working API key with available
quota and a configured notification provider.