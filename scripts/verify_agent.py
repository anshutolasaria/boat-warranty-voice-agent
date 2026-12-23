"""Fetch the agent back from Bolna and check every requirement of the brief.

Writes docs/agent-config.sanitised.json (secrets masked, safe to commit).
"""

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bolna  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED = ["verify_customer", "get_order_status", "check_warranty",
            "get_pickup_slots", "book_replacement", "raise_ticket"]


def main():
    aid = (ROOT / "agent_id.txt").read_text(encoding="utf-8").strip()
    status, b = bolna.call("GET", f"/v2/agent/{aid}")
    if status != 200:
        raise SystemExit(f"GET agent -> {status}")

    task = b["tasks"][0]
    tc = task["tools_config"]
    at = tc.get("api_tools") or {}
    tools = at.get("tools")
    if isinstance(tools, str):
        tools = json.loads(tools)
    tp = at.get("tools_params")
    if isinstance(tp, str):
        tp = json.loads(tp)
    names = [t.get("name") for t in tools]

    checks = []

    def chk(label, ok, detail=""):
        checks.append((ok, label, detail))

    for n in EXPECTED:
        p = tp.get(n, {})
        chk(f"tool {n}", n in names and bool(p.get("url")),
            f"{p.get('method','?')} {p.get('url','MISSING')}")
    chk("transfer_call tool present", "transfer_call" in names)
    xfer = tp.get("transfer_call", {}) or {}
    num = ""
    try:
        num = json.loads(xfer.get("param") or "{}").get("call_transfer_number", "")
    except ValueError:
        pass
    chk("transfer number stored in E.164", bool(re.fullmatch(r"\+[1-9]\d{7,14}", num)),
        re.sub(r"\d", "#", num))

    for n in EXPECTED:
        tok = (tp.get(n, {}) or {}).get("api_token") or ""
        chk(f"{n} carries the class key", tok.startswith("Bearer mesa-s1-"), "Bearer mesa-s1-…")
    for n in EXPECTED:
        chk(f"{n} has a pre_call_message", bool((tp.get(n, {}) or {}).get("pre_call_message")))

    # every %(x)s placeholder must match a declared property
    for t in tools:
        if t.get("key") != "custom_task":
            continue
        props = set((t.get("parameters") or {}).get("properties", {}))
        used = {m for v in (tp.get(t["name"], {}).get("param") or {}).values()
                for m in re.findall(r"%\((\w+)\)s", str(v))}
        chk(f"{t['name']} placeholders match properties", used == props, f"{sorted(used)}")

    prompt = (b.get("agent_prompts") or {}).get("task_1", {}).get("system_prompt", "")
    chk("system prompt saved", len(prompt) > 3000, f"{len(prompt)} chars")
    for phrase, label in [
        ("verify_customer \u2192 check_warranty", "prompt pins the tool order"),
        ("clear yes", "prompt requires a clear yes"),
        ("one character at a time", "prompt requires slow ID readback"),
        ("Wednesday, 23 December 2026", "prompt states today's date"),
        ("Never invent", "prompt forbids inventing data"),
    ]:
        chk(label, phrase in prompt)
    chk("welcome message set", bool(b.get("agent_welcome_message")))

    cfg = tc["llm_agent"]["llm_config"]
    chk("llm configured", bool(cfg.get("model")), f"{cfg['provider']} {cfg['model']}")
    chk("transcriber configured", bool(tc["transcriber"].get("model")),
        f"{tc['transcriber']['provider']} {tc['transcriber']['model']} "
        f"({tc['transcriber'].get('language')})")
    chk("synthesizer configured", bool(tc["synthesizer"].get("provider")),
        f"{tc['synthesizer']['provider']} "
        f"{tc['synthesizer']['provider_config'].get('voice')}")

    width = max(len(c[1]) for c in checks)
    passed = 0
    for ok, label, detail in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<{width}}  {detail}")
        passed += ok
    print(f"\n{passed}/{len(checks)} checks passed")

    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "agent-config.sanitised.json").write_text(
        json.dumps(bolna.scrub(b), indent=2) + "\n", encoding="utf-8")
    san = (ROOT / "docs" / "agent-config.sanitised.json")
    txt = san.read_text(encoding="utf-8")
    if num:
        san.write_text(txt.replace(num, "+91XXXXXXXXXX"), encoding="utf-8")
    print(f"wrote {san}")
    if passed != len(checks):
        sys.exit(1)


if __name__ == "__main__":
    main()
