# boAt warranty replacement — inbound voice agent

An inbound support agent built on [Bolna](https://platform.bolna.ai). She verifies the caller,
checks the warranty, and books a free replacement pickup — in one call.

Mesa School · Voice AI final build · Wednesday 23 December 2026.

> **Case study with mock data.** Built against a mock API with mock customer records for a
> school assignment. Not affiliated with, endorsed by, or representing boAt. No real orders,
> customers or warranties are involved.

---

## Languages

English and Hindi. Bolna switches between them itself when the caller speaks sustained Hindi; the Hindi leg has its own voice, transcriber and prompt (`docs/system-prompt-hi.md`). The Hindi audio has not been heard by anyone yet — see [the test log](docs/test-log.md#hindi--added-23-december-2026).

## Try it

**[→ Call the agent](https://anshutolasaria.github.io/boat-warranty-voice-agent/)**

Allow the microphone, then use a test identity:

| | |
|---|---|
| Mobile | `9200000301` |
| Pincode | `560102` |
| Say | "My Airdopes have no sound." |
| Then | Pick 24 December, morning, and say yes. |

**Agent ID:** `1388689b-13a9-4771-a632-06a46517cfad`

---

## What is in here

| Path | What it is |
|---|---|
| [`docs/system-prompt.md`](docs/system-prompt.md) | The full system prompt the live agent runs |
| [`tools/`](tools/) | The six tool JSONs, one file each, plus `all_tools.json` |
| [`docs/agent-config.sanitised.json`](docs/agent-config.sanitised.json) | The live agent config, fetched back from the API, secrets masked |
| [`docs/call-flow.md`](docs/call-flow.md) | Call flow: happy path and the edge cases |
| [`docs/test-log.md`](docs/test-log.md) | Test log — every test, with `NOT RUN` where a test has not been run |
| [`docs/STAGE1-api-test-results.md`](docs/STAGE1-api-test-results.md) | All 45 class-API calls, expected vs actual |
| [`docs/stack-choice.md`](docs/stack-choice.md) | Why this STT, LLM and TTS, and the cost per minute |
| [`docs/index.html`](docs/index.html) | The demo page served by GitHub Pages |
| [`scripts/`](scripts/) | Build, verify and test scripts |

## The six tools

| Tool | Method and path | When it runs |
|---|---|---|
| `verify_customer` | `GET /d2c/customers` | First, once phone and pincode are given |
| `get_order_status` | `GET /d2c/orders` | Caller asks where an order is |
| `check_warranty` | `GET /d2c/warranty` | Caller has named the order and the fault |
| `get_pickup_slots` | `GET /d2c/pickup-slots` | Only after `eligible: true` |
| `book_replacement` | `POST /d2c/replacements` | Only after a clear yes to a date and slot |
| `raise_ticket` | `POST /d2c/tickets` | Before any human transfer, or when stuck |

Bolna's built-in **Transfer Call** is configured on the agent but is deliberately never
invoked. The handoff ends in a callback promise instead, and a caller who insists on a person
is told the backend team is being connected and the call ends. See
[the handoff note](docs/test-log.md#handoff-callback-instead-of-transfer).

## The stack

| Layer | Choice |
|---|---|
| STT | Deepgram `nova-3` (en), 300 ms endpointing |
| LLM | OpenAI `gpt-5.4-mini`, temperature 1 |
| TTS | Azure `neural` — `en-IN-AnanyaNeural` |
| Cost | $0.06 per minute (Bolna dashboard, 23 Dec 2026) |

Reasoning and known limits are in [`docs/stack-choice.md`](docs/stack-choice.md).

---

## API keys

**No key is committed to this repository.**

- The six tool JSONs in [`tools/`](tools/) carry `"api_token": "Bearer YOUR_CLASS_API_KEY"`.
  The live agent has the real class key; these copies do not. Substitute your own to run them.
- The Bolna account key (`bn-…`) is never in this repo, the deck, or any screenshot.
- The widget public key (`pk_…`) in `docs/index.html` is *meant* for page HTML. It can only
  start web calls, only from `anshutolasaria.github.io`, and only within its rate limits.

Local setup, if you want to run the scripts:

```
cp .env.example .env     # then fill in your own values
python -I scripts/test_class_api.py     # exercise the class API
python -I scripts/build_tools.py        # regenerate tools/
python -I scripts/create_agent.py       # create the agent
python -I scripts/verify_agent.py       # fetch it back and check it
```

`.env` is gitignored.
