# Ice core spectroscopy desk

Run `python app.py` with Python 3.10 or later from a private working directory. The desk listens on 127.0.0.1 at PORT (default 8080). Keep flint.db for the next shift. Use one trusted local operator account. Anyone with local access can operate this desk.

## Read the board

GET /state shows the complete register. GET /schedule groups active reservations, waiting runs and open outages by station in time order. GET /balances gives the current cycle's quota ledger. GET /publications lists all outstanding data deposits across cycles.

Send the exact JSON fields in openapi.json with application/json, up to 8192 bytes. Use whole numbers and unique object keys. A successful POST returns the new register. A rejected request leaves it intact. Check the register after a lost reply before trying again. Run, grant and outage identifiers each remain unique within their own register forever. Accessions also stay unique. Use 1 to 24 uppercase letters, digits or hyphens starting with a letter.

## Reserve a station

Each cycle has 48 half-hour slots numbered 0 through 47. Slot 48 marks closing time. /advance moves the clock strictly forward within the cycle. Changes to the clock take effect in one jump. At a run's starting slot the booking locks. An interval includes its start and excludes its end.

Use /request for a future start in this cycle and a length of 1 to 12 slots. Every run must end by 48. Select one station and assign a weight from 1 to 9 to each participating lab. Include at least one lab.

| Station | Cooling lines | Units per slot |
|---|---:|---:|
| arc | 2 | 3 |
| echo | 1 | 2 |
| drift | 1 | 1 |

Each station accepts one run at a time. Three cooling lines serve the entire hall. Check every occupied slot. Arc can run beside either smaller station. All three together exceed capacity.

Slots 16 through 31 cost one extra unit each. For example, six arc slots from 14 cost 22 units. Multiply the total by each weight and divide by the sum of weights. Round each share down. Assign leftover units one at a time by largest fractional remainder, breaking ties by alphabetical lab name. For 22 units and weights fen 1 and vale 2, fen owes 7 and vale owes 15.

## Manage the queue

A feasible request reserves capacity and its full quota shares. Other valid requests wait without holding anything. After every change the desk considers future waiting runs in original submission order. A displaced reservation goes ahead of ordinary requests, retaining its original order among displaced runs. Skip any run that cannot fit. Each award reduces what remains for the next run. Waiting runs expire when the clock reaches their start.

Use /move to replace the station and start, /extend to increase the total length, or /share to replace all weights. Only future waiting or reserved runs can change. A waiting run keeps its rank. A reserved run must still qualify after releasing its own hold and has first claim on the replacement. To prevent late cancellation through edits, reserved runs with two or fewer slots of notice cannot change.

Use /withdraw to drop a waiting run. Use /cancel on a future reservation. With more than two slots of notice cancellation releases the full hold. Otherwise the desk charges the first slot only, splitting that slot afresh. At slot 2, cancelling an arc run starting at 4 costs 3 units.

Use /outage to close one station from the current slot or later through an exclusive end no later than 48. The interval must be positive. Reject an overlap with another open outage there or a run already underway. Return every overlapping future award there to the displaced queue without charge. /restore closes an open ticket immediately, even after the interval passes. Other tickets still apply.

## Settle the shift

Use /record once the reserved end has passed or arrived. Report 0 through the booked length in slots used. Charge the actual prefix, with a one-slot minimum for a no-show. Split the charge again. For both recorded use and late cancellations, cap each share at its original hold. Redistribute any excess one unit per pass to labs with spare holds in descending fractional remainder order, breaking ties alphabetically. For drift weights 1, 3, 3 a four-slot hold splits 0, 2, 2. Three used slots settle at 0, 2, 1 in alphabetical order. A nonzero result needs a unique archive accession via /publish. At cycle close all unpublished results become overdue. Until publication, every participating lab loses eligibility for new awards, including partners whose rounded charge was zero. /pause and /resume independently switch a lab's eligibility off and on. Both changes require the opposite current pause setting. Existing reservations stand. Pauses survive cycle close.

Each cycle fen receives 36 units, reef 30 and vale 24. Free quota equals base plus incoming carry plus net transfers less reserved and charged shares. /transfer moves 1 to 30 free units between different eligible labs for this cycle. A lab can never overdraw. At slot 48 record every remaining reservation before using /close with the current cycle number. The desk archives the ledger, starts the next cycle at 0 and carries up to 8 unused units per lab. Spend incoming carry last. Carry equals the smaller of 8 and free quota after subtracting incoming carry, floored at zero. With 11 free and 5 incoming, carry 6. Close retires all open tickets. The final supported cycle is 999999.

## Work a first shift

1. Start with a fresh database at cycle 1, slot 2. Send the POST examples in file order through /restore. D4 now holds 11 units each for fen and vale. The outage displaced A1 and restoration returned it to arc.
2. Send /withdraw through /cancel in order. B2 takes A1's place. Cancel D4 with `{"run":"D4"}`.
3. Send /record and /publish for C0. Send /advance to reach 48. Record B2 with `{"run":"B2","used":3}`.
4. Send /close. Read /publications for B2. Send /publish with `{"run":"B2","accession":"SPECTRA-28"}` to clear the restriction.
