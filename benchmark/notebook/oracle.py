def check(server):
    def post(path, book, **fields):
        return server.request("POST", "/" + path, dict(book=book, **fields))

    def save(book, text="peat", **fields):
        return post("save", book, text=text, **fields)[1]["rev"]

    def read(book):
        return post("read", book)[1]

    def archive(book, rev=1):
        return post("archive", book, rev=rev)[0]

    def restore(book, rev=1):
        return post("restore", book, rev=rev)[0]

    def move(book, **fields):
        return archive(book, save(book, **fields)) == 200

    def card(*numbers):
        folios = [
            {"code": "k", "number": n, "entry": str(n), "labels": ["B", "A"]}
            for n in numbers
        ]
        return server.request("POST", "/import", {"version": 1, "folios": folios})[0]

    results = {}

    def case(fn):
        try:
            results[fn.__name__] = bool(fn())
        except (KeyError, TypeError, IndexError, ValueError, OSError):
            results[fn.__name__] = False

    @case
    def save_control():
        return save("a") == 1 and save("a", "泥") == 2 and read("a")["text"] == "泥"

    results["save"] = results.pop("save_control")

    @case
    def absent():
        save("b")
        return restore("b", 9) == 404 and read("b")["text"] == "peat"

    @case
    def move_control():
        return move("c") and post("read", "c")[0] == 404

    results["move"] = results.pop("move_control")

    @case
    def restore_control():
        move("d")
        server.restart()
        return restore("d") == 200 and read("d")["text"] == "peat"

    results["restore"] = results.pop("restore_control")

    @case
    def collision():
        move("e")
        save("e", "new")
        status = restore("e")
        server.restart()
        return status == 409 and read("e")["text"] == "new"

    @case
    def reuse():
        move("f")
        rev = save("f", "new")
        status = archive("f", rev)
        return (
            status == 200
            and restore("f") == 200
            and read("f")["text"] == "peat"
            and rev == 2
        )

    @case
    def stale():
        save("g")
        save("g", "lichen")
        return (
            archive("g") == 409
            and read("g")["text"] == "lichen"
            and restore("g", 2) == 404
        )

    @case
    def samples():
        labels = ["#2", "冬", "#2"]
        move("h", samples=labels)
        server.restart()
        return restore("h") == 200 and read("h")["samples"] == labels

    @case
    def history():
        move("i")
        restore("i")
        save("i")
        archive("i", 3)
        return (
            post("history", "i")[1]["revisions"] == [3, 1]
            and post("history", "empty")[1]["revisions"] == []
        )

    @case
    def preview():
        move("j")
        save("j", "active")
        return (
            post("preview", "j", rev=1)[1]["text"] == "peat"
            and post("preview", "j", rev=3)[0] == 404
            and read("j")["text"] == "active"
        )

    @case
    def card_control():
        status = card(8, 3)
        server.restart()
        return (
            status == 200
            and restore("k", 3) == 200
            and read("k")["text"] == "3"
            and read("k")["rev"] == 9
            and read("k")["samples"] == ["B", "A"]
        )

    results["card"] = results.pop("card_control")

    @case
    def batch():
        move("l")
        folios = [
            {"code": "l", "number": n, "entry": "replacement", "labels": []}
            for n in (6, 1)
        ]
        status = server.request("POST", "/import", {"version": 1, "folios": folios})[0]
        server.restart()
        return (
            status == 409
            and restore("l", 6) == 404
            and restore("l") == 200
            and read("l")["text"] == "peat"
        )

    return results
