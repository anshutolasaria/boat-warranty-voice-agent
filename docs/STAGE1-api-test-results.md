# Stage 1 - class API test results

Run 23 December 2026 against `.../v1` with the class key from the deck (page 5).
45 calls. No `503 PACK_NOT_RELEASED`: the pack is open.

| # | Tool | Expected | Got | Secs | Actual response |
|---|---|---|---|---|---|
| A1 | verify_customer | 200 verified:true, Aditi Menon, 2 orders | 200 | 0.39 | verified=True, name=Aditi Menon, orders=2 |
| A2 | verify_customer | 200 verified:false (wrong pincode) | 200 | 0.16 | verified=False |
| A3 | verify_customer | 404 CUSTOMER_NOT_FOUND | 404 | 0.18 | CUSTOMER_NOT_FOUND |
| A4 | verify_customer | 500 UPSTREAM_ERROR | 500 | 0.18 | UPSTREAM_ERROR |
| A5 | verify_customer | 200 slow, ~4.5s | 200 | 4.66 | verified=True, name=Demo Test, orders=1 |
| A6 | verify_customer | 422 BAD_REQUEST, field pincode | 422 | 0.18 | BAD_REQUEST (field: pincode) |
| A7 | verify_customer | 401 UNAUTHORIZED (wrong key) | 401 | 0.15 | UNAUTHORIZED |
| A8 | verify_customer | 401 UNAUTHORIZED (no key) | 401 | 0.16 | UNAUTHORIZED |
| A9 | verify_customer | 200 Rajesh Nair / 400053 | 200 | 0.15 | verified=True, name=Rajesh Nair, orders=1 |
| A10 | verify_customer | 200 Pooja Iyer / 110017 | 200 | 0.16 | verified=True, name=Pooja Iyer, orders=2 |
| A11 | verify_customer | 200 Imran Shaikh / 500081 | 200 | 0.15 | verified=True, name=Imran Shaikh, orders=1 |
| A12 | verify_customer | 200 Karan Bhatia / 799001 | 200 | 0.15 | verified=True, name=Karan Bhatia, orders=1 |
| B1 | get_order_status | 200 delivered | 200 | 0.15 | status=delivered, warranty_till=2027-06-09 |
| B2 | get_order_status | 200 accepts bare digits | 200 | 0.17 | status=delivered, warranty_till=2027-06-09 |
| B3 | get_order_status | 200 in_transit, due 26 Dec | 200 | 0.16 | status=in_transit, expected_delivery=2026-12-26 |
| B4 | get_order_status | 200 cancelled | 200 | 0.15 | status=cancelled |
| B5 | get_order_status | 404 ORDER_NOT_FOUND | 404 | 0.15 | ORDER_NOT_FOUND |
| B6 | get_order_status | 422 BAD_REQUEST, field order_id | 422 | 0.15 | BAD_REQUEST (field: order_id) |
| C1 | check_warranty | 200 eligible:true, in_warranty | 200 | 0.16 | eligible=True, reason=in_warranty, warranty_till=2027-06-09 |
| C2 | check_warranty | 200 eligible:false, warranty_expired | 200 | 0.18 | eligible=False, reason=warranty_expired, warranty_till=2026-11-01 |
| C3 | check_warranty | 200 eligible:false, not_covered | 200 | 0.16 | eligible=False, reason=not_covered, warranty_till=2027-09-14 |
| C4 | check_warranty | 200 eligible:false, not_covered (physical) | 200 | 0.17 | eligible=False, reason=not_covered, warranty_till=2027-09-14 |
| C5 | check_warranty | 200 eligible:false, not_delivered | 200 | 0.15 | eligible=False, reason=not_delivered |
| C6 | check_warranty | 409 REPLACEMENT_EXISTS (RPL-1731) | 409 | 0.15 | REPLACEMENT_EXISTS |
| C7 | check_warranty | 200 eligible:true (Karan, no pickup later) | 200 | 0.15 | eligible=True, reason=in_warranty, warranty_till=2027-10-04 |
| C8 | check_warranty | 422 BAD_REQUEST, field issue | 422 | 0.16 | BAD_REQUEST (field: issue) |
| C9 | check_warranty | 200 cancelled order | 200 | 0.15 | eligible=False, reason=not_delivered |
| C10 | check_warranty | 200 eligible (slow demo order) | 200 | 0.22 | eligible=True, reason=in_warranty, warranty_till=2027-06-30 |
| D1 | get_pickup_slots | 200 serviceable:true, 6 slots | 200 | 0.18 | serviceable=True, slots=6 |
| D2 | get_pickup_slots | 200 serviceable:false, no slots | 200 | 0.17 | serviceable=False, slots=0 |
| D3 | get_pickup_slots | 422 BAD_REQUEST, field pincode | 422 | 0.15 | BAD_REQUEST (field: pincode) |
| E1 | book_replacement | 409 NOT_ELIGIBLE (expired warranty) | 409 | 0.15 | NOT_ELIGIBLE |
| E2 | book_replacement | 409 SLOT_NOT_AVAILABLE (26 Dec morning) | 409 | 0.18 | SLOT_NOT_AVAILABLE |
| E3 | book_replacement | 409 PICKUP_NOT_AVAILABLE (799001) | 409 | 0.17 | PICKUP_NOT_AVAILABLE |
| E4 | book_replacement | 409 REPLACEMENT_EXISTS (RPL-1731) | 409 | 0.17 | REPLACEMENT_EXISTS |
| E5 | book_replacement | 422 BAD_REQUEST, missing slot | 422 | 0.15 | BAD_REQUEST (field: slot) |
| F1 | raise_ticket | 200 P1, with order_id | 200 | 0.17 | reason=angry_customer, created=True, ticket_id=TKT-8244, priority=P1, callback=within 4 hours |
| F2 | raise_ticket | 200 WITHOUT order_id (Bolna optional-param check) | 200 | 0.17 | reason=other, created=True, ticket_id=TKT-6685, priority=P2, callback=within 4 hours |
| F3 | raise_ticket | 200 with order_id as empty string | 200 | 0.16 | reason=other, created=True, ticket_id=TKT-9248, priority=P2, callback=within 4 hours |
| F4 | raise_ticket | ? with unsubstituted Bolna placeholder | 200 | 0.15 | reason=other, created=True, ticket_id=TKT-2750, priority=P2, callback=within 4 hours |
| F5 | raise_ticket | 422 BAD_REQUEST, field reason | 422 | 0.18 | BAD_REQUEST (field: reason) |
| F6 | raise_ticket | 200 P2 refund_request | 200 | 0.15 | reason=refund_request, created=True, ticket_id=TKT-8109, priority=P2, callback=within 4 hours |
| G1 | book_replacement | 200 created, RPL-xxxx (first booking of BOAT-482301) | 200 | 0.17 | created=True, replacement_id=RPL-6400 |
| G2 | check_warranty | does 482301 still read eligible after a booking? | 200 | 0.17 | eligible=True, reason=in_warranty, warranty_till=2027-06-09 |
| G3 | book_replacement | can BOAT-482301 be booked a SECOND time? | 200 | 0.19 | created=True, replacement_id=RPL-6400 |
