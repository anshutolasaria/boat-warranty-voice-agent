"""Create / update the boAt warranty agent on Bolna via the v2 API.

  python -I scripts/create_agent.py           # create, then fetch back and verify
  python -I scripts/create_agent.py <agent_id>  # update that agent instead

Writes agent_id.txt and docs/agent-config.sanitised.json (no secrets).
"""

import json
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bolna  # noqa: E402
from build_tools import live_tools  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
AGENT_NAME = "Riya - boAt warranty replacement"

SYSTEM_PROMPT = (ROOT / "docs" / "system-prompt.md").read_text(encoding="utf-8")
SYSTEM_PROMPT = SYSTEM_PROMPT.split("---", 1)[1].strip()

# --- Hindi leg -------------------------------------------------------------
# The Devanagari header and phrasebook live in docs/system-prompt-hi.md; the
# operational rules in between are the English prompt, verbatim. That file
# explains why the rules are not translated.
_HI = (ROOT / "docs" / "system-prompt-hi.md").read_text(encoding="utf-8")
_HI_HEADER = _HI.split("## HEADER (Devanagari)", 1)[1].split("\n---", 1)[0].strip()
_HI_PHRASES = _HI.split("## PHRASEBOOK (Devanagari)", 1)[1].split("\n", 1)[1].strip()
HINDI_PROMPT = f"{_HI_HEADER}\n\n{SYSTEM_PROMPT}\n\n{_HI_PHRASES}"

HINDI_WELCOME = (
    "boAt सपोर्ट में कॉल करने के लिए धन्यवाद। मैं रिया बोल रही हूँ। "
    "ख़राब प्रोडक्ट के लिए मैं मुफ़्त रिप्लेसमेंट बुक करने में मदद कर सकती हूँ। "
    "क्या आप अपना दस अंकों का मोबाइल नंबर बताएँगे?"
)

# nova-3 is English-only in Bolna's integration; nova-2 carries the other
# languages. https://www.bolna.ai/docs/deepgram-transcriber
MULTILINGUAL = {
    "enabled": True,
    "active_language": "en",
    "language_switch_trigger": "requested_or_auto_detected",
    "languages": {
        "en": {
            "synthesizer": {
                "provider": "azuretts",
                # stream / buffer_size / audio_format MUST be repeated here. Bolna does
                # not inherit them from the base synthesizer: without them it stores
                # buffer_size null and emits no audio at all, so the agent generates
                # replies that are never spoken. Cost two silent web calls to find.
                "stream": False, "buffer_size": 40, "audio_format": "pcm",
                "caching": True,
                "provider_config": {"voice": "Ananya",
                                    "voice_id": "en-IN-AnanyaNeural",
                                    "model": "neural", "language": "en-IN", "speed": 1.0},
            },
            "system_prompt": SYSTEM_PROMPT,
        },
        "hi": {
            "transcriber": {"provider": "deepgram", "model": "nova-2", "language": "hi"},
            "synthesizer": {
                "provider": "azuretts",
                "stream": False, "buffer_size": 40, "audio_format": "pcm",
                "caching": True,
                "provider_config": {"voice": "Ananya",
                                    "voice_id": "hi-IN-AnanyaNeural",
                                    "model": "neural", "language": "hi-IN", "speed": 1.0},
            },
            "system_prompt": HINDI_PROMPT,
            "handoff_message": "ठीक है, मैं हिंदी में बात करती हूँ।",
            "agent_name": "रिया",
            "welcome_message": HINDI_WELCOME,
        },
    },
}

WELCOME = ("Thank you for calling boAt support. This is Riya. "
           "I can help you with a faulty product and book a free replacement. "
           "May I start with your ten digit mobile number?")

TRANSFER_TOOL = {
    "name": "transfer_call",
    "key": "transfer_call",
    "description": (
        "Transfer the caller to a human specialist. Use this ONLY after you have "
        "already called raise_ticket and read the ticket number aloud. Use it for a "
        "product damaged on arrival, a wrong item, a refund request, an angry caller, "
        "or any request to speak to a person."),
    "parameters": {"type": "object", "properties": {
        "call_sid": {"type": "string", "description": "The current call sid."}
    }, "required": ["call_sid"]},
}


HANGUP_PROMPT = (
    "Decide whether this support call is finished. It is finished if ANY of these "
    "is true:\n"
    "1. The agent has said the words \"Connecting you to the backend team\" at any "
    "point, in any reply, even if the agent said other things after it in that same "
    "reply, and even if the agent has said it more than once. This phrase ALWAYS "
    "means the call is over. Nothing the caller says afterwards reopens it: if the "
    "caller then asks \"am I getting connected?\" or anything else, the call is "
    "still finished and must end.\n"
    "2. The caller has said goodbye, thanks that is all, or that they do not need "
    "anything else, and the agent has answered.\n"
    "3. A replacement has been booked or a ticket has been raised, the agent has "
    "asked whether there is anything else, and the caller has said no.\n"
    "It is NOT finished while the agent is still asking a question, waiting for a "
    "yes, reading out slots, or waiting for the caller's phone number or pincode."
)


def split_tools(transfer_number):
    """Bolna wants the deck's combined object split: schemas in `tools`,
    the HTTP side in `tools_params`, keyed by tool name."""
    tools, params = [], {}
    for t in live_tools():
        # Bolna stamps a generic default onto tools[].pre_call_message if we
        # leave it out, so set the deck's wording on BOTH sides.
        tools.append({"name": t["name"], "description": t["description"],
                      "key": t["key"], "parameters": t["parameters"],
                      "pre_call_message": t["pre_call_message"]})
        params[t["name"]] = dict(t["value"], pre_call_message=t["pre_call_message"])
    tools.append(dict(TRANSFER_TOOL,
                      pre_call_message="Let me connect you to a specialist now."))
    # The destination number rides in `param` as stringified JSON - the only
    # field of the stored transfer_call model that survives a round trip.
    params["transfer_call"] = {
        "method": "POST",
        "param": json.dumps({"call_transfer_number": transfer_number}),
    }
    return tools, params


def build_payload(transfer_number):
    tools, tools_params = split_tools(transfer_number)
    return {
        "agent_config": {
            "agent_name": AGENT_NAME,
            "agent_type": "other",
            "agent_welcome_message": WELCOME,
            "call_summary_enabled": True,
            "tasks": [{
                "task_type": "conversation",
                "toolchain": {"execution": "sequential",
                              "pipelines": [["transcriber", "llm", "synthesizer"]]},
                "tools_config": {
                    "llm_agent": {
                        "agent_type": "simple_llm_agent",
                        "agent_flow_type": "streaming",
                        "llm_config": {"provider": "openai", "model": "gpt-5.4-mini",
                                       "max_tokens": 300,
                                       # Must stay 1: gpt-5.4-mini is a reasoning
                                       # model and Bolna rejects any other value
                                       # with "For reasoning models, temperature
                                       # must be 1". Not a lever for consistency.
                                       "temperature": 1},
                    },
                    "transcriber": {"provider": "deepgram", "model": "nova-3",
                                    "language": "en", "stream": True,
                                    # "medium" waits noticeably before replying.
                                    # endpointing stays at 300 below: low enough to
                                    # feel quick, high enough that a caller pausing
                                    # between spoken digits is not cut off.
                                    "delay": "low",
                                    "encoding": "linear16", "sampling_rate": 16000,
                                    "endpointing": 300,
                                    "keywords": "boAt,Airdopes,Rockerz,Stone,Wave Call,pincode,BOAT"},
                    "synthesizer": {"provider": "azuretts",
                                    "provider_config": {"voice": "Ananya",
                                                        "voice_id": "en-IN-AnanyaNeural",
                                                        "model": "neural",
                                                        "language": "en-IN"},
                                    # Bolna's own azuretts defaults, taken from an
                                    # agent the platform created itself. stream True /
                                    # buffer 150 / wav / language "en" produced NO
                                    # audio at all beyond the welcome message.
                                    "stream": False, "buffer_size": 40,
                                    "audio_format": "pcm"},
                    "input": {"provider": "default", "format": "wav"},
                    "output": {"provider": "default", "format": "wav"},
                    "api_tools": {"tools": tools, "tools_params": tools_params},
                    **({} if "--no-multilingual" in sys.argv else {"multilingual_config": MULTILINGUAL}),
                },
                "task_config": {
                    "call_terminate": 420,
                    "hangup_after_silence": 7,
                    "incremental_delay": 150,
                    "number_of_words_for_interruption": 2,
                    "call_transfer_number": transfer_number,
                    # Prompt-based hangup. Bolna runs this prompt against the
                    # conversation and ends the call when it judges it complete.
                    # Docs: https://www.bolna.ai/docs/outbound/hangup-calls
                    # Without hangup_after_LLMCall the cancellation prompt is stored and never
                        # consulted: the agent says its last line and then sits there.
                        "hangup_after_LLMCall": True,
                        "call_cancellation_prompt": HANGUP_PROMPT,
                    # Deliberately empty. Bolna SPEAKS this when it hangs up, and the agent
                        # already says the closing line itself, so filling it in
                        # makes the caller hear that line twice - the exact
                        # complaint it was meant to fix.
                        "call_hangup_message": "",
                },
            }],
        },
        "agent_prompts": {"task_1": {"system_prompt": SYSTEM_PROMPT}},
    }


def normalise_number(raw):
    """Bolna needs E.164. A bare 10-digit Indian mobile gets +91."""
    n = re.sub(r"[\s\-()]", "", raw.strip())
    if re.fullmatch(r"[6-9]\d{9}", n):
        n = "+91" + n
    elif re.fullmatch(r"91[6-9]\d{9}", n):
        n = "+" + n
    if not re.fullmatch(r"\+[1-9]\d{7,14}", n):
        raise SystemExit(f"TRANSFER_CALL_NUMBER is not a usable number: {re.sub(r'[0-9]', '#', raw)}")
    return n


def main():
    e = bolna.env()
    transfer = normalise_number(e["TRANSFER_CALL_NUMBER"])
    payload = build_payload(transfer)

    agent_id = sys.argv[1] if len(sys.argv) > 1 else None
    if agent_id:
        status, body = bolna.call("PUT", f"/v2/agent/{agent_id}", body=payload)
        print(f"PUT /v2/agent/{agent_id} -> {status}")
    else:
        status, body = bolna.call("POST", "/v2/agent", body=payload)
        print(f"POST /v2/agent -> {status}")

    print(json.dumps(bolna.scrub(body))[:1200])
    if status not in (200, 201):
        sys.exit(1)

    agent_id = body.get("agent_id", agent_id)
    (ROOT / "agent_id.txt").write_text(agent_id + "\n", encoding="utf-8")
    print("\nagent_id:", agent_id)


if __name__ == "__main__":
    main()
