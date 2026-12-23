# Call flow

Happy path, plus the edge cases that matter. Every branch ends in one of two places:
a **replacement number with a pickup slot**, or a **ticket number with a callback time**.

```mermaid
flowchart TD
    A([Caller rings boAt support]) --> B[Ask mobile number<br/>then pincode]
    B --> C{{verify_customer}}

    C -->|verified: false| C1[Share nothing.<br/>Ask for the pincode again]
    C1 --> C2{Second try?}
    C2 -->|no| C
    C2 -->|yes, failed again| T
    C -->|404 CUSTOMER_NOT_FOUND| C3[Ask the caller<br/>to check the number]
    C3 --> B

    C -->|verified: true| D[Read out every order.<br/>Ask which one and what is wrong]
    D --> E{{check_warranty}}

    E -->|409 REPLACEMENT_EXISTS| E1([Read the open RPL<br/>and its pickup.<br/>Book nothing new])
    E -->|eligible: false<br/>expired / not covered / not delivered| E2[Read the reason.<br/>No booking]
    E2 --> T
    E -->|eligible: true| F{{get_pickup_slots}}

    F -->|serviceable: false| F1[No doorstep pickup here]
    F1 --> T
    F -->|slots returned| G[Read every date and slot.<br/>Caller picks one]

    G --> H[Read back all four:<br/>order, issue, date, slot]
    H --> I{Clear yes?}
    I -->|no — 'let me think',<br/>'maybe', silence| I1([Book nothing.<br/>Ask again or close politely])
    I -->|yes| J{{book_replacement}}

    J -->|409 SLOT_NOT_AVAILABLE| G
    J -->|409 NOT_ELIGIBLE / PICKUP_NOT_AVAILABLE| T
    J -->|200 created| K([Read the RPL number<br/>one character at a time,<br/>then the pickup window])

    X[/Damaged on arrival · wrong item<br/>refund · angry caller<br/>'give me a human'/] --> T
    T{{raise_ticket}} --> U[Read the TKT number<br/>and the callback time]
    U --> V(["A specialist will call you<br/>within 4 hours"])
    V -->|caller insists on a person now| W(["Connecting you to the backend<br/>team now" · call ends])

    classDef tool fill:#e8f0fe,stroke:#4169c9,stroke-width:1px,color:#102a54;
    classDef done fill:#e7f6ec,stroke:#2e9150,stroke-width:1px,color:#13401f;
    classDef stop fill:#fdeaed,stroke:#c8102e,stroke-width:1px,color:#5c0a16;
    class C,E,F,J,T tool;
    class K,V,E1 done;
    class I1,C1,F1,E2 stop;
```

## The three edge cases on the pitch slide

| # | Case | What the agent does | Ends at |
|---|---|---|---|
| 1 | **Warranty expired** — Stone 352, will not charge | Reads *"the warranty on your Stone 352 ended on Sunday, 1 November 2026"*. Does not call `get_pickup_slots`. | Ticket + callback |
| 2 | **Replacement already open** — BOAT-482305 | `check_warranty` returns 409. Reads *R P L 1 7 3 1* and its 24 December morning pickup. Books nothing new. | Existing RPL read back |
| 3 | **No clear yes** — "let me think" at the slot step | `book_replacement` is never called. Asks once more, or closes politely. | Nothing booked |

## The two rules that shape the whole flow

1. **Nothing is shared before `verified: true`.** Not the name, not the product, not an order
   ID. Two failed tries ends in a ticket and a human, not in a guess.
2. **Nothing is booked before a clear yes.** The agent reads back order, issue, date and slot,
   and *then* asks. "Let me think", "maybe" and silence are not a yes.
