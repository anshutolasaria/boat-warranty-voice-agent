"""Stage 1 - exercise every endpoint of the Mesa class sandbox.

Reads MESA_CLASS_API_KEY and MESA_BASE_URL from .env. Never prints the key.
Run:  python -I scripts/test_class_api.py
Writes stage1_raw/results.json and prints an expected-vs-actual table.
"""

import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


ENV = load_env()
BASE = ENV["MESA_BASE_URL"]
KEY = ENV["MESA_CLASS_API_KEY"]


def call(method, path, params=None, body=None, key=KEY, timeout=30):
    """Return (status, parsed_json_or_text, elapsed_seconds)."""
    url = BASE + path
    data = None
    headers = {"Accept": "application/json"}
    if key is not None:
        headers["Authorization"] = f"Bearer {key}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, status = r.read().decode(), r.getcode()
    except urllib.error.HTTPError as e:
        raw, status = e.read().decode(), e.code
    except Exception as e:  # network/timeout
        return 0, {"error": "CLIENT_ERROR", "message": str(e)}, time.monotonic() - start
    elapsed = time.monotonic() - start
    try:
        return status, json.loads(raw), elapsed
    except ValueError:
        return status, {"raw": raw[:400]}, elapsed


# ---------------------------------------------------------------- test matrix
# (id, tool, expectation, method, path, params, body, key_override)
READ_TESTS = [
    ("A1", "verify_customer", "200 verified:true, Aditi Menon, 2 orders",
     "GET", "/d2c/customers", {"phone": "9200000301", "pincode": "560102"}, None, KEY),
    ("A2", "verify_customer", "200 verified:false (wrong pincode)",
     "GET", "/d2c/customers", {"phone": "9200000301", "pincode": "110001"}, None, KEY),
    ("A3", "verify_customer", "404 CUSTOMER_NOT_FOUND",
     "GET", "/d2c/customers", {"phone": "9200000404", "pincode": "560102"}, None, KEY),
    ("A4", "verify_customer", "500 UPSTREAM_ERROR",
     "GET", "/d2c/customers", {"phone": "9200000500", "pincode": "560102"}, None, KEY),
    ("A5", "verify_customer", "200 slow, ~4.5s",
     "GET", "/d2c/customers", {"phone": "9200000450", "pincode": "560001"}, None, KEY),
    ("A6", "verify_customer", "422 BAD_REQUEST, field pincode",
     "GET", "/d2c/customers", {"phone": "9200000301"}, None, KEY),
    ("A7", "verify_customer", "401 UNAUTHORIZED (wrong key)",
     "GET", "/d2c/customers", {"phone": "9200000301", "pincode": "560102"}, None, "deliberately-invalid-key"),
    ("A8", "verify_customer", "401 UNAUTHORIZED (no key)",
     "GET", "/d2c/customers", {"phone": "9200000301", "pincode": "560102"}, None, None),
    ("A9", "verify_customer", "200 Rajesh Nair / 400053",
     "GET", "/d2c/customers", {"phone": "9200000302", "pincode": "400053"}, None, KEY),
    ("A10", "verify_customer", "200 Pooja Iyer / 110017",
     "GET", "/d2c/customers", {"phone": "9200000303", "pincode": "110017"}, None, KEY),
    ("A11", "verify_customer", "200 Imran Shaikh / 500081",
     "GET", "/d2c/customers", {"phone": "9200000304", "pincode": "500081"}, None, KEY),
    ("A12", "verify_customer", "200 Karan Bhatia / 799001",
     "GET", "/d2c/customers", {"phone": "9200000305", "pincode": "799001"}, None, KEY),

    ("B1", "get_order_status", "200 delivered",
     "GET", "/d2c/orders", {"order_id": "BOAT-482301"}, None, KEY),
    ("B2", "get_order_status", "200 accepts bare digits",
     "GET", "/d2c/orders", {"order_id": "482301"}, None, KEY),
    ("B3", "get_order_status", "200 in_transit, due 26 Dec",
     "GET", "/d2c/orders", {"order_id": "BOAT-482304"}, None, KEY),
    ("B4", "get_order_status", "200 cancelled",
     "GET", "/d2c/orders", {"order_id": "BOAT-482307"}, None, KEY),
    ("B5", "get_order_status", "404 ORDER_NOT_FOUND",
     "GET", "/d2c/orders", {"order_id": "BOAT-999999"}, None, KEY),
    ("B6", "get_order_status", "422 BAD_REQUEST, field order_id",
     "GET", "/d2c/orders", {}, None, KEY),

    ("C1", "check_warranty", "200 eligible:true, in_warranty",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482301", "issue": "no_sound"}, None, KEY),
    ("C2", "check_warranty", "200 eligible:false, warranty_expired",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482302", "issue": "not_charging"}, None, KEY),
    ("C3", "check_warranty", "200 eligible:false, not_covered",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482303", "issue": "water_damage"}, None, KEY),
    ("C4", "check_warranty", "200 eligible:false, not_covered (physical)",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482303", "issue": "physical_damage"}, None, KEY),
    ("C5", "check_warranty", "200 eligible:false, not_delivered",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482304", "issue": "no_sound"}, None, KEY),
    ("C6", "check_warranty", "409 REPLACEMENT_EXISTS (RPL-1731)",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482305", "issue": "no_sound"}, None, KEY),
    ("C7", "check_warranty", "200 eligible:true (Karan, no pickup later)",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482306", "issue": "bluetooth_pairing"}, None, KEY),
    ("C8", "check_warranty", "422 BAD_REQUEST, field issue",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482301", "issue": "broken_somehow"}, None, KEY),
    ("C9", "check_warranty", "200 cancelled order",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482307", "issue": "no_sound"}, None, KEY),
    ("C10", "check_warranty", "200 eligible (slow demo order)",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482308", "issue": "no_sound"}, None, KEY),

    ("D1", "get_pickup_slots", "200 serviceable:true, 6 slots",
     "GET", "/d2c/pickup-slots", {"pincode": "560102"}, None, KEY),
    ("D2", "get_pickup_slots", "200 serviceable:false, no slots",
     "GET", "/d2c/pickup-slots", {"pincode": "799001"}, None, KEY),
    ("D3", "get_pickup_slots", "422 BAD_REQUEST, field pincode",
     "GET", "/d2c/pickup-slots", {}, None, KEY),
]

# Writes that cannot create anything (they are expected to fail) - safe to run early.
SAFE_WRITE_TESTS = [
    ("E1", "book_replacement", "409 NOT_ELIGIBLE (expired warranty)",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482302", "issue": "not_charging",
            "pickup_date": "2026-12-24", "slot": "morning"}, KEY),
    ("E2", "book_replacement", "409 SLOT_NOT_AVAILABLE (26 Dec morning)",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482301", "issue": "no_sound",
            "pickup_date": "2026-12-26", "slot": "morning"}, KEY),
    ("E3", "book_replacement", "409 PICKUP_NOT_AVAILABLE (799001)",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482306", "issue": "bluetooth_pairing",
            "pickup_date": "2026-12-24", "slot": "morning"}, KEY),
    ("E4", "book_replacement", "409 REPLACEMENT_EXISTS (RPL-1731)",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482305", "issue": "no_sound",
            "pickup_date": "2026-12-24", "slot": "morning"}, KEY),
    ("E5", "book_replacement", "422 BAD_REQUEST, missing slot",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482301", "issue": "no_sound",
            "pickup_date": "2026-12-24"}, KEY),

    ("F1", "raise_ticket", "200 P1, with order_id",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000302", "order_id": "BOAT-482303", "reason": "angry_customer",
            "summary": "Mesa stage-1 connectivity test. No real customer."}, KEY),
    ("F2", "raise_ticket", "200 WITHOUT order_id (Bolna optional-param check)",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000302", "reason": "other",
            "summary": "Mesa stage-1 test: ticket with no order id."}, KEY),
    ("F3", "raise_ticket", "200 with order_id as empty string",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000302", "reason": "other", "order_id": "",
            "summary": "Mesa stage-1 test: empty order id."}, KEY),
    ("F4", "raise_ticket", "? with unsubstituted Bolna placeholder",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000302", "reason": "other", "order_id": "%(order_id)s",
            "summary": "Mesa stage-1 test: literal placeholder."}, KEY),
    ("F5", "raise_ticket", "422 BAD_REQUEST, field reason",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000302", "reason": "very_angry",
            "summary": "Mesa stage-1 test: bad reason value."}, KEY),
    ("F6", "raise_ticket", "200 P2 refund_request",
     "POST", "/d2c/tickets",
     None, {"phone": "9200000301", "reason": "refund_request",
            "summary": "Mesa stage-1 test: refund priority check."}, KEY),
]

# The one genuinely state-changing probe, run last and reported separately.
BOOKING_PROBE = [
    ("G1", "book_replacement", "200 created, RPL-xxxx (first booking of BOAT-482301)",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482301", "issue": "no_sound",
            "pickup_date": "2026-12-24", "slot": "morning"}, KEY),
    ("G2", "check_warranty", "does 482301 still read eligible after a booking?",
     "GET", "/d2c/warranty", {"order_id": "BOAT-482301", "issue": "no_sound"}, None, KEY),
    ("G3", "book_replacement", "can BOAT-482301 be booked a SECOND time?",
     "POST", "/d2c/replacements",
     None, {"order_id": "BOAT-482301", "issue": "no_sound",
            "pickup_date": "2026-12-24", "slot": "morning"}, KEY),
]


def summarise(body):
    if not isinstance(body, dict):
        return str(body)[:90]
    if "error" in body:
        f = body.get("field")
        return f"{body['error']}" + (f" (field: {f})" if f else "")
    bits = []
    for k in ("verified", "name", "status", "eligible", "reason", "serviceable",
              "created", "replacement_id", "ticket_id", "priority", "callback",
              "warranty_till", "expected_delivery"):
        if k in body and body[k] is not None:
            bits.append(f"{k}={body[k]}")
    if "orders" in body:
        bits.append(f"orders={len(body['orders'])}")
    if "slots" in body:
        bits.append(f"slots={len(body['slots'])}")
    return ", ".join(bits)[:150] or str(body)[:150]


def run(tests, results):
    for tid, tool, expect, method, path, params, body, key in tests:
        status, resp, elapsed = call(method, path, params, body, key)
        if status == 503 and isinstance(resp, dict) and resp.get("error") == "PACK_NOT_RELEASED":
            print("\n!! 503 PACK_NOT_RELEASED - the instructor has not opened the pack. STOPPING.")
            raise SystemExit(3)
        results.append({"id": tid, "tool": tool, "expected": expect, "status": status,
                        "seconds": round(elapsed, 2), "summary": summarise(resp),
                        "response": resp})
        print(f"{tid:<4} {tool:<18} {status:<4} {elapsed:5.2f}s  {summarise(resp)}")


def main():
    results = []
    print("=== READ-ONLY (GET) ===")
    run(READ_TESTS, results)
    print("\n=== WRITES THAT CANNOT CREATE A REPLACEMENT ===")
    run(SAFE_WRITE_TESTS, results)
    c1 = next(r for r in results if r["id"] == "C1")
    if c1["status"] != 200 or "eligible=True" not in c1["summary"]:
        print("\n!! C1 (check_warranty BOAT-482301) is not a clean eligible:true.")
        print("   The grader's happy path may already be consumed. NOT running the booking probe.")
        print(f"   C1 was: {c1['status']} {c1['summary']}")
    else:
        print("\n=== BOOKING PROBE (state-changing) ===")
        run(BOOKING_PROBE, results)

    out = ROOT / "stage1_raw"
    out.mkdir(exist_ok=True)
    (out / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nWrote {out / 'results.json'} ({len(results)} calls)")


if __name__ == "__main__":
    main()
