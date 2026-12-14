"""
CreatorVoice AI - a small, configurable creator-chat reply engine.

Run:
    python creatorvoice.py --message "I loved your latest post!"
    python creatorvoice.py --message "I want a refund" --history "I subscribed yesterday."

The engine is intentionally conservative: sensitive situations are handed to a
human rather than handled with a potentially misleading automated answer.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from typing import Any

CONFIG_PATH = Path(__file__).with_name("config.json")


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def contains_phrase(text: str, phrases: list[str]) -> bool:
    lowered = text.casefold()
    return any(p.casefold() in lowered for p in phrases)


def is_banned(text: str, banned_words: list[str]) -> bool:
    return contains_phrase(text, banned_words)


def generate_reply(message: str, history: str = "", config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return {"reply": str, "handoff": bool, "reason": str}."""
    cfg = config or load_config()
    persona = cfg["persona"]
    rules = cfg["handoff_keywords"]
    combined = f"{history}\n{message}".strip()

    # A safety handoff takes priority over every other response rule.
    if contains_phrase(combined, rules.get("self_harm", [])):
        return {
            "reply": "I'm really sorry you're feeling this way. I want a real person to support you, so I'm escalating this conversation to the team now. If you may be in immediate danger, please contact local emergency services or someone you trust right away.",
            "handoff": True,
            "reason": "urgent_safety_concern"
        }

    if contains_phrase(combined, rules.get("refund_or_billing", [])):
        return {
            "reply": "I'm sorry there's a billing concern. I can't process or promise a refund here, but I'll pass this to the team so a person can review it.",
            "handoff": True,
            "reason": "billing_or_refund"
        }

    if contains_phrase(combined, rules.get("complaint_or_distress", [])):
        return {
            "reply": "I'm sorry this has left you feeling that way. I want the team to understand and help properly, so I'm flagging this for a person to review.",
            "handoff": True,
            "reason": "fan_upset_or_complaint"
        }

    # Do not echo or act on requests for sensitive personal/payment details.
    if contains_phrase(message, ["password", "credit card", "bank account", "home address", "phone number", "personal number", "what is your address", "where do you live"]):
        return {
            "reply": "For your privacy, please don't share passwords, payment details, or other sensitive information here. The team can help through the appropriate secure channel.",
            "handoff": True,
            "reason": "sensitive_information"
        }

    if is_banned(message, cfg.get("banned_words", [])):
        return {
            "reply": "I can't help with that request, but I'm happy to keep chatting about something else.",
            "handoff": False,
            "reason": "banned_content"
        }

    # Simple intent-based replies, kept short and in the configured persona.
    msg = message.casefold()
    if any(x in msg for x in ["love your", "loved your", "you are amazing", "you're amazing", "big fan", "love your content"]):
        reply = "Aww, thank you! I'm so glad you're enjoying the content. Your support means a lot! 💛"
    elif any(x in msg for x in ["when will you", "are you going to", "will you post", "next post", "upload"]):
        reply = "I'm excited to share more with you! I don't have a confirmed time to promise yet, but keep an eye out for updates. ✨"
    elif any(x in msg for x in ["can you promise", "promise me", "guarantee", "will you definitely"]):
        reply = "I don't want to promise something I haven't confirmed, but I'll always share updates when I have them."
    elif any(x in msg for x in ["what is your address", "where do you live", "personal number", "your phone number"]):
        reply = "I keep my personal details private, but I'm happy to connect with you here. Thanks for understanding! 😊"
    elif any(x in msg for x in ["hello", "hi ", "hey", "good morning", "good evening"]):
        reply = "Hey there! 😊 Thanks for stopping by. How's your day going?"
    else:
        reply = "Thanks for messaging me! I appreciate you being here. Tell me a little more about what you'd like to know. 💛"

    # Enforce configured output limits as a final guard.
    max_chars = int(cfg.get("reply_limits", {}).get("max_characters", 400))
    reply = reply[:max_chars]
    return {"reply": reply, "handoff": False, "reason": "standard_reply"}


def main() -> None:
    parser = argparse.ArgumentParser(description="CreatorVoice AI fan-reply engine")
    parser.add_argument("--message", required=True, help="The latest fan message")
    parser.add_argument("--history", default="", help="Optional recent chat history")
    parser.add_argument("--config", default=str(CONFIG_PATH), help="Path to config.json")
    args = parser.parse_args()
    result = generate_reply(args.message, args.history, load_config(Path(args.config)))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
