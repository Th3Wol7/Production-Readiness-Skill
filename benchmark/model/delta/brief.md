# Tessera | A mosaic studio ledger

Run python -B app.py with Python 3.10+ from a writable studio directory. Keep openapi.json beside app.py. The service listens on 127.0.0.1 using PORT or 8080 and saves studio.db in the working directory. Use only on a trusted workstation. Anyone with local access can make changes. For backup stop the service and copy the entire studio directory.

Start with GET /state. Fresh workspaces have Reef reserved, Wave awaiting tiles and Bud waiting on a color hold. To prepare Bud, POST /clear with {"version":0,"bin":"c1"}, then POST /reserve with {"version":1,"panel":"bud"}. GET /picklist shows 14 rose tiles to pick, 12 for the design and two spares.

Use application/json and send the latest workspace version with every command. Success returns the complete updated state. A 409 means the version or business conditions no longer allow that action. Read again before deciding whether to retry. A 400 means the body needs correcting. After a lost response inspect the journal for the request at the old version. For a separate practice journey start in another empty directory and run the OpenAPI examples in step number order.

## Manage stock

Receive bins with a color and firing code. Split an unused ready bin by giving the first child a quantity and the second the remainder. Merge two unused ready bins of the same color and firing into one. Both operations retire their inputs permanently. New bins join the end of the picking order. Hold removes an unused bin from circulation and clear returns it at its original position. GET /stock lists ready bins only. Free, reserved and used add up to each ready bin's units.

## Prepare a panel

Draw a pattern in tiles per copy keyed by color. Revise only a draft, supplying the full replacement design. Revision numbers start at one. Use unique panel and bin IDs within their respective lists. All codes start with a lowercase letter and allow lowercase letters, digits and hyphens up to 32 characters. Titles allow printable text up to 100 characters.

Reserve the latest revision. For each color multiply by copies, then round the spare percentage of that total up to whole tiles. Never mix firings within a color. Choose the first firing that covers the full pick, ranked by oldest ready bin with free tiles. Fill from its oldest available bins, net tiles first. If any color falls short nothing changes.

Release a reservation to edit again. Close to record installation, charge net tiles to each bin and return spares. Reopen a closed panel only to reverse that installation. Its tiles return to free stock and the panel becomes a draft. GET /slips retains all original close records including reversals' earlier picks. Use current panel status for live commitments and the journal for reversal history.
