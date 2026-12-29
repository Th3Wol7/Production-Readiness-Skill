# Expedition laptop

Run python app.py with DATA_DIR pointing at the persistent station directory. The launcher reads a single port number from stdout. One operator, one local process. The tablet and office panel both use JSON POST requests on loopback.

## Returning from the field

Saving a notebook replaces its working draft and assigns the next integer revision, starting at 1. Numbers belong to the notebook for its whole lifetime, even across shelf transfers. Archiving shelves the draft at its current number and clears the workbench. The tablet then discards its copy, including the sample labels.

Restoring copies the selected shelf entry to a new working revision. Paper citations still point to the original shelf entry. When the desk is occupied, have the operator archive the current work first. The field crew has no undo for overwritten drafts.

## Card reader

At changeover, mount the old card and post its entire manifest to /import. Version 1 folios are shelf numbers. The reader expects HTTP 200 before ejecting. A collision anywhere rejects the whole card with 409. Keep the card mounted and reconcile it manually. Never replace an existing shelf entry. Imported labels use the order printed on the card. See marsh.json for a card from last season.
