# Enamel exchange

One trusted dispatcher coordinates ceramic enamel firing for three shops. Run `python app.py` with openapi.json beside it and a private working directory for exchange.sqlite. Connect locally to 127.0.0.1 on PORT (default 8000) with a JSON HTTP client. All local operators have full access. Stop the process before copying a backup.

Read GET /state for the shared board and GET /statement?client=E for one shop's lots, journal, balance, held and available cents. Replace E with N or W. These views update at commit. Client IDs identify accounts, not logins.

Use the POST examples in openapi.json in file order on a fresh board. Every command takes a unique operator token. Retry exactly after a lost reply to recover the original receipt. A changed command needs a new token. Revisions in receipts are keyed by client/lot. Use each lot's latest rev for edits. Invalid input returns 400 and business conflicts return 409. Failed requests change nothing. Send application/json with Content-Length up to 16384 bytes. IDs use 1 to 32 ASCII letters, digits, underscores or hyphens.

* Fund adds prepaid cents. Book creates a permanent shop-local lot ID and holds 200 cents per matte unit or 350 per gloss unit. Available credit cannot go below zero.
* A holds 12 units per shift and B holds 8. Each kiln shift takes one finish. Every lot occupies the common 16-unit cooling rail in its shift and the next. Shifts 1 through 999 are planning indices. Move changes a booked lot's slot. Drop permanently cancels a booked lot and frees its hold and capacity.
* Seal approves a booked lot. Unseal returns it to booking. Fire requires the entire live load of one kiln shift, all sealed, each listed once, and a never-used batch ID. This closes the slot even if some space remains.
* Post bills a fired lot for its good units, including zero, and releases its full hold. Paid loads still count toward historic capacity. Reverse refunds that posting and reinstates the full hold. To correct an entire firing, reverse every paid member first, then annul with the complete current manifest. The lots return to sealed and the batch ID stays retired.
