# Submission

| field | value |
|---|---|
| Name | Anshu Tolasaria |
| Section | A |
| Use case | Inbound warranty replacement support for boAt — verify the caller, check warranty, book a free pickup, raise a ticket, hand off |
| Agent ID | `1388689b-13a9-4771-a632-06a46517cfad` |
| Call link | https://anshutolasaria.github.io/boat-warranty-voice-agent/ |
| Deck | https://github.com/anshutolasaria/boat-warranty-voice-agent/blob/main/deck/boat-warranty-voice-agent.pptx |
| Repo | https://github.com/anshutolasaria/boat-warranty-voice-agent |
| API key | I will paste this |

Open every link in a private window before submitting. The call link is a public page with a
widget key locked to this domain; the deck and repo are public.

---

# Honest self-assessment

Scored against the rubric with the evidence behind each number, and the gaps stated rather than
smoothed over.

## Working agent — 22 / 25

A full call runs end to end on voice (`eef55c1b`, 196 s): spoken digits accepted first time,
customer verified, the right order picked out of two, warranty checked, slots offered,
confirmation read back, booking made only after a clear yes, replacement number read one
character at a time, and **the agent ended the call itself** (`hangup_by: Agent`).

*Lost marks:* the agent was mute on its first three voice calls. The synthesizer carried four
hand-written settings that differ from Bolna's own Azure defaults — `stream`, `buffer_size`,
`audio_format` and a locale of `en` instead of `en-IN` — and only the welcome message was ever
audible. That it shipped that way is a real defect, not a near miss, even though it is now
fixed and proven from the call recordings.

## Tool calls — 19 / 20

All six tools are configured and six of them have fired with correct parameters pulled from
Bolna's execution log, never retyped. Order is enforced by the prompt and holds under test:
verify → warranty → slots → book. All five `raise_ticket` reason codes are proven from separate
chat executions. `book_replacement` fired exactly 4 times across 29 chat sessions — no stray
bookings. The consent gate held on voice against a garbled "yes twenty second name ninety
eight", which created nothing.

*Lost marks:* the one voice handoff did not raise a ticket. The agent offered the ticket as a
yes-or-no question, the caller declined, and nothing was recorded. The prompt is fixed; the fix
has not been retested on a voice call.

## Conversation quality — 13 / 15

Two sentences at a time, one question per turn, numbers read character by character, the five
internal reason codes never read aloud. Seven behaviour bugs were found and fixed before
submission, the worst being the agent booking before any yes. Spoken digits in word form are
converted silently rather than queried.

*Lost marks:* a transcription artefact appeared mid-call ("Sorry, I couldn't confirm that"
after a garbled reply) — the right behaviour, but the caller had to repeat themselves. Hindi is
configured and **switched off**: it was never heard by anyone, so it is not claimed.

## Latency and reliability — 9 / 10

**Median 595 ms, worst 6.4 s**, from 19 turns across the 3 voice calls that produced audio.
Measured as `llm_start_to_asr_end_ms + llm_duration_ms + agent_speech_to_tts_first_audio_ms`
from `/executions/{id}/debug`. Chat executions are excluded — they have no audio stage. Exactly
six turns exceed 2 s and there are exactly six sandbox API calls in those calls, so the worst
case is the class API, not the agent.

*Lost marks:* three voice calls, not ten. The sample is small and honest rather than padded.

## Pitch — 17 / 20

Ten slides in the required order, every figure either sourced or marked an estimate with its
arithmetic shown. The business case gives ₹20.10 saved per call and ~₹61 lakh a year, and then
states where it breaks: break-even is ₹5.28/min, and Indian voice BPO is quoted from ₹4, so at
the bottom of that range a human is cheaper and the case rests on overnight coverage instead.
No boAt logo; mock-data disclaimer on the title slide and every footer.

*Lost marks:* the call-volume figure (~85,000/month) is an assumed 3% contact rate on 34M units,
not a sourced number, and it is the figure the whole saving rests on. The deck says so.

## Proof, risks, pilot — 9 / 10

`docs/test-log.md` records every test with its execution id, including four failures written up
in full with their causes — a mute agent, a digit guard that rejected correct input, a handoff
that recorded nothing, and a hangup flag that was never switched on. `scripts/check_audio.py`
proves from the call recording whether the agent actually spoke. Risks and a four-week pilot
are on the deck.

*Lost marks:* no demo recording exists. The live call link stands in for it.

## Total — 89 / 100

**The honest summary:** the agent works, the tool discipline is sound, and the evidence is real
and checkable. The weakest part is the thinness of the voice testing — three audible calls —
and the fact that several faults reached a live call because everything before that was tested
in chat, which exercises the language model and the tools but never the voice.
