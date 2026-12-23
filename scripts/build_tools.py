"""Build the six Bolna tool JSONs, verbatim from the assignment deck pages 20-25.

Writes tools/*.json with the api_token masked as YOUR_CLASS_API_KEY (safe to commit).
`live_tools()` returns the same objects with the real class key substituted in,
for sending to Bolna. The key is never written to disk here.
"""

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api-production-ace1b4c4.up.railway.app/v1"
PLACEHOLDER = "Bearer YOUR_CLASS_API_KEY"


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


TOOLS = [
    {
        "name": "verify_customer",
        "description": "Use this first, as soon as the caller has told you both their mobile number and their delivery pincode. It verifies the caller and returns their name and orders. If verified is false, ask for the pincode again; never share order details before verified is true.",
        "pre_call_message": "Thank you. One moment while I find your orders.",
        "parameters": {"type": "object", "properties": {
            "phone": {"type": "string", "description": "Caller's 10-digit mobile number, digits only, for example 9200000301."},
            "pincode": {"type": "string", "description": "6-digit delivery pincode the caller says, digits only, for example 560102."}
        }, "required": ["phone", "pincode"]},
        "key": "custom_task",
        "value": {"method": "GET",
                  "param": {"phone": "%(phone)s", "pincode": "%(pincode)s"},
                  "url": f"{BASE}/d2c/customers",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
    {
        "name": "get_order_status",
        "description": "Use this when the caller asks where their order is, or when you need the product, delivery date or warranty end date of one order. Call it only after verify_customer, with an order_id from that result.",
        "pre_call_message": "Let me check that order for you.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Order ID in the format BOAT-482301. If the caller says only the digits, send the digits."}
        }, "required": ["order_id"]},
        "key": "custom_task",
        "value": {"method": "GET",
                  "param": {"order_id": "%(order_id)s"},
                  "url": f"{BASE}/d2c/orders",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
    {
        "name": "check_warranty",
        "description": "Use this after the caller has said which order is faulty and what is wrong with it. It says whether a free replacement is possible. Map the caller's words to one issue value. Do not offer a replacement unless eligible is true.",
        "pre_call_message": "Let me check your warranty.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Order ID, for example BOAT-482301."},
            "issue": {"type": "string", "description": "One of: no_sound, not_charging, bluetooth_pairing, battery_drain, physical_damage, water_damage. Use physical_damage if the product is cracked or broken, water_damage if it got wet."}
        }, "required": ["order_id", "issue"]},
        "key": "custom_task",
        "value": {"method": "GET",
                  "param": {"order_id": "%(order_id)s", "issue": "%(issue)s"},
                  "url": f"{BASE}/d2c/warranty",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
    {
        "name": "get_pickup_slots",
        "description": "Use this only after check_warranty returned eligible true and the caller wants a replacement. It lists the pickup dates and slots for the caller's pincode. Read the options and let the caller choose. If serviceable is false, offer to raise a ticket instead.",
        "pre_call_message": "Let me see when our courier can pick it up.",
        "parameters": {"type": "object", "properties": {
            "pincode": {"type": "string", "description": "6-digit pincode from verify_customer."}
        }, "required": ["pincode"]},
        "key": "custom_task",
        "value": {"method": "GET",
                  "param": {"pincode": "%(pincode)s"},
                  "url": f"{BASE}/d2c/pickup-slots",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
    {
        "name": "book_replacement",
        "description": "Use this only after the caller has picked one pickup date and slot from get_pickup_slots and said a clear yes to the replacement. Read the replacement number back slowly.",
        "pre_call_message": "Perfect. I am booking your replacement now.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Order ID, for example BOAT-482301."},
            "issue": {"type": "string", "description": "Same issue value you sent to check_warranty."},
            "pickup_date": {"type": "string", "description": "Date the caller chose, in YYYY-MM-DD format, for example 2026-12-24."},
            "slot": {"type": "string", "description": "Slot the caller chose: morning, afternoon or evening."}
        }, "required": ["order_id", "issue", "pickup_date", "slot"]},
        "key": "custom_task",
        "value": {"method": "POST",
                  "param": {"order_id": "%(order_id)s", "issue": "%(issue)s",
                            "pickup_date": "%(pickup_date)s", "slot": "%(slot)s"},
                  "url": f"{BASE}/d2c/replacements",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
    {
        "name": "raise_ticket",
        "description": "Use this before any transfer to a human, or when you cannot solve the problem: the caller is angry or asks for a person, the product arrived damaged, the wrong item came, they want a refund, the issue is not covered, or there is no pickup at their pincode. Confirm the summary with the caller first.",
        "pre_call_message": "I understand. Let me raise this with a specialist right away.",
        "parameters": {"type": "object", "properties": {
            "phone": {"type": "string", "description": "Caller's 10-digit mobile number."},
            "reason": {"type": "string", "description": "One of: damaged_on_arrival, wrong_item, refund_request, angry_customer, other."},
            "summary": {"type": "string", "description": "One or two sentences: what the caller said and what you already tried."},
            "order_id": {"type": "string", "description": "Order ID if known, for example BOAT-482303. Leave empty if not known."}
        }, "required": ["phone", "reason", "summary"]},
        "key": "custom_task",
        "value": {"method": "POST",
                  "param": {"phone": "%(phone)s", "reason": "%(reason)s",
                            "summary": "%(summary)s", "order_id": "%(order_id)s"},
                  "url": f"{BASE}/d2c/tickets",
                  "api_token": PLACEHOLDER, "headers": {}}
    },
]


def live_tools():
    """The six tools with the real class key in api_token."""
    token = "Bearer " + load_env()["MESA_CLASS_API_KEY"]
    out = json.loads(json.dumps(TOOLS))
    for t in out:
        t["value"]["api_token"] = token
    return out


def check():
    """Guard against the two traps the deck warns about."""
    problems = []
    for t in TOOLS:
        url = t["value"]["url"]
        if not url.startswith("https://"):
            problems.append(f"{t['name']}: url does not start with https:// -> {url}")
        if " " in url or "\n" in url:
            problems.append(f"{t['name']}: url has whitespace (wrapped line not joined) -> {url!r}")
        # every %(x)s in param must name a declared property, and vice versa
        props = set(t["parameters"]["properties"])
        used = {m for v in t["value"]["param"].values()
                for m in re.findall(r"%\((\w+)\)s", str(v))}
        if used != props:
            problems.append(f"{t['name']}: param placeholders {used} != properties {props}")
        for r in t["parameters"]["required"]:
            if r not in props:
                problems.append(f"{t['name']}: required '{r}' is not a declared property")
        if t["key"] != "custom_task":
            problems.append(f"{t['name']}: key is not custom_task")
        if t["value"]["method"] not in ("GET", "POST"):
            problems.append(f"{t['name']}: unexpected method")
        # any text that still contains a mid-word hyphen+newline artefact
        blob = json.dumps(t)
        if "- " in blob and re.search(r"\d- \d", blob):
            problems.append(f"{t['name']}: looks like an unjoined wrapped date")
    return problems


def main():
    bad = check()
    out = ROOT / "tools"
    out.mkdir(exist_ok=True)
    for t in TOOLS:
        (out / f"{t['name']}.json").write_text(json.dumps(t, indent=2) + "\n", encoding="utf-8")
        print(f"  wrote tools/{t['name']}.json  {t['value']['method']:<5} {t['value']['url']}")
    (out / "all_tools.json").write_text(json.dumps(TOOLS, indent=2) + "\n", encoding="utf-8")
    print(f"\nchecks: {'ALL PASS' if not bad else 'FAILURES'}")
    for p in bad:
        print("  !!", p)
    # prove the key is nowhere in what we just wrote
    key = load_env()["MESA_CLASS_API_KEY"]
    leaked = [p.name for p in out.glob("*.json") if key in p.read_text(encoding="utf-8")]
    print("key leaked into tools/:", leaked or "no")


if __name__ == "__main__":
    main()
