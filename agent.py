"""Manual agent loop. The SDK transports API calls; it does not run our tools."""
import logging
import os
from config import MODEL, MAX_ITERATIONS, SYSTEM_PROMPT
from tools import TOOL_SCHEMAS, dispatch
logger = logging.getLogger(__name__)

def run_agent(user_message, history=None, *, contact_consent=False,
              question_consent=False, max_iterations=MAX_ITERATIONS, client=None, api_key=None):
    if not isinstance(user_message, str) or not user_message.strip():
        return "Please enter a message."
    if len(user_message) > 4000:
        return "Please keep your message under 4,000 characters."
    if type(max_iterations) is not int or not 1 <= max_iterations <= 8:
        raise ValueError("max_iterations must be 1-8")
    if client is None:
        selected_key = (api_key or "").strip() or os.getenv("OPENAI_API_KEY", "").strip()
        if not selected_key:
            return "Enter your own OpenAI API key above to chat. API usage is billed to your key."
        from openai import OpenAI
        client = OpenAI(api_key=selected_key, timeout=30, max_retries=0)
    consent = f"\nAPP STATE: contact_consent={contact_consent is True}; question_consent={question_consent is True}."
    messages = [{"role": "system", "content": SYSTEM_PROMPT + consent}]
    for item in (history or [])[-20:]:
        if item.get("role") in {"user", "assistant"} and isinstance(item.get("content"), str):
            messages.append({"role": item["role"], "content": item["content"][:4000]})
    messages.append({"role": "user", "content": user_message})
    seen = set()
    iteration = 0
    while iteration < max_iterations:
        iteration += 1
        logger.info("model_iteration=%s", iteration)
        try:
            response = client.chat.completions.create(model=MODEL, messages=messages,
                tools=TOOL_SCHEMAS, max_completion_tokens=1200)
            assistant = response.choices[0].message
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            code = getattr(exc, "code", None)
            logger.warning("Model request failed: %s status=%s", type(exc).__name__, status)
            if status == 401:
                return "The API key was not accepted. Check your key."
            if status == 429:
                if code in {"project_spend_limit_exceeded", "organization_spend_limit_exceeded",
                            "api_key_spend_limit_exceeded", "insufficient_quota",
                            "credit_balance_exhausted", "organization_usage_limit_exceeded"}:
                    return "Your API account reached a credit, spending or usage limit. Check the project linked to your key."
                return "Your API request was rate-limited (429). Pause before retrying and check your API limits."
            return "The model service is unavailable. Please try again later."
        if not assistant.tool_calls:
            return assistant.content or "No final text was returned. Please try again."
        # Required ordering: assistant containing ALL calls, then one result per call ID.
        messages.append(assistant.model_dump(exclude_none=True))
        for call in assistant.tool_calls:
            name, arguments = call.function.name, call.function.arguments
            key = (name, arguments)
            if name.startswith("record_") and key in seen:
                result = "Duplicate notification suppressed in this turn."
            elif len(assistant.tool_calls) > 16:
                result = "Error: too many tool calls in one response."
            else:
                result = dispatch(name, arguments, contact_consent=contact_consent,
                                  question_consent=question_consent)
                seen.add(key)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "Stopped safely after the maximum agent iterations. Please simplify your request."
