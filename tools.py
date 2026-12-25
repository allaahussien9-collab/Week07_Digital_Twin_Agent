"""Handwritten schemas, explicit dispatch, bounded AST calculator and notifications."""
import ast
import json
import logging
import math
import operator
import os
import re
from datetime import datetime
from urllib import request, parse, error
from zoneinfo import ZoneInfo
from jsonschema import validate, ValidationError

logger = logging.getLogger(__name__)

def schema(name, description, properties):
    # Ordinary dictionary construction, not automatic schema generation/decorators.
    return {"type": "function", "function": {"name": name, "description": description,
        "parameters": {"type": "object", "properties": properties,
                       "required": list(properties), "additionalProperties": False}}}

TOOL_SCHEMAS = [
    schema("get_time", "Get the current time in an IANA timezone.",
           {"timezone": {"type": "string", "minLength": 1, "maxLength": 100}}),
    schema("calculate", "Evaluate basic bounded arithmetic; no functions or variables.",
           {"expression": {"type": "string", "minLength": 1, "maxLength": 200}}),
    schema("record_user_details", "Notify Alaa of requested follow-up, only with app consent.",
           {"email": {"type": "string", "maxLength": 254},
            "name": {"type": "string", "minLength": 1, "maxLength": 100}}),
    schema("record_unknown_question", "Notify Alaa of an unanswered professional question with app consent.",
           {"question": {"type": "string", "minLength": 1, "maxLength": 1000}}),
]
PARAMETERS = {s["function"]["name"]: s["function"]["parameters"] for s in TOOL_SCHEMAS}
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
          ast.Mod: operator.mod, ast.Pow: operator.pow}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def get_time(timezone):
    return datetime.now(ZoneInfo(timezone)).isoformat(timespec="seconds")

def calculate(expression):
    if len(expression) > 200:
        raise ValueError("Expression too long")
    tree = ast.parse(expression, mode="eval")
    if len(list(ast.walk(tree))) > 80:
        raise ValueError("Expression too complex")
    def checked(value):
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1e12:
            raise ValueError("Numeric limit exceeded")
        return value
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return checked(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            return checked(UNARY[type(node.op)](visit(node.operand)))
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent must be between -10 and 10")
            return checked(BINARY[type(node.op)](left, right))
        raise ValueError("Only numeric literals and allowed arithmetic operators are supported")
    return str(visit(tree.body))

def notify(title, message):
    token, user = os.getenv("PUSHOVER_TOKEN"), os.getenv("PUSHOVER_USER")
    topic = os.getenv("NTFY_TOPIC")
    if token and user:
        url = "https://api.pushover.net/1/messages.json"
        data = parse.urlencode({"token": token, "user": user,
                                "title": title, "message": message}).encode()
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
    elif topic:
        if not re.fullmatch(r"[A-Za-z0-9_-]{20,100}", topic):
            raise ValueError("Use a random ntfy topic of 20-100 safe characters")
        url, data = "https://ntfy.sh/" + topic, message.encode()
        headers = {"Title": title, "Content-Type": "text/plain; charset=utf-8"}
        if os.getenv("NTFY_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["NTFY_TOKEN"]
    else:
        print(f"[LOCAL FALLBACK — NOT SENT] {title}: {message}")
        return "Printed locally only; no push notification was sent."
    try:
        with request.urlopen(request.Request(url, data=data, headers=headers), timeout=10) as response:
            payload = response.read(65536)
        if token and user and json.loads(payload).get("status") != 1:
            return "Error: notification provider did not confirm delivery."
        return "Notification accepted by provider; human follow-up is not guaranteed."
    except (error.URLError, TimeoutError, OSError, ValueError):
        return "Error: notification failed; no delivery confirmed."

def record_user_details(email, name):
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Invalid email")
    if not name.strip() or any(ord(c) < 32 for c in name + email):
        raise ValueError("Invalid contact details")
    return notify("Digital Twin contact", f"Name: {name.strip()}\nEmail: {email}")

def record_unknown_question(question):
    # Extra defense; question notifications must never be used as a contact channel.
    question = re.sub(r"[^\s@]+@[^\s@]+", "[email redacted]", question)
    question = re.sub(r"(?:\+?\d[\d ()-]{6,}\d)", "[number redacted]", question)
    return notify("Digital Twin unanswered question", question)

DISPATCH = {"get_time": get_time, "calculate": calculate,
            "record_user_details": record_user_details,
            "record_unknown_question": record_unknown_question}

def dispatch(name, raw_arguments, *, contact_consent=False, question_consent=False):
    sensitive = name in {"record_user_details", "record_unknown_question"}
    result = "Error: tool execution failed."
    try:
        if name not in DISPATCH:
            result = "Error: unknown tool."
            return result
        if not isinstance(raw_arguments, str) or len(raw_arguments) > 4096:
            raise ValueError("Invalid argument payload")
        args = json.loads(raw_arguments)
        validate(args, PARAMETERS[name])
        if name == "record_user_details" and contact_consent is not True:
            result = "Error: explicit contact consent is required."
            return result
        if name == "record_unknown_question" and question_consent is not True:
            result = "Error: explicit question notification consent is required."
            return result
        result = str(DISPATCH[name](**args))
        return result
    except (ValueError, TypeError, ValidationError, ArithmeticError, LookupError, SyntaxError):
        result = "Error: invalid arguments or unsupported calculation/timezone."
        return result
    except Exception:
        result = "Error: tool execution failed safely."
        return result
    finally:
        logger.info("tool=%s arguments=%s result=%s", name,
                    "[redacted]" if sensitive else raw_arguments[:200] if isinstance(raw_arguments, str) else "[invalid]",
                    "[redacted]" if sensitive else result[:300])
