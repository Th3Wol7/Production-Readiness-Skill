# Community kiln desk

Run python app.py from a private working directory. The desk listens on 127.0.0.1 at PORT (default 8080) and creates kiln.db there on first use. Keep app.py beside openapi.json. Only trusted local operators should have access. This is a shared ledger with no sign-in.

## Daily work

Use the literal paths in openapi.json. Send UTF-8 application/json objects up to 16384 bytes with exactly the listed fields and unique keys. Codes are case-sensitive, start with an ASCII letter and use up to 24 ASCII letters, digits or hyphens. Use whole JSON integers. Each POST needs a new global ref. A 200 receipt gives ref, period and action. Repeat the identical request with the same ref to retrieve the original receipt, even after close. A different action or changed fields with that ref fail. A 400 error changes nothing and leaves a new ref available.

Enroll each studio once. Schedule one firing per kiln code. Neither kiln nor ticket codes can be reused, even after cancellation. All codes are unique within their own register. Each kiln has 1 to 200 tile spaces and two prices in cents per tile. Set bulk between 1 and base inclusive, and base up to 10000. Tariff changes are allowed until firing.

Reserve 1 to 200 spaces per ticket for one studio in an unfired kiln. Reservations together cannot exceed capacity. Each ticket locks both rates at reservation. The first five tiles on that ticket cost base each and any additional tiles cost bulk each. Resize replaces quantity using the locked rates. Move transfers the whole reservation to a different unfired kiln, taking its current rates. Cancel releases every space and keeps the cancelled quote on file. Only reserved tickets permit these changes. Fire a nonempty kiln once to invoice every reservation at its quote. Fired loads stay on the register with their occupied spaces and zero bookable spaces.

## Cash drawer

Deposit cash as studio credit. Refund unused credit as cash. Both require positive cents. Settle 1 to 30 distinct fired tickets from one studio in the submitted order. Each must have a balance before the transaction. Enter nonnegative cash and credit with a positive combined amount no greater than the combined balances. Use available studio credit first, then cash, filling each ticket before the next. Later tickets may receive nothing. Credit cannot exceed the studio wallet. Each money input is limited to 100000000 cents. For example, on balances 600 and 400 a payment of 300 credit and 500 cash pays off the first with 300 of each and leaves 200 due on the second.

Reverse one active deposit, refund or settlement by entry ref in its original posting period. This undoes its exact allocations, cash and credit once. Reversing a deposit requires sufficient unused credit. Reversal itself is final. Close the current numbered period to seal its postings and start the next. Enter the current period from 1 to 100000000. Open reservations, outstanding invoices and credit carry forward. Close does not fire kilns or require clearance. New activity belongs to the new period.

## Balancing and practice

GET /state gives all registers including the accepted requests, allocations and period numbers. GET /loads shows each kiln's occupied and bookable spaces, live reserved quotes and fired charges. GET /accounts gives each studio's wallet, billed, paid and due cents plus individual invoice balances. GET /journal totals signed cash, wallet changes, billed and paid by period, including offsets for reversals. Across periods total cash equals total paid plus remaining wallets. Total billed equals fired charges and also paid plus due.

On a fresh desk Ash has 400 credit and two invoices F1 and F2 for 600 and 400. Clay has a paid invoice F3. Oak starts at 200 and 150 cents. Elm has room for R2. Try the POST examples in document order, P10 through P22. Enroll Fern and schedule Pine. Reserve R8 before raising Oak rates, resize R1 to seven for 1300, move R2 and cancel R3. Fire Oak for 2100. Deposit 500, settle Ash's first two invoices, reverse Clay's P3 payment and refund Ash 200. Close period 2. In period 3 Ash should have 400 credit and 2300 due. Clay again owes the whole F3 invoice.
