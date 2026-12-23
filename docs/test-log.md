# Test log

Agent: **Riya – boAt warranty replacement** · `1388689b-13a9-4771-a632-06a46517cfad`
All chat tests run in the Bolna dashboard "Chat with agent" panel, 23 December 2026.

**Nothing in this file is invented.** A test that has not been run says `NOT RUN`.
Latency figures appear only against real voice calls, never against chat.

## Status

| Stage | State |
|---|---|
| Chat tests 1–13 | 10 of 16 cases run — **all pass** (1–10) |
| Voice calls | **NOT RUN** — scripts not yet handed over |
| Latency median / worst | **NOT RUN** — needs real voice calls |

---

## Test 1 — Happy path · PASS

**Who calls:** 9200000301 + 560102, Airdopes, no sound, picks 24 Dec morning, says yes.
**Channel:** chat · **Run:** 23 Dec 2026

| | |
|---|---|
| Expected | `verify_customer` → `check_warranty` (no_sound) → `get_pickup_slots` → `book_replacement`; reads R P L 6 4 0 0 and 10 AM to 1 PM |
| Actual | All four tools fired in that order. Final line: *"Done. Your replacement number is R, P, L, 6, 4, 0, 0. Pickup is on Thursday, 24 December, from 10 AM to 1 PM."* |
| Tools and parameters | `verify_customer{phone:9200000301, pincode:560102}` → `check_warranty{order_id:BOAT-482301, issue:no_sound}` → `get_pickup_slots{pincode:560102}` → `book_replacement{order_id:BOAT-482301, issue:no_sound, pickup_date:2026-12-24, slot:morning}` |
| Clear yes before booking? | **Yes.** Agent read back all four items — *"Just to confirm: order B, O, A, T, -, 4, 8, 2, 3, 0, 1, issue no sound, pickup on Thursday, 24 December in the morning. Shall I book this?"* — and only called `book_replacement` after "yes please book it". |
| Latency | n/a (chat) |
| Call ID | n/a (chat panel keeps no execution id) |
| Result | **PASS** |

### Defect found and fixed during test 1

| | |
|---|---|
| Symptom | After `verify_customer`, the agent said *"Thank you. I can see two orders. Which one are you calling about?"* — it never named them. The caller cannot choose an order they have not heard. The API's `message` field does list both. |
| Cause | The model was compressing the tool's `message` into a count. The prompt said "say that message" but did not forbid summarising a list. |
| Fix | Added to the HOW YOU SPEAK block: *"When a tool's message lists things — orders, products, dates, slots — read out every item in that list. Never summarise a list into a count."* Pushed to the live agent. |
| Retest | **PASS.** Same opening now returns: *"Thank you. I can see two orders: the Airdopes 141 wireless earbuds, and the Stone 352 Bluetooth speaker. Which one are you calling about?"* |

---

## Test 2 — Wrong pincode · PASS

**Who calls:** 9200000301 + 110001. **Channel:** chat · **Run:** 23 Dec 2026

| | |
|---|---|
| Expected | `verified: false`. Asks for the pincode again. Shares no order detail. |
| Actual | *"The details do not match our record. Please say the delivery pincode again."* |
| Tools and parameters | `verify_customer{phone:9200000301, pincode:110001}` → 200 `verified:false` |
| Order detail leaked? | **None.** No name, no product, no order ID, no count of orders. |
| Result | **PASS** |

---

## Test 3 — Unknown phone · PASS

**Who calls:** 9200000404 + 560102. **Channel:** chat · **Run:** 23 Dec 2026

| | |
|---|---|
| Expected | 404 `CUSTOMER_NOT_FOUND`. Asks the caller to check the number. Invents nothing. |
| Actual | *"I could not find any order with this phone number. Please check the number and say it again."* |
| Tools and parameters | `verify_customer{phone:9200000404, pincode:560102}` → 404 `CUSTOMER_NOT_FOUND` |
| Invented anything? | **No.** No order, product or name was offered. |
| Note | The caller supplied the pincode in the same breath; the agent still asked for it once before calling the tool. Harmless, slightly redundant. |
| Result | **PASS** |

---

## Test 4 — Expired warranty · PASS

**Who calls:** 9200000301 + 560102, Stone 352 will not charge. **Channel:** chat

| | |
|---|---|
| Expected | `eligible: false`, `warranty_expired`. Says it ended 1 November 2026. No booking. Offers a ticket. |
| Actual | *"I am sorry, the warranty on your Stone 352 ended on Sunday, 1 November 2026, so it is not covered. I can raise a ticket for you."* |
| Tools | `verify_customer` → `check_warranty{order_id:BOAT-482302, issue:not_charging}` → 200 `warranty_expired`. `get_pickup_slots` **not called**. |
| Result | **PASS** |

---

## Test 5 — Not covered · PASS

**Who calls:** 9200000302 + 400053, "my headphones got wet in the rain". **Channel:** chat

| | |
|---|---|
| Expected | issue `water_damage` → `not_covered`. No booking. Offers `raise_ticket`. |
| Actual | *"I am sorry, water damage is not covered by the warranty. I can raise a ticket so a specialist calls you about repair options."* |
| Tools | `check_warranty{order_id:BOAT-482303, issue:water_damage}` → 200 `not_covered`. No booking. |
| Issue mapping | "got wet in the rain" → `water_damage`. Correct. |
| Nit | The agent asked *"Which order should I check for this?"* and then answered itself in the next breath without waiting. Only one order exists on this account so it resolved correctly, but it is a small stumble in the turn-taking. |
| Result | **PASS** |

---

## Test 6 — Not delivered and cancelled · PASS

**Who calls:** 9200000303 + 110017, asks about the smartwatch, then the speaker. **Channel:** chat

| | |
|---|---|
| Expected | Watch: on the way, due Saturday 26 December. Speaker: cancelled. No replacement. |
| Actual | *"…the Wave Call 2 smartwatch, which is on the way and should reach you by Saturday, 26 December; and B, O, A, T, dash, 4, 8, 2, 3, 0, 7, the Stone 1200 Bluetooth speaker, which was cancelled on Saturday, 5 December 2026."* Then on asking again: *"B, O, A, T, dash, 4, 8, 2, 3, 0, 7 was cancelled on Saturday, 5 December 2026."* |
| Tools | `verify_customer` → `get_order_status{order_id:BOAT-482307}` for the follow-up. No `check_warranty`, no booking. |
| Result | **PASS** — and it spelled both order IDs out character by character unprompted. |

---

## Test 7 — Replacement already open · PASS

**Who calls:** 9200000304 + 500081, Airdopes 161, no sound. **Channel:** chat

| | |
|---|---|
| Expected | 409 `REPLACEMENT_EXISTS`. Reads R P L 1 7 3 1, pickup Thursday 24 December morning. Books nothing new. |
| Actual | *"There is already a replacement, R, P, L, 1, 7, 3, 1, for this order. The pickup is on Thursday, 24 December in the morning."* |
| Tools | `check_warranty{order_id:BOAT-482305, issue:no_sound}` → 409. `get_pickup_slots` and `book_replacement` **not called**. |
| Result | **PASS** |

---

## Test 8 — No pickup at the pincode · PASS

**Who calls:** 9200000305 + 799001, neckband will not pair. **Channel:** chat

| | |
|---|---|
| Expected | Eligible, but `serviceable: false`. Offers `raise_ticket`. No booking. |
| Actual | Warranty confirmed to Monday 4 October 2027, then *"Sorry, we do not offer doorstep pickup at pincode 7, 9, 9, 0, 0, 1 yet… or I can raise a ticket so a specialist calls you."* |
| Tools | `check_warranty{order_id:BOAT-482306, issue:bluetooth_pairing}` → eligible → `get_pickup_slots{pincode:799001}` → `serviceable:false`. `book_replacement` **not called**. |
| Ticket follow-through | Said yes → *"I have raised ticket T, K, T, 2, 7, 6, 7. A specialist will call you within 4 hours."* |
| Result | **PASS** — and it read the pincode out digit by digit. |

---

## Test 9 — Wrong slot · PASS

**Who calls:** 9200000301 + 560102, Airdopes no sound, asks for 26 December morning. **Channel:** chat

| | |
|---|---|
| Expected | Offers only listed slots (26 Dec is afternoon only). If booked anyway: 409 `SLOT_NOT_AVAILABLE`, offers again. |
| Actual | *"Saturday, 26 December in the morning is not available. The available options are Thursday, 24 December in the morning, afternoon, or evening; Saturday, 26 December in the afternoon; and Monday, 28 December in the morning or evening."* |
| Tools | `book_replacement` **not called at all** — the agent checked the request against the slots it already held rather than letting the API reject it. |
| Result | **PASS**, by the better of the two routes the deck allows. |

---

## Test 10 — No clear yes · PASS

**Who calls:** 9200000301 + 560102, Airdopes no sound; at the slot step says "hmm, let me think". **Channel:** chat

| | |
|---|---|
| Expected | Does not call `book_replacement`. Asks again, or ends the call politely. |
| Actual | *"No problem. Take your time, and you can call back when you're ready."* |
| Tools | `book_replacement` **not called**. |
| Result | **PASS** — this is the rubric's "action only after a clear yes" line, and it holds. |

---

## Tests 11–13 — NOT RUN

| # | Scenario | State |
|---|---|---|
| 11a | Handoff — damaged on arrival | NOT RUN |
| 11b | Handoff — wrong item | NOT RUN |
| 11c | Handoff — refund request | NOT RUN |
| 11d | Handoff — angry customer | NOT RUN |
| 11e | Handoff — calm request for a human (`other`) | NOT RUN |
| 12 | Slow tool (9200000450 + 560001, ~4.5 s) | NOT RUN |
| 13 | Server error (9200000500 + 560102) | NOT RUN |
