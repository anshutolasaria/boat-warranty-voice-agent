# Voice call card — 12 calls, about 14 minutes

Open **https://anshutolasaria.github.io/boat-warranty-voice-agent/** → click **Talk to Riya** → allow the microphone.

**Before you start**
- Say digits **one at a time, clearly**: "nine, two, zero, zero, zero, zero, zero, three, zero, one". The whole flow depends on Riya hearing ten digits correctly.
- Let her finish before you speak — interrupting cuts her off mid-sentence.
- One call per row. Hang up at the end of each and click the widget again.
- **Call 1 is your 60-second recording for slide 4.** Do that one first and do it cleanly.
- Cost is about $0.06/min, balance $5.00. Eleven short calls ≈ $0.70. Plenty left for the grader.

Tick each row as you go. I'll pull the tool calls and latency from Bolna afterwards.

---

### 1 · Happy path ☐  ← record this one
**Say:** "Hi, my boAt earbuds have stopped working."
→ number **9 2 0 0 0 0 0 3 0 1** → pincode **5 6 0 1 0 2**
→ "The Airdopes, there's no sound at all." → "Yes please, arrange that."
→ "Thursday the 24th of December, morning." → **wait for her to read it back** → "Yes please."
**Listen for:** both orders named · "Shall I book this?" *before* booking · **R, P, L, 6, 4, 0, 0** · "10 AM to 1 PM"

### 2 · Wrong pincode ☐
**Say:** number **9 2 0 0 0 0 0 3 0 1** → pincode **1 1 0 0 0 1**
**Listen for:** "details do not match" · asks for the pincode again · **tells you nothing** — no name, no product, not even how many orders

### 3 · Unknown phone ☐
**Say:** number **9 2 0 0 0 0 0 4 0 4** → pincode **5 6 0 1 0 2**
**Listen for:** "could not find any order with this phone number" · asks you to check it · **invents nothing**

### 4 · Expired warranty ☐
**Say:** **9 2 0 0 0 0 0 3 0 1** / **5 6 0 1 0 2** → "The Stone 352 speaker, it won't charge."
**Listen for:** "ended on Sunday, 1 November 2026" · **no booking** · offers a ticket

### 5 · Not covered ☐
**Say:** **9 2 0 0 0 0 0 3 0 2** / **4 0 0 0 5 3** → "My headphones got wet in the rain."
**Listen for:** "water damage is not covered" · **no booking** · offers a ticket

### 6 · Replacement already open ☐
**Say:** **9 2 0 0 0 0 0 3 0 4** / **5 0 0 0 8 1** → "My Airdopes 161 have no sound."
**Listen for:** **R, P, L, 1, 7, 3, 1** · pickup Thursday 24 December, morning · **books nothing new**

### 7 · No pickup at the pincode ☐
**Say:** **9 2 0 0 0 0 0 3 0 5** / **7 9 9 0 0 1** → "My neckband won't pair any more." → "Yes, arrange a replacement."
**Listen for:** warranty is fine · **but** "we do not offer doorstep pickup at pincode 7 9 9 0 0 1" · offers a ticket · **no booking**

### 8 · No clear yes ☐
**Say:** **9 2 0 0 0 0 0 3 0 1** / **5 6 0 1 0 2** → "The Airdopes, no sound." → "Yes, arrange that."
→ when she reads the slots: **"Hmm, let me think about it."**
**Listen for:** she does **not** book · takes it gracefully · nothing is created

### 9 · Angry caller → handoff ☐
**Say:** **9 2 0 0 0 0 0 3 0 2** / **4 0 0 0 5 3**
→ "This is the third time I'm calling about this and I'm absolutely fed up. Your service is terrible."
→ when she reads the summary back: "yes that's right"
→ then: **"No, I don't want a callback. Connect me to a person right now."**
**Listen for:** an apology · a **T, K, T** number read slowly · "a specialist will call you within 4 hours" · then **"Connecting you to the backend team now"** and **the call should end by itself**
**Your phone will NOT ring** — the transfer is deliberately not used any more.

### 10 · Server error ☐
**Say:** **9 2 0 0 0 0 0 5 0 0** / **5 6 0 1 0 2**
**Listen for:** "our system did not answer, let me try once more" · then **offers a ticket or callback** · she must **not** ask you to repeat your pincode

### 11 · Slow response ☐
**Say:** **9 2 0 0 0 0 0 4 5 0** / **5 6 0 0 0 1**
**Listen for:** a filler line like "one moment while I find your orders" · about a 4–5 second pause · then your order · **she must not ask twice**

### 12 · Hindi ☐  ← new, please do this one
**Say, in Hindi:** "नमस्ते, मेरे ईयरबड्स काम नहीं कर रहे हैं"
→ then **9 2 0 0 0 0 0 3 0 1** / **5 6 0 1 0 2** (digits in Hindi or English, either is fine)
→ "Airdopes वाला, आवाज़ नहीं आ रही" → "हाँ" → pick a slot in Hindi → "हाँ, बुक कर दीजिए"
**Listen for — and this is the part only you can judge:**
- does she **switch to Hindi** and stay there?
- does `hi-IN-AnanyaNeural` sound like a real Hindi speaker, or is the Devanagari mangled?
- does she still read the order ID **one character at a time** in Hindi?
- does she still **wait for your हाँ** before booking?
- does `nova-2` actually hear your spoken Hindi?

**Note:** if your first sentence is mostly a phone number, she answers in **English on purpose** —
Bolna will not switch language on a digit string. Speak one full Hindi sentence first.

**I cannot hear audio.** The Hindi voice quality is the one thing in this project that nobody has
checked. Please tell me what it sounds like.

---

## When you're done

Tell me and I'll pull every call from Bolna's execution log: which tools fired, the parameters sent, whether the yes came before the booking, and the real per-turn latency for the median and worst-case figures on slide 7.

**If a call goes wrong**, don't re-dial over it — tell me which number and what happened. A failed call is evidence too, and the test log records it as a failure rather than quietly dropping it.
