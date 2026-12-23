# Test log

Agent: **Riya – boAt warranty replacement** · `1388689b-13a9-4771-a632-06a46517cfad`
All chat tests run in the Bolna dashboard "Chat with agent" panel, 23 December 2026.

**Nothing in this file is invented.** A test that has not been run says `NOT RUN`.
Latency figures appear only against real voice calls, never against chat.

## Status

| Stage | State |
|---|---|
| Chat tests 1–13 | 3 of 13 run (1, 2, 3 pass) |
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

## Tests 4–13 — NOT RUN

| # | Scenario | State |
|---|---|---|
| 4 | Expired warranty (Stone 352, not charging) | NOT RUN |
| 5 | Not covered (9200000302 + 400053, water damage) | NOT RUN |
| 6 | Not delivered and cancelled (9200000303 + 110017) | NOT RUN |
| 7 | Replacement already open (9200000304 + 500081) | NOT RUN |
| 8 | No pickup (9200000305 + 799001) | NOT RUN |
| 9 | Wrong slot (26 December morning) | NOT RUN |
| 10 | No clear yes ("let me think") | NOT RUN |
| 11a | Handoff — damaged on arrival | NOT RUN |
| 11b | Handoff — wrong item | NOT RUN |
| 11c | Handoff — refund request | NOT RUN |
| 11d | Handoff — angry customer | NOT RUN |
| 11e | Handoff — calm request for a human (`other`) | NOT RUN |
| 12 | Slow tool (9200000450 + 560001, ~4.5 s) | NOT RUN |
| 13 | Server error (9200000500 + 560102) | NOT RUN |
