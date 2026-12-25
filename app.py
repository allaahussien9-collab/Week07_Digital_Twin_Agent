"""Gradio UI with a request-local visitor API key."""
import os
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
import logging
import gradio as gr
from agent import run_agent
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
for name in ("openai", "httpx", "httpx2"):
    logging.getLogger(name).setLevel(logging.WARNING)

def chat(message, history, api_key, contact_consent, question_consent):
    return run_agent(message, history, api_key=api_key,
                     contact_consent=contact_consent, question_consent=question_consent)

def build_app():
    with gr.Blocks(analytics_enabled=False) as demo:
        gr.Markdown("# Dr. Alaa's Digital Twin\nAI assistant for professional questions; not Dr. Alaa herself.")
        gr.Markdown("**Bring your own OpenAI API key.** API usage is charged to your account. "
                    "Your key is sent to this app's server to contact OpenAI; the app does not "
                    "write it to files or intentionally log it. Use only a Space you trust. "
                    "Messages are processed by OpenAI. Clear the key field and close the tab when finished.")
        key = gr.Textbox(label="Your OpenAI API key", type="password", value="",
                         placeholder="Enter your own key (masked)", max_lines=1)
        clear = gr.Button("Clear API key")
        clear.click(lambda: "", outputs=key, api_visibility="private", queue=False)
        gr.Markdown("Optional notifications go to the owner's configured provider. No contact database "
                    "is maintained. Without notification credentials, consented notifications print "
                    "in server logs only. Do not share sensitive information.")
        contact = gr.Checkbox(False, label="I consent to sending my name and email to Alaa for follow-up when I request it.")
        questions = gr.Checkbox(False, label="I consent to sending my unanswered professional question to Alaa.")
        gr.ChatInterface(fn=chat, additional_inputs=[key, contact, questions],
                         save_history=False, flagging_mode="never", api_visibility="private",
                         concurrency_limit=2)
    return demo

if __name__ == "__main__":
    build_app().queue(max_size=20).launch()
