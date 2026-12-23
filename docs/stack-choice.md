# STT, LLM and TTS — what I picked and why

Agent: **Riya – boAt warranty replacement**
Agent ID: `1388689b-13a9-4771-a632-06a46517cfad`

| Layer | Choice | Why |
|---|---|---|
| **STT** | Deepgram `nova-3`, language `en`, endpointing 300 ms | Every tool call in this flow depends on hearing a **10-digit phone, a 6-digit pincode and an order ID** correctly. Digit-string accuracy is the single highest-risk item, and nova-3 is Deepgram's most accurate streaming model. It is also Bolna's recommended default, so it is the best-tested path on this platform. I loaded `keywords` with `boAt, Airdopes, Rockerz, Stone, Wave Call, pincode, BOAT` to bias the product names. |
| **LLM** | OpenAI `gpt-5.4-mini`, temperature 1, max_tokens 300 | The hard requirement is **reliable, ordered tool calling** — four tools in a fixed sequence, and one of them must not fire without a clear yes. gpt-5.4-mini is Bolna's recommended default for voice: strong function calling at a fraction of the latency of a full-size model. `max_tokens 300` caps how long any single turn can run, which keeps replies short. Temperature must be 1 on GPT-5 models. |
| **TTS** | Azure `neural`, voice **Ananya** (`en-IN-AnanyaNeural`) | A genuine Indian-English female voice. Azure Neural is low-latency and very stable. The decisive factor: the same persona exists as `hi-IN-AnanyaNeural`, so when the caller switches to Hindi the voice does not change identity mid-call. |

## Cost per minute

**$0.06 per minute**, shown by Bolna on the agent page as "Cost per min: $0.06 · Standard rate"
(source: Bolna dashboard, agent page, read 23 December 2026). That is the bundled rate across
STT + LLM + TTS + telephony at the configured stack.

At the account balance of $5.00 that is **≈ 83 minutes**, which Bolna also displays. Test calls
must be budgeted against it so the grader has minutes left.

## Honest limitations

- **Hindi is not automatic.** The transcriber is set to `language: "en"`. Deepgram nova-3 on `en`
  will transcribe Indian-accented English well, but it will not reliably transcribe a caller who
  switches fully to Hindi. The prompt tells Riya to switch, and the Azure voice can speak Hindi,
  but the *listening* side stays English-first. Making this truly bilingual needs either
  `multilingual_config` or an Indian-first STT (Sarvam `saaras:v4`, Soniox), and that is a change
  I would want to test on real calls before claiming it works.
- **Sarvam TTS was my first choice** (`bulbul:v4-flash`, built for Indian languages). Bolna
  rejected every voice name I had for it — `Provided voice: Anushka is not available for the
  provider: sarvam` — and its voice-list endpoint ignores the `provider` parameter, so I could
  not discover a valid one from the API. Azure `en-IN` was confirmed available and I took it
  rather than guess. Worth revisiting via the dashboard voice picker if there is time.


---

## Hindi (added 23 December 2026)

The agent runs two language legs through Bolna's `multilingual_config`. English stays on
`nova-3`, which is the lowest-latency model but English-only; Hindi uses `nova-2`, which is the
model that carries the other languages. Both legs speak as Ananya — `en-IN-AnanyaNeural` and
`hi-IN-AnanyaNeural` — so the persona survives the switch, which is why Azure was worth keeping
over a provider with a better Hindi voice but no matching English one.

**Latency caveat:** `nova-2` is slower than `nova-3`. Report the two legs' latency separately
rather than pooling them, or the Hindi calls will quietly inflate the English median.

**Not verified:** nobody has heard the Hindi audio. See the test log.
