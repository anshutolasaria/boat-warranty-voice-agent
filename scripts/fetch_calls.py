"""Pull voice call records from Bolna: tools fired, parameters, and real latency.

  python -I scripts/fetch_calls.py            # list calls from the last 24h
  python -I scripts/fetch_calls.py <exec_id>  # one call in full

Latency is reported only from progression.turns (milliseconds, documented).
Nothing here estimates or fills in a missing number.
"""

import datetime as dt
import json
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bolna  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
AGENT = (ROOT / "agent_id.txt").read_text(encoding="utf-8").strip()


def list_calls(hours=24):
    now = dt.datetime.now(dt.timezone.utc)
    params = {
        "from": (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "page_size": 50,
    }
    s, b = bolna.call("GET", f"/v2/agent/{AGENT}/executions", params=params)
    if s != 200:
        print(f"list executions -> {s}: {json.dumps(bolna.scrub(b))[:300]}")
        return []
    return b.get("data", [])


def tool_calls(exec_id):
    """Every function_call row, with whatever the log exposes of its arguments."""
    s, b = bolna.call("GET", f"/executions/{exec_id}/log")
    if s != 200:
        return None, f"log -> {s}"
    rows = b.get("data", []) if isinstance(b, dict) else b
    out = []
    for r in rows or []:
        if r.get("component") == "function_call":
            out.append({
                "tool": r.get("tool_name"),
                "type": r.get("type"),
                "latency_s": r.get("latency"),
                "data": r.get("data"),
            })
    return out, None


def turn_latency(exec_id):
    s, b = bolna.call("GET", f"/executions/{exec_id}/debug",
                      params={"include": "progression"})
    if s != 200:
        return None, f"debug -> {s}"
    turns = ((b.get("progression") or {}).get("turns")) or []
    totals = []
    for t in turns:
        # time from the caller finishing speaking to the first audio back
        parts = [t.get("llm_start_to_asr_end_ms"), t.get("llm_duration_ms"),
                 t.get("agent_speech_to_tts_first_audio_ms")]
        if all(isinstance(p, (int, float)) for p in parts):
            totals.append(sum(parts))
    return totals, None


def main():
    if len(sys.argv) > 1:
        eid = sys.argv[1]
        s, b = bolna.call("GET", f"/executions/{eid}")
        print(f"GET /executions/{eid} -> {s}")
        if s == 200:
            for k in ("status", "termination_reason", "conversation_duration",
                      "total_cost", "summary"):
                print(f"  {k}: {b.get(k)}")
            td = b.get("telephony_data") or {}
            print(f"  provider: {td.get('provider')}  recording: {td.get('recording_url')}")
            print(f"  transfer_call_data: {json.dumps(b.get('transfer_call_data'))}")
            print("\n  TRANSCRIPT:\n", (b.get("transcript") or "")[:3000])
        tools, err = tool_calls(eid)
        print("\n  TOOL CALLS:", err or "")
        for t in tools or []:
            print(f"   - {t['tool']:<18} {t['type']:<9} {t['latency_s']}s  {str(t['data'])[:200]}")
        lat, err = turn_latency(eid)
        if lat:
            print(f"\n  TURN LATENCY (ms): n={len(lat)} median={statistics.median(lat):.0f} "
                  f"worst={max(lat):.0f}")
        else:
            print(f"\n  TURN LATENCY: {err or 'no turns with complete timings'}")
        return

    calls = list_calls()
    if not calls:
        print("No executions in the last 24 hours.")
        print("Web and phone calls appear here; the dashboard Chat panel does not.")
        return
    print(f"{len(calls)} execution(s):\n")
    all_lat = []
    for c in calls:
        eid = c.get("id") or c.get("execution_id")
        td = c.get("telephony_data") or {}
        print(f"  {eid}  {c.get('status'):<12} {td.get('provider','?'):<10} "
              f"{c.get('conversation_duration','?')}s  {c.get('created_at','')}")
        lat, _ = turn_latency(eid)
        if lat:
            all_lat += lat
    if all_lat:
        print(f"\nACROSS ALL CALLS: n={len(all_lat)} turns  "
              f"median={statistics.median(all_lat):.0f} ms  worst={max(all_lat):.0f} ms")
        print("Measured as llm_start_to_asr_end + llm_duration + agent_speech_to_tts_first_audio,")
        print("from Bolna's execution debug bundle (progression.turns), per turn.")
    else:
        print("\nNo complete per-turn timings yet.")


if __name__ == "__main__":
    main()
