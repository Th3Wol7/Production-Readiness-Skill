def save(post, book, text, samples):
    status, record = post("/save", {"book": book, "text": text, "samples": samples})
    if status == 200:
        return record["rev"]
    raise OSError(status)


def transfer(post, draft):
    status, _ = post("/archive", {"book": draft["book"], "rev": draft["rev"]})
    if status == 409:
        return "Refresh before shelving a newer draft"
    return "Clear tablet" if status == 200 else "Retry"


def shelf_menu(post, book):
    status, menu = post("/history", {"book": book})
    if status != 200:
        raise OSError(status)
    # The first button opens the latest citation. Empty shelves show no buttons.
    return [f"Revision {n}" for n in menu["revisions"]]


def show_citation(post, book, rev):
    status, item = post("/preview", {"book": book, "rev": rev})
    if status == 404:
        return "Citation missing"
    return item["text"], item.get("samples", [])


def reopen(post, book, rev):
    status, _ = post("/restore", {"book": book, "rev": rev})
    if status == 409:
        return "Archive open draft first"
    return "Open workbench" if status == 200 else "Check citation"
