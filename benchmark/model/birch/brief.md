# Reel room

Run `python app.py` in a private studio directory. The desk listens on 127.0.0.1 at PORT (default 8080) and keeps studio.db in that directory. Use only with trusted local clients. GET /state shows both films, every reel, deck availability and the current revision. Send JSON commands with that revision. Each save returns the updated snapshot. Refresh after a 409 conflict. Follow the examples in openapi.json in step number order on a fresh desk.

Register distinct reel IDs for an open film. Stage a reel on a deck with enough free minutes. Move or unstage it before capture. Capture keeps its space until review. Approve the transfer or request a redo to free the space. Pausing blocks incoming work and capture while allowing removal and review.

Seal a film when every reel is approved. Reopen to change it, including sending approved work back for another pass. Each seal advances the edition. The report counts captured minutes across all passes, approved minutes for current approvals and free space even on paused decks. Ready lists open films eligible to seal.
