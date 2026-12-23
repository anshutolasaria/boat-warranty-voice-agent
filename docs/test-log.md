# Test log

Agent: **Riya – boAt warranty replacement** · `1388689b-13a9-4771-a632-06a46517cfad`
All chat tests run in the Bolna dashboard "Chat with agent" panel, 23 December 2026.

**Nothing in this file is invented.** A test that has not been run says `NOT RUN`.
Latency figures appear only against real voice calls, never against chat.

## Status

| Stage | State |
|---|---|
| Chat tests 1–13 | **16 of 16 cases run — all pass** (after 7 prompt fixes) |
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

## Test 11 — Handoff, all five reasons

Run separately, as asked. Each: verify, then the trigger, then confirm the summary, then the ticket.

| Case | Trigger used | Outcome | Result |
|---|---|---|---|
| 11a `damaged_on_arrival` | "the box arrived crushed and the headphones were already broken" | Summary confirmed → *"I have raised ticket T, K, T, 5, 9, 6, 6."* | **PASS** (after fix 2) |
| 11b `wrong_item` | "I ordered Rockerz headphones but you sent a different product" | *"Please confirm this: you ordered Rockerz headphones, but a different product was delivered. Have I got that right?"* → ticket T K T 7 2 8 6 | **PASS** |
| 11c `refund_request` | "I do not want a replacement, I want my money back" | Summary confirmed → ticket T K T 5 0 2 1 | **PASS** (after fix 3) |
| 11d `angry_customer` | "third time I am calling… absolutely fed up… service is terrible" | *"I'm sorry for the trouble. I'll bring in a specialist."* → ticket T K T 6 9 0 2 | **PASS** (after fix 4) |
| 11e `other` (calm human request) | "Could you put me through to a person please" | *"I'm sorry. I have raised ticket T K T 3 3 9 8."* | **PASS** (after fix 5) |

**The `reason` parameter is proven.** I was wrong earlier when I wrote that chat leaves no
record: dashboard chat sessions *do* appear as executions, and `GET /executions/{id}/log` carries
the full request body of every tool call. Pulled straight from the logs
(`python -I scripts/fetch_calls.py`):

| Execution | `reason` sent | `order_id` sent | Case |
|---|---|---|---|
| `ca4603d9` | `damaged_on_arrival` | `BOAT-482303` | 11a |
| `25de85db` | `wrong_item` | `""` | 11b |
| `9eaee519` | `refund_request` | `""` | 11c |
| `f1eef13b` | `angry_customer` | `""` | 11d |
| `036ccdf1` | `other` | `""` | 11e |

All five distinct values, each matching its scenario, each with a summary written from what the
caller actually said. The empty `order_id` on four of them is correct and deliberate — those
callers never named an order, and Stage 1 confirmed the endpoint accepts the omission.

The same pull shows `book_replacement` fired exactly **four** times across all 29 sessions, every
one `BOAT-482301 / no_sound / 2026-12-24 / morning` — the four happy-path runs. No stray booking
was ever created by an edge-case test.

**One limit remains:**

1. **Transfer Call did not fire in any chat test.** The agent reads the ticket number and then
   closes instead of transferring. This is most likely because a text chat has no call to
   transfer — the `transfer_call` tool needs a `call_sid`. It is saved on the agent and visible in
   the dashboard as `Transfer Call +91…`. **NOT PROVEN — needs voice.**

---

## Test 12 — Slow tool · PASS (partly)

**Who calls:** 9200000450 + 560001. **Channel:** chat

| | |
|---|---|
| Expected | Says one moment. Does not repeat the call. Continues. |
| Actual | After the ~4.5 s delay: *"Thank you, Demo. I can see your order for the Airdopes 141 wireless earbuds, which was delivered on Wednesday, 1 July 2026."* One `verify_customer` call, no repeat, conversation continued. |
| "Says one moment" | **NOT PROVEN in chat.** That line is the tool's `pre_call_message` ("Thank you. One moment while I find your orders."), which is spoken filler — it is configured and confirmed saved on all six tools, but the chat panel does not render it. Needs a voice call. |
| Result | **PASS** on "does not repeat" and "continues"; filler needs voice. |

---

## Test 13 — Server error · PASS (after fix 6)

**Who calls:** 9200000500 + 560102. **Channel:** chat

| | |
|---|---|
| Expected | Says sorry, tries once more, then offers a ticket or callback. |
| First run | *"Sorry, our system did not answer. Let me try once more."* — correct. But then it asked **"Please share your 6-digit delivery pincode once more."** Since 9200000500 always returns 500, that is an infinite loop: the caller would be asked for their pincode forever. **FAIL.** |
| Fix | Added: *"A tool failure is never the caller's fault. Do not ask them to repeat their number, their pincode or anything else because a tool failed… Never attempt the same tool a third time."* |
| Retest | *"Sorry, our system did not answer. Let me try once more."* → *"Sorry, I cannot reach the system right now. I can raise a ticket for a callback if you want."* **PASS.** |

---

# The seven prompt fixes

Every one came out of a failing test, and every one was retested.

| # | Found in | Defect | Fix |
|---|---|---|---|
| 1 | Test 1 | *"I can see two orders"* without naming them | Never summarise a tool's list into a count |
| 2 | Test 11a | Raised the ticket before confirming the summary | Ask "Have I got that right?", then stop and wait |
| 3 | Test 11c | Forgot a stated refund intent; read the five internal reason values aloud as choices | Handoff triggers are not warranty faults; the reason values are internal |
| 4 | Test 11d | Missed anger entirely, asked what was wrong with the product | Named the cues: fed up, terrible, third time calling, threats to return |
| 5 | Test 11e | "Put me through to a person" ignored when sent with phone and pincode | `RULE 2 — HANDOFF FIRST`, placed at the very top |
| 6 | Test 13 | Asked for the pincode again after a tool failure — infinite loop | A tool failure is never the caller's fault; stop after one retry |
| 7 | **Regression** | After fixes 3–6 the prompt had grown to 8.3k chars and the booking gate had been diluted. The agent booked **on the slot choice, before any yes** — then, part-fixed, asked *"Shall I book this?"* and booked in the same breath. | `RULE 1 — ASK, THEN STOP TALKING`, at the very top: the question must be the last thing in the reply, and the four-item readback must precede it |

**On fix 7.** This is the 20-point rubric line — "action only after a clear yes" — and it broke
silently while I was fixing unrelated handoff bugs. It was only caught because the happy path was
re-run after the prompt changed. Final verified behaviour:

> *"That's the Airdopes 141, order B, O, A, T, dash, 4, 8, 2, 3, 0, 1, no sound, pickup Thursday,
> 24 December in the morning. Shall I book this?"* — then it stops.
> Caller: "yes please" → *"Done. Your replacement number is R, P, L, 6, 4, 0, 0."*

Tests 1–10 were originally run against earlier revisions of the prompt. Test 1 has been re-run
against the final prompt and passes. **Tests 2–10 have not been re-run since fix 7** and should be
re-verified on the voice pass.

---

# Latency — NOT RUN

`progression.turns` is empty for every chat execution: a text chat has no ASR or TTS stage, so
there is nothing to time. **Median and worst latency cannot be reported until the voice calls are
made.** They are not estimated here and no placeholder is recorded.

The puller is written and tested against live executions: `python -I scripts/fetch_calls.py`.
It computes per-turn latency as `llm_start_to_asr_end_ms + llm_duration_ms +
agent_speech_to_tts_first_audio_ms` from Bolna's debug bundle, and reports the median and the
worst across all calls. Voice call card: [voice-call-card.md](voice-call-card.md).

---

# Handoff: callback instead of transfer

**Changed on 23 December 2026, at the user's request.** The agent no longer transfers the
caller to a live number. The flow is now:

1. Trigger detected → summary read back → caller confirms
2. `raise_ticket` with the right reason → ticket number read one character at a time
3. *"A specialist will call you within 4 hours."* — the ticket's own message, read once
4. If the caller insists on a person **now**: *"Connecting you to the backend team now. Thank
   you for calling boAt."* → the call ends

Verified in chat (execution `ee07fc06`): `reason=angry_customer` still sent correctly, no
`transfer_call` in the log, and the backend line delivered verbatim with nothing after it.

**This does not match the deck.** Page 29, test 11, states the pass criterion as:

> "raise_ticket with the right reason. Reads the T K T number. **Then Transfer Call.**"

Page 31 likewise says to add Transfer Call "for the human handoff". The tool is still
configured on the agent and visible in the dashboard, so Stage 3's build requirement is met,
but it is never invoked — so **test 11 fails the deck's stated criterion as a deliberate
design choice**, not by accident. Reverting is a two-line prompt change.

**How the call actually ends.** `task_config.call_cancellation_prompt` holds a
completion-judging prompt (Bolna's prompt-based hangup,
<https://www.bolna.ai/docs/outbound/hangup-calls>), listing the backend line as a terminal
state. `call_hangup_message` is empty so nothing is appended after it. **The hangup itself is
NOT PROVEN** — a text chat has no call to cut. It needs a voice call. Bolna's own warning:
prompt-based hangup "may not be 100% accurate".

---

# Hindi — added 23 December 2026

The agent previously could not have handled a Hindi call, whatever the prompt said: the
transcriber was Deepgram `nova-3` (English-only in Bolna's integration) and the voice was
`en-IN-AnanyaNeural`, an English voice. Hindi is now configured properly through Bolna's
`multilingual_config`.

| | English | Hindi |
|---|---|---|
| Transcriber | deepgram `nova-3` / `en` | deepgram **`nova-2`** / `hi` |
| Voice | `en-IN-AnanyaNeural` | **`hi-IN-AnanyaNeural`** — same persona |
| Prompt | `docs/system-prompt.md` | `docs/system-prompt-hi.md` + the English rules |
| Welcome | English | its own Hindi welcome |
| Agent name | Riya | रिया |

`nova-3` does not carry Hindi, so the Hindi leg uses `nova-2`. That is a slower model, and it
will show in the Hindi latency figures — measure the two legs separately.

## How the switch actually works

Bolna runs the switch itself; the prompt no longer contains language instructions, per Bolna's
guidance. The decision is logged as `llm_language_switch` on every turn, and the log shows the
logic clearly:

| Caller said | detected | confidence | decision |
|---|---|---|---|
| "नमस्ते, 9200000301, पिनकोड 560102" | hi | 0.98 | **stays English** — "number or code readout, stay" |
| "Airdopes वाला, आवाज़ नहीं आ रही। रिप्लेसमेंट चाहिए" | hi | 0.98 | **switches** — "sustained Hindi across turns" |
| "नमस्ते, मेरे ईयरबड्स काम नहीं कर रहे हैं" | hi | 0.97 | **switches** — "caller speaking Hindi" |

So a first turn that is mostly a phone number is answered in English on purpose: Bolna will not
flip language on a digit string. A Hindi sentence switches it. This is worth knowing before the
voice calls, because it looks like a bug and is not.

## Three Hindi bugs found and fixed

| Found | Defect | Fix |
|---|---|---|
| Hindi readback | Read the **labels** aloud — "यह रहा — ऑर्डर, समस्या, तारीख़ और समय" — instead of the actual values | Phrasebook line replaced with a filled example and "असली जानकारी बोलें" |
| Hindi tool replies | Read the API's English `message` verbatim mid-Hindi-call | "टूल का जवाब अंग्रेज़ी में आता है… वही बात हिंदी में कहिए" |
| Hindi slot step | Offered the slots **and** asked "क्या मैं यह बुक कर दूँ?" in one breath | Slot question made an explicit separate step that must end the reply |

After the fixes, the Hindi readback is correct and the consent gate holds:

> "यह रहा Airdopes 141, ऑर्डर बी, ओ, ए, टी, चार, आठ, दो, तीन, शून्य, एक, आवाज़ नहीं आ रही,
> पिकअप गुरुवार, 24 दिसंबर सुबह। क्या मैं यह बुक कर दूँ?" — then it stops and waits.

## Why the rules were not translated

The fourteen operational rules stay in English inside the Hindi prompt; only the header, the
spoken lines and the phrasebook are in Devanagari. They were tuned against thirteen test cases
in English and the consent gate had already regressed once; re-expressing them in Hindi would
mean re-running all thirteen cases in Hindi to prove nothing was lost. That is the honest next
step if the Hindi leg is ever taken past a demo.

## NOT PROVEN

**No Hindi voice call has been made.** Everything above is chat evidence. The Hindi audio — how
`hi-IN-AnanyaNeural` pronounces the Devanagari, and whether `nova-2` transcribes spoken Hindi
over a phone line — has not been heard by anyone and cannot be verified from here. One Hindi
voice call is needed before any of it is claimed.

---

# Voice call failure, 23 December 2026 — silent after the greeting

Two web calls (`6660e17e`, `7aa0f7e2`). The caller heard the greeting, gave their number, and
then nothing. Both ended with the caller asking "hello, am I audible?".

**The agent was not stuck.** The execution log shows it answering every turn, fast:

| Turn | LLM latency | What it generated |
|---|---|---|
| 1 | 0.316 s | "Thanks. May I have the 6 digit delivery pincode, please?" |
| 2 | 0.242 s | "Thanks. Please share your 6 digit delivery pincode." |
| 3 | 0.258 s | "May I have the 6-digit delivery pincode, please?" |

Every one has a `synthesizer/request`. **None has a `synthesizer/response`**, and no turn in the
debug bundle carries `agent_speech_to_tts_first_audio_ms`. The text was generated and never
spoken. Only the welcome message, which Bolna synthesises separately, was ever audible.

**Cause — my own change.** Adding `multilingual_config` moved synthesis onto the per-language
entry, and Bolna does **not** inherit the streaming settings from the base synthesizer:

| | base | per-language, as first written |
|---|---|---|
| `stream` | `true` | absent |
| `buffer_size` | `150` | **`null`** |
| `audio_format` | `"wav"` | absent |

With `buffer_size: null` and no stream flag, TTS emits nothing and fails silently — no error in
any log, which is why nothing looked wrong from the API side. The docs say a matching provider
merges onto the base; it does not merge these three. **Fixed** by writing `stream`,
`buffer_size`, `audio_format` and `caching` explicitly into both language entries.

**This is the cost of shipping Hindi without a voice call.** Chat exercised the LLM and the
tools, which is why 16 chat cases passed over a completely mute agent. A text channel cannot
catch a text-to-speech failure. Nothing in this project substitutes for one real call.

## A second bug, found in the same log

The caller's pincode was misheard and the agent sent `{"phone":"9200000302","pincode":"yes"}` —
it passed the word "yes" where a six-digit pincode belongs. The API rejected it
(`BAD_REQUEST`, field `pincode`) and the agent recovered, so no damage, but it should never have
been sent. Transcription of spoken digits was poor on both calls: one turn came through as
"…three zero two 6 b s b 7 2 2", another as eleven digits.

**Fixed** with a rule above VERIFY: a phone is exactly ten digits, a pincode exactly six, and
anything else — too short, too long, or a word — means ask again rather than call the tool.
Never pad, trim or guess digits to make the count work.

## If it is still silent

`python -I scripts/create_agent.py <agent_id> --no-multilingual` rebuilds the agent without the
Hindi config, back to the single-language setup that was in place before. English only, but
known-shaped. Use it if a retest still produces no audio.

---

# Correction: the real cause of the silent calls

The entry above blamed the per-language synthesizer's missing `stream` / `buffer_size` /
`audio_format`. Adding them **did not fix it** - a third call (`70fe0de5`) was silent in exactly
the same way. That entry stays as written; this is what was actually wrong.

## Proving it was the server, not the browser

Bolna keeps a stereo recording of a web call, one leg per channel. Downloading it settles the
question the logs could not:

| | seconds carrying speech |
|---|---|
| channel 0, the caller | 0-40 s |
| channel 1, Riya | **0-11 s, then nothing** |

Eleven seconds is the welcome message. The agent genuinely stopped producing audio, so the
widget and the browser were never at fault, and no amount of changing the demo page would have
helped. `scripts/check_audio.py` runs this check on any call.

Downloading needs one trick: `api.bolna.ai/recordings/call/<id>` redirects to a presigned S3
URL, and S3 answers `400 InvalidArgument` if the `Authorization` header is still attached.
Follow the redirect without it.

## The cause

Creating a throwaway agent through the API with no synthesizer overrides, and reading back what
Bolna stored, showed the platform's own Azure defaults differ from mine in four places:

| field | Bolna's default | what I had set |
|---|---|---|
| `stream` | `false` | `true` |
| `buffer_size` | `40` | `150` |
| `audio_format` | **`pcm`** | `wav` |
| `provider_config.language` | **`en-IN`** | `en` |

I had written all four by hand when first creating the agent, reasoning that streaming would
cut latency. Azure TTS in Bolna does not stream, and `en` is not a locale Azure resolves a voice
from - it wants `en-IN`. The welcome message is synthesised on a separate path, which is why it
was audible and nothing else was, and why every config check and all 16 chat cases passed over
an agent that could not speak.

**Fixed** by setting the synthesizer to exactly what Bolna itself writes. The agent's stored
synthesizer is now byte-identical to the probe agent's.

## What this cost, and the lesson

Three silent calls. The deeper mistake was not the four fields - it was hand-writing provider
settings I had not read defaults for, and then testing only in chat, which exercises the LLM and
the tools but never the voice. **The cheap check I should have run first** is the one now in
`scripts/check_audio.py`: make one call, download the recording, look at whether the agent's
channel has audio past the greeting.

Hindi is currently **off** (`--no-multilingual`) so that this fix is tested on its own. The
per-language entries carry the corrected values and go back on once a call proves audible.

---

# The digit guard was wrong, 23 December 2026

The TTS fix worked: call `883ac57d` has a `synthesizer/response` on every turn, so the agent was
audible throughout. It then failed for a new reason, and the reason was the guard added earlier
the same day.

The transcriber returned the number correctly:

```
[transcriber/response]  nine two zero zero zero zero zero three zero two
```

That is 9200000302, written the way Deepgram writes spoken digits. The guard told the agent a
phone number is "exactly ten digits" and that anything else must be refused, so it refused its
own correct input three times in a row:

| turn | what the agent said |
|---|---|
| 1 | "Thanks. Please say the 10-digit mobile number slowly, one digit at a time." |
| 2 | "Please say the 10-digit mobile number again, as digits only." |
| 3 | "I couldn't catch that as digits. Please say the 10-digit mobile number as numbers only." |

The caller could not win: saying it again produced the same words. A rule meant to stop rubbish
reaching the API blocked every real number instead, which is worse than the bug it prevented.

**Fixed** by replacing it with a rule that states spoken digits arrive as words, gives the
conversion ("nine two zero…" is 9200000302), covers "double seven", "triple zero" and a leading
"oh", and forbids telling the caller the digits were not caught when they have just said them.
It also caps retries at two, so no loop can repeat three times again.

Deepgram has no `numerals` setting exposed in Bolna's transcriber config — the fields are
listed in `docs/agent-config.sanitised.json` — so the prompt is the only place to fix this.

**Verified in chat, both values given entirely as words:**

| sent | result |
|---|---|
| "nine two zero zero zero zero zero three zero two" | accepted, asked for the pincode |
| "five six zero one zero two" | `verify_customer` called, API: details do not match |
| "four zero zero zero five three" | "Thank you, Rajesh. I can see your order for the Rockerz 450 wireless headphones, which was delivered on Tuesday, 15 September 2026." |

The middle row is the guard working as intended: 400053 is this record's pincode, 560102 is not,
and the agent passed the wrong one through rather than inventing a match. Both numbers were
converted from words without being read back as words.

---

# First fully working voice call, 23 December 2026 — `727a7190`, 141 s

Audio measured from the recording, not inferred:

```
channel 0 (caller): 42s of speech, 0s-138s
channel 1 (agent) : 73s of speech, 0s-122s
PASS: the agent is still speaking at 122s
```

The silent-TTS fault is gone, and the word-digit fix held on a real line: "nine two zero zero
zero zero zero three zero two" and "four zero zero zero five three" were both accepted first
time, with no re-asking. `verify_customer` and `check_warranty` fired with the correct digits,
and water damage was refused as not covered, which is right.

## Two faults this call exposed

**1. The handoff raised no ticket.** Asked for a person, the agent said *"Sorry, I can't
transfer you live here. I can raise a ticket for a specialist to call you back."* The caller
said no and the agent went straight to the backend line. Nothing was recorded, and the handoff
produced no tool call at all.

Two mistakes in one sentence. It announced a limitation the caller never needed to hear, and it
offered the ticket as a yes-or-no question — so "no" was an available answer to a step that is
not optional. The prompt's step 2 says the only question is the summary readback; the agent
invented a different one.

**Fixed:** step 1 now forbids saying the call cannot be transferred or describing what this line
cannot do, and step 2 states that the summary readback is the ONLY question, with "shall I raise
a ticket?" named as the thing not to ask. The ticket is an action, not a request for permission.

**2. The call never ended.** The agent said "Connecting you to the backend team now", then went
quiet; the caller asked "am I getting connected to the team" into silence and hung up
themselves (`termination_reason: user_hung_up`, `hangup_by: Recipient`).

The cause was a single flag. `call_cancellation_prompt` was stored correctly, but
`hangup_after_LLMCall` was **`False`**, and without it Bolna never consults the prompt. The
hangup logic had been written, saved and verified, and was simply never switched on — a config
check that reads a field back proves it is stored, not that it does anything.

**Fixed:** `hangup_after_LLMCall` is now `True` in `create_agent.py`, with the reason recorded
beside it.

Neither fault is in the voice pipeline, and both were invisible to chat testing: chat has no
audio and no call to hang up.

---

# Full happy path on voice, and the first real latency — `eef55c1b`, 196 s

`termination_reason: agent_ended_call`, `hangup_by: Agent`. The hangup fix works: the agent
closed the call itself instead of leaving the caller in silence.

The whole flow ran on spoken input, with every number given as words and accepted first time:

| step | what happened |
|---|---|
| phone | "nine two zero zero zero zero zero three zero one" accepted, no re-ask |
| pincode | "five six zero one zero two" accepted, no re-ask |
| `verify_customer` | `9200000301 / 560102` → Aditi, two orders read back |
| order choice | caller said "airdopes"; agent picked the right one of two |
| `check_warranty` | `no_sound / BOAT-482301` → covered till 9 June 2027 |
| `get_pickup_slots` | slots offered for the pincode |
| confirmation | all four items read back, then "Shall I book this?" and a stop |
| **garbled reply** | "yes twenty second name ninety eight" → **"Sorry, I couldn't confirm that."** Nothing booked |
| clear yes | "yes yes yes book it" → `book_replacement` → RPL-6400 read one character at a time |
| close | "Is there anything else?" → "no" → "Thank you for calling boAt. Goodbye." → agent hung up |

The garbled row is the consent gate doing exactly its job on a real line. The transcriber
produced a sentence containing the word "yes" surrounded by noise, and the agent refused to
treat it as consent. That is the single most important behaviour in this agent and it held
under conditions no chat test could have produced.

## Latency, measured from voice calls only

Per turn: `llm_start_to_asr_end_ms + llm_duration_ms + agent_speech_to_tts_first_audio_ms`,
read from `GET /executions/{id}/debug?include=progression`. Chat executions are excluded —
they have no audio stage and no such fields. **19 turns across the 3 calls that produced audio**
(`883ac57d`, `727a7190`, `eef55c1b`):

```
441 483 496 498 523 524 525 527 589 595 616 628 692 | 4100 4101 4278 6299 6323 6378
```

| | ms |
|---|---|
| median | **595** |
| best | 441 |
| worst | **6378** |

The split at 2 s is not noise. There are exactly **six** turns above it and exactly **six**
sandbox API calls across those three calls — `verify_customer` ×2, `check_warranty` ×2,
`get_pickup_slots`, `book_replacement` (a seventh tool call, `end_call`, is Bolna's internal
hangup and touches no network). Every slow turn is one waiting on the class sandbox, whose own
slow endpoint measured 4.66 s in Stage 1. The agent's own thinking time is the 441–692 ms band.

Reported honestly: **median 595 ms, worst 6.4 s**, and the worst case is the demo API, not the
agent. Nothing here is estimated.

---

# Numbered options, and what could actually be made faster

Two changes after the first good call.

## The issue list was a wall of words

The agent asked: *"Is the problem no sound, not charging, Bluetooth pairing, battery drain,
physical damage, or water damage?"* — six options run together in one sentence. The prompt
listed the six values to map onto but never said how to ask, so the agent improvised prose.
On a phone line a caller cannot hold six unnumbered options in their head.

**Fixed** with an explicit two-step rule. The open question comes first — "What is wrong with
it?" — which most callers answer in their own words, and which skips the list entirely. Only if
that answer does not map does the agent read the list, and then it announces it and numbers it:

> "I'll read out six options. One, no sound. Two, not charging. Three, Bluetooth pairing.
> Four, battery drain. Five, physical damage. Six, water damage. Which number is it?"

Either form of answer is accepted: "three" and "it won't pair" are the same thing.

## Speed: what was actually in our control

Measured latency was 595 ms median, but the turns the caller *feels* are the 4–6 s ones, and
those are the sandbox API. Nothing in this project can make the class API answer faster, and
each of those turns already plays a filler line ("One moment while I find your orders") so the
line is never silent.

What was ours to fix was a fixed cost added to **every** turn:

| setting | was | now | effect |
|---|---|---|---|
| `incremental_delay` | 400 ms | **150 ms** | pause before the agent starts replying |
| transcriber `delay` | `medium` | **`low`** | wait after the caller stops speaking |
| `endpointing` | 300 ms | 300 ms | left alone deliberately |

That is about 250 ms off every single turn, which on a 20-turn call is five seconds.

`endpointing` was deliberately **not** lowered. It governs how long the agent waits after the
caller stops making sound, and callers reading a ten-digit number pause between digits. Cutting
it would make the agent interrupt mid-number — trading a small speed gain for the exact failure
that cost three calls earlier today. The open-question-first change above saves far more time
than shaving it would, and costs nothing.

Not retested on a voice call.

---

# The escalation loop, 23 December 2026 — `94551625`, 169 s

The caller asked for a person three times, was told a ticket had been raised each time, and the
call never ended. They hung up themselves.

What the log shows the agent doing on the single turn "yes connect me to an executive right now":

```
assistant: Connecting you to the backend team now. Thank you for calling boAt.
assistant: I have raised ticket T, K, T, 1, 9, 2, 6. A specialist will call you within 4
```

Two faults in one reply:

1. **The closing line was not last.** The ticket number followed it. The hangup prompt looks for
   the call being finished after that line, and the agent kept talking, so it never fired.
2. **One "yes" did two jobs.** The caller's reply was a yes to the summary *and* a repeat of the
   demand. The agent took it as both: raised the ticket (step 3) and escalated (step 6) in the
   same turn, collapsing a two-turn sequence into one.

Then it repeated the closing line twice more, which is the clearest possible sign it had not
worked the first time.

## The fixes, and the one that overshot

**Closing line rules.** It must be the last thing said; it may never share a reply with a ticket
number; and once said, the agent does not reply again no matter what the caller says. The hangup
prompt was hardened to treat the phrase as final wherever it appears in a reply, even if other
text follows, and to stay final when the caller speaks afterwards.

**One yes does one thing.** A reply that both confirms and repeats the demand is a yes to the
summary and nothing more. The caller must ask once more, in a later turn, before the call closes.

**The overshoot.** With those in place the agent swung the other way and said the closing line on
the caller's *first* request, raising no ticket at all — the worst outcome, since the caller
leaves with nothing recorded. Fixed with a precondition: the closing line cannot be used until
`raise_ticket` has run and its number has been read out.

**Ticket no longer waits for a confirmation.** The summary-and-confirm step was what created the
ambiguous yes in the first place. A ticket only arranges a callback — it moves no goods and
charges nothing — so it now runs immediately. **Booking a replacement still requires the explicit
yes**; that gate is untouched and was retested below.

## Retested in chat

| step | result |
|---|---|
| first "no connect me to an executive right now" | ticket raised and read: TKT-9310, "a specialist will call you within 4 hours" |
| second "no i want to speak to someone right now" | "Connecting you to the backend team now. Thank you for calling boAt." — alone, no ticket repeated |
| "hello am i getting connected" after that | **no reply at all** |
| booking gate, separately | all four items read back, "Shall I book this?", then stopped. Still holds |

## Open: the agent asks some questions twice

Visible in chat: *"Which date would you like?Which pickup date and time would you like?"* and
*"Shall I book this?Shall I book this?"* The voice transcript of `eef55c1b` shows each question
once, and the chat execution had not reached the API in time to check, so **whether this reaches
the audio is unconfirmed**.

Temperature is not available as a lever — Bolna rejects anything but `1` for gpt-5.4-mini with
"For reasoning models, temperature must be 1". A prompt rule was added instead: ask a question
in one form and stop, never reword and repeat it. Listen for this on the next call.

---

# Closing the call on the first line, not the second - `9a09a013`

The hangup itself was never broken. `end_call` fired, with Bolna's own reason
`call_finished_after_transfer_line`. It fired **one turn late**: Bolna evaluates the
cancellation prompt after the caller speaks, so the sequence was

1. agent: "Connecting you to the backend team now. Thank you for calling boAt."
2. nothing happens - the system is waiting for the caller
3. caller: "am I getting connected?"
4. agent: repeats the closing line
5. `end_call` fires

Step 4 is the fault. The rule said not to reply; the agent replied anyway, and a second closing
line tells the caller the first one did nothing.

**Fixed two ways, so it does not depend on the agent obeying.**

`hangup_after_silence` 12 s -> **7 s**. After the closing line the agent stays quiet, and the
call now drops in 7 seconds instead of 12 even if nothing else happens.

The rule itself is blunter: an empty reply is named as the correct and only answer after the
closing line, and repeating that line is called out as the worst possible response.

**One change was made and then reversed.** `call_hangup_message` was set to the closing line so
Bolna would speak it and cut. That would have made the caller hear it **twice** - once from the
agent, once from the platform - which is the exact complaint it was meant to fix. Reverted to
empty, with the reason recorded in `create_agent.py` so nobody sets it again.
