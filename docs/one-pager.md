# Riya — boAt warranty replacement voice agent

**Anshu Tolasaria · Section A** · Independent student case study, mock data, not affiliated
with or endorsed by boAt.

An inbound voice agent that takes a warranty complaint end to end: it verifies the caller,
finds their order, maps the fault, checks the warranty, offers pickup slots, books a free
replacement only after a spoken yes, and raises a ticket for anything it cannot resolve.

| | |
|---|---|
| **Agent ID** | `1388689b-13a9-4771-a632-06a46517cfad` |
| **Call it** | https://anshutolasaria.github.io/boat-warranty-voice-agent/ |
| **Stack** | Deepgram nova-3 · gpt-5.4-mini · Azure TTS (en-IN, Ananya) — $0.06/min |

## Everything a reviewer needs

| What | Where |
|---|---|
| **System prompt** | [docs/system-prompt.md](system-prompt.md) |
| **Tool JSONs** (six, class key replaced) | [tools/](../tools) — [verify_customer](../tools/verify_customer.json) · [get_order_status](../tools/get_order_status.json) · [check_warranty](../tools/check_warranty.json) · [get_pickup_slots](../tools/get_pickup_slots.json) · [book_replacement](../tools/book_replacement.json) · [raise_ticket](../tools/raise_ticket.json) |
| **Test log** | [docs/test-log.md](test-log.md) |
| **Agent config** (no secrets) | [docs/agent-config.sanitised.json](agent-config.sanitised.json) |
| **Call flow diagram** | [docs/call-flow.md](call-flow.md) |
| **Stage 1 API results** | [docs/STAGE1-api-test-results.md](STAGE1-api-test-results.md) |
| **Stack reasoning and cost** | [docs/stack-choice.md](stack-choice.md) |
| **Pitch deck** | [deck/boat-warranty-voice-agent.pptx](../deck/boat-warranty-voice-agent.pptx) |
| **Self-assessment** | [docs/submission.md](submission.md) |

## What is actually proven

- **Stage 1:** 45 calls against the class sandbox. Every status code exercised, including the
  4.66 s slow case. BOAT-482301 *can* be booked twice; `raise_ticket` works without `order_id`.
- **16 scenarios pass in chat**, with tool parameters pulled from Bolna's execution log rather
  than retyped. All five `raise_ticket` reason codes proven from separate executions.
- **A full voice call passes end to end** (`eef55c1b`, 196 s): spoken digits accepted as words,
  four tools in order, booked only after a clear yes, and the agent ended the call itself.
- **Latency: 595 ms median, 6.4 s worst**, from 19 turns across the 3 voice calls that produced
  audio. Every turn over 2 s is one waiting on the class sandbox — there are exactly six of
  each. Chat executions are excluded; they have no audio stage.
- **The consent gate held on voice** against a garbled "yes twenty second name ninety eight",
  which booked nothing.

## A real voice call, start to finish

Execution `9a09a013`, 140 s, out-of-warranty with a handoff. Pulled from Bolna's own record,
not retyped. `termination_reason: agent_ended_call`, `hangup_by: Agent` — the agent closed the
call itself.

> **Riya:** Thank you for calling boAt support. This is Riya. I can help you with a faulty product and book a free replacement. May I start with your ten digit mobile number?
> **Caller:** nine two zero zero zero zero zero three zero one
> **Riya:** Thanks. May I have the six digit delivery pincode?
> **Caller:** five six zero one zero two
> **Riya:** Thank you. One moment while I find your orders.
> **Riya:** Thank you, Aditi. I can see the Airdopes 141 wireless earbuds, delivered on Wednesday, 10 June 2026, and the Stone 352 Bluetooth speaker, delivered on Sunday, 2 November 2025. Which one are you calling about?
> **Caller:** stone speaker
> **Riya:** What is wrong with it?
> **Caller:** the speaker won't charge
> **Riya:** Let me check your warranty.
> **Riya:** I am sorry, the warranty on your Stone 352 ended on Sunday, 1 November 2026, so it is not covered. I can raise a—
> **Caller:** no connect me to your agent right now
> **Riya:** I'm sorry. I'll arrange for a specialist to help. Please confirm: the Stone 352 speaker is out of warranty—
> **Caller:** no no connect me to an agent right now
> **Riya:** Connecting you to the backend team now.
> **Caller:** am I getting connected? hello
> **Riya:** Goodbye, and thank you for calling.

**What this call gets right.** Both numbers were spoken as words and accepted first time. The
right order was picked out of two. The expired warranty was stated with its date and nothing was
booked. The agent ended the call itself rather than leaving the caller hanging.

**What it gets wrong, and it is worth saying plainly: no ticket was raised.** The tools actually
called were `verify_customer`, `check_warranty` and `end_call` — that is the whole list. The
agent twice began a sentence that would have led to a ticket and was cut off by an impatient
caller both times, then treated the second demand as the signal to close. The caller hung up
with an expired warranty, no ticket and no callback: nothing was recorded.

The rule has been tightened so that a demand for a person with no ticket in existence calls
`raise_ticket` first, in that same turn, before the agent says anything — and an interrupted
sentence explicitly does not count as having raised one. **Not yet retested on a voice call.**

**One thing that looks like a bug and is not.** The closing line is supposed to be the last
words of the call, but "Goodbye, and thank you for calling" follows it. That is Bolna's design,
not the prompt failing: the `end_call` tool returns `"Call is ending now. Say a brief goodbye to
the user."` and the agent is obeying the platform.

## What is not proven

Written down rather than left out — the full account is in the test log.

- Hindi is configured and **switched off**. Nobody has heard it, so it is not claimed.
- The handoff and hangup fixes are verified in chat, not on a voice call.
- The agent asks some questions twice in chat; whether it reaches the audio is unconfirmed.
- Three audible voice calls is a thin sample.

The test log records four real failures with their causes: an agent that was mute on voice for
three calls, a digit guard that rejected correct input, an escalation that recorded nothing, and
a hangup flag that was never switched on. `scripts/check_audio.py` was written after the first
of those and proves from the call recording whether the agent actually spoke.
