import re


def get(row, *names):
    if isinstance(row, dict):
        for key in names:
            if key in row:
                return row[key]


def index(data, key, *wrappers):
    rows = get(data, *wrappers)
    if isinstance(rows, (dict, list)):
        data = rows
    if isinstance(data, dict):
        return data
    if isinstance(data, list):
        return {str(get(row, key, "id", "code", "name")): row for row in data
                if get(row, key, "id", "code", "name") is not None}
    return {}


def integer(x, low, high):
    return type(x) is int and low <= x <= high


def observed(rule, expected, value):
    if expected is not None and value is not None:
        yield rule, expected, value


RULES = {
    "atomic": "A rejected request leaves it intact.",
    "clock": "/advance moves the clock strictly forward within the cycle.",
    "valid": "Send the exact JSON fields in openapi.json",
    "reserve": "A feasible request reserves capacity and its full quota shares.",
    "split": "Assign leftover units one at a time by largest fractional remainder",
    "charge": "For both recorded use and late cancellations, cap each share at its original hold.",
    "capacity": "Three cooling lines serve the entire hall.",
    "queue": "A displaced reservation goes ahead of ordinary requests",
    "expired": "Waiting runs expire when the clock reaches their start.",
    "edit": "Only future waiting or reserved runs can change.",
    "cancel": "Use /cancel on a future reservation.",
    "outage": "Reject an overlap with another open outage there or a run already underway.",
    "record": "Use /record once the reserved end has passed or arrived.",
    "publish": "A nonzero result needs a unique archive accession via /publish.",
    "pause": "Both changes require the opposite current pause setting.",
    "transfer": "/transfer moves 1 to 30 free units between different eligible labs for this cycle.",
    "quota": "Free quota equals base plus incoming carry plus net transfers less reserved and charged shares.",
    "close": "At slot 48 record every remaining reservation before using /close with the current cycle number.",
    "carry": "Carry equals the smaller of 8 and free quota after subtracting incoming carry, floored at zero.",
    "schedule": "GET /schedule groups active reservations, waiting runs and open outages by station in time order.",
    "public": "GET /publications lists all outstanding data deposits across cycles.",
}
REPORTS = ["/balances", "/schedule", "/publications"]
BASE = dict(fen=36, reef=30, vale=24)
PRICE = dict(arc=3, echo=2, drift=1)


def act(route, **body):
    return "/" + route, body


def book(run, start, length=4, station="drift", **weights):
    return act("request", run=run, start=start, length=length, station=station, weights=weights or {"fen": 1})


def advance(slot):
    return act("advance", slot=slot)


def record(run, used):
    return act("record", run=run, used=used)


def outage(ticket, start, end):
    return act("outage", ticket=ticket, start=start, end=end, station="drift")


finish = [advance(48), record("C0", 0), record("A1", 0), act("close", cycle=1)]
STORIES = {
    "limits": [book("ZA", 14, 6, "arc", fen=1, vale=2), book("ZB", 31, 2, "echo", reef=1),
               book("ZC", 47, 2), book("ZC", 47, 1), advance(20), record("ZA", 7), record("ZA", 3)],
    "cap": [book("CAP", 34, fen=1, reef=3, vale=3), advance(37), record("CAP", 3), advance(38), record("CAP", 3)],
    "notice": [book("L", 16, 4, "arc", fen=1, reef=1), advance(14), act("extend", run="L", length=5), act("cancel", run="L"),
               book("N", 17), act("cancel", run="N")],
    "overlap": [book("T", 36, 2, "arc"), book("U", 37, 1, "echo"), book("V", 35, 5),
                book("X", 38, 2, "echo"), act("cancel", run="U"), act("withdraw", run="V")],
    "priority": [book("OLD", 36), book("NEW", 36), outage("O", 37, 39), outage("P", 38, 40),
                 outage("P", 39, 41), act("restore", ticket="O"), act("restore", ticket="P"), act("cancel", run="OLD")],
    "locked": [book("LOCK", 35), advance(35), outage("LOCK", 35, 36), outage("LOCK", 39, 40),
               advance(40), act("restore", ticket="LOCK"), record("LOCK", 0)],
    "rank": [act("pause", lab="vale"), book("Z", 38, vale=1), book("A", 38, vale=1),
             act("extend", run="Z", length=6), act("resume", lab="vale"), advance(38)],
    "debt": [book("D", 35, fen=1, reef=3, vale=3), advance(39), record("D", 3)] + finish +
            [book("NEXT", 5), act("pause", lab="fen"), act("publish", run="D", accession="LAB"), act("resume", lab="fen")],
    "carry": finish + [act("transfer", grant="G", donor="vale", recipient="reef", units=21),
                       advance(48), act("close", cycle=2), act("transfer", grant="G", donor="fen", recipient="reef", units=1)],
    "retry": [advance(48), act("close", cycle=1), record("C0", 1), record("A1", 1),
              act("close", cycle=1), act("publish", run="C0", accession="ARCH"), act("publish", run="A1", accession="ARCH"),
              act("publish", run="A1", accession="ARCH2")],
}


def split(row, length, cap=None):
    w = row["weights"]
    cost = sum(PRICE[row["station"]] + (16 <= i < 32) for i in range(row["start"], row["start"] + length))
    parts = {k: divmod(cost * v, sum(w.values())) for k, v in w.items()}
    order = sorted(parts, key=lambda k: (-parts[k][1], k))
    result = {k: q for k, (q, _) in parts.items()}
    for k in order[:cost - sum(result.values())]:
        result[k] += 1
    if cap:
        result = {k: min(v, cap[k]) for k, v in result.items()}
        while sum(result.values()) < cost:
            for k in order:
                if result[k] < cap[k] and sum(result.values()) < cost:
                    result[k] += 1
    return result


def phase(r):
    return str(get(r, "status", "state")).lower()


def slots(r):
    return range(r["start"], r["start"] + r["length"])


def check(before, route, payload, status, after, reports):
    success = 200 <= status < 300
    if not success:
        yield "atomic", before, after
    try:
        yield from audit(before, route, payload, success, after, reports)
    except (KeyError, TypeError, AttributeError, ValueError, ZeroDivisionError):
        return


def audit(b, route, p, ok, a, reports):
    now, cycle = b["slot"], b["cycle"]
    runs = index(b["runs"], "run")
    new = index(a["runs"], "run")
    balances = index(reports.get("/balances"), "lab", "balances", "labs")
    run = p.get("run")
    old = runs.get(run, {})
    state = phase(old)
    reserved = [r for r in runs.values() if phase(r) == "reserved"]
    future = state in ("waiting", "reserved") and old["start"] > now
    valid = all(re.fullmatch("[A-Z][A-Z0-9-]{0,23}", p[k]) for k in ("grant","ticket","run","accession") if k in p)
    if "weights" in p:
        w = p["weights"]
        valid = valid and isinstance(w, dict) and bool(w) and all(k in BASE and integer(v,1,9) for k,v in w.items())
    if "station" in p:
        valid = valid and p["station"] in PRICE
    if not valid:
        yield "valid", False, ok
    elif route == "/request":
        legal = run not in runs and integer(p["length"],1,12) and integer(p["start"],now+1,48-p["length"])
        yield "reserve", legal, ok
        if legal:
            yield "reserve", True, phase(new.get(run)) in ("waiting","reserved")
    elif route == "/advance":
        yield "clock", integer(p["slot"],now+1,48), ok
        if ok:
            yield "clock", p["slot"], a["slot"]
    elif route == "/close":
        yield "close", now == 48 and not reserved and cycle < 999999 and p["cycle"] == cycle, ok
        if ok:
            yield "close", [cycle+1,0], [a["cycle"],a["slot"]]
    elif route == "/record":
        yield "record", state == "reserved" and slots(old).stop <= now and integer(p["used"],0,old["length"]), ok
    elif route in ("/cancel","/withdraw"):
        yield "cancel" if route == "/cancel" else "edit", future and state == ("reserved" if route == "/cancel" else "waiting"), ok
    elif route in ("/move","/extend","/share"):
        replacement = {**old, **p}
        if not future or (state == "reserved" and old["start"] <= now+2) or not integer(replacement["start"],now+1,47) or not integer(replacement["length"],1,12) or slots(replacement).stop > 48 or (route == "/extend" and p["length"] <= old["length"]):
            yield "edit", False, ok
        elif state == "waiting" and replacement != old:
            yield "edit", True, ok
        if ok:
            for k in ("station","start","length","weights"):
                yield "edit", replacement[k], get(new.get(run), k)
    elif route == "/publish":
        yield "publish", bool(old.get("used") and not old.get("accession") and all(r.get("accession") != p["accession"] for r in runs.values())), ok
    elif route in ("/pause","/resume") and "paused" in b:
        yield "pause", p["lab"] in BASE and bool(b["paused"].get(p["lab"]) if isinstance(b["paused"], dict) else p["lab"] in b["paused"]) == (route == "/resume"), ok
    elif route == "/transfer":
        if not integer(p["units"],1,30) or p["donor"] == p["recipient"] or p["grant"] in index(get(b,"grants","transfers"),"grant"):
            yield "transfer", False, ok
    elif route in ("/outage","/restore") and "outages" in b:
        tickets = index(b["outages"], "ticket")
        active = [k for k,t in tickets.items() if t.get("open") or phase(t) == "open"]
        if all("open" in t or "status" in t or "state" in t for t in tickets.values()):
            if route == "/restore":
                yield "outage", p["ticket"] in active, ok
            else:
                overlaps = lambda r, end: r["station"] == p["station"] and r["start"] < p["end"] and p["start"] < end
                yield "outage", (p["ticket"] not in tickets and now <= p["start"] < p["end"] <= 48
                    and not any(overlaps(tickets[k], tickets[k]["end"]) for k in active)
                    and not any(r["start"] <= now and overlaps(r, slots(r).stop) for r in reserved)), ok

    holds, charges = dict.fromkeys(BASE,0), dict.fromkeys(BASE,0)
    occupied = [[] for _ in range(48)]
    pending = []
    complete = True
    for key,r in new.items():
        st = phase(r)
        if r.get("used") and not r.get("accession"):
            pending.append(key)
        if r.get("cycle",a["cycle"]) != a["cycle"]:
            continue
        if st == "waiting":
            yield "expired", True, r["start"] > a["slot"]
        full = split(r,r["length"])
        if st == "reserved":
            for i in slots(r):
                if 0 <= i < 48:
                    occupied[i].append(r["station"])
            for lab,value in full.items():
                holds[lab] += value
                yield from observed("split",value,get(get(r,"hold","holds","reserved","shares"),lab))
        if st in ("recorded","published","completed","cancelled","canceled") or (ok and route in ("/record","/cancel") and key == run):
            if ok and key == run and route in ("/record","/cancel"):
                n = max(1,p["used"]) if route == "/record" else int(old["start"]-now <= 2)
            elif type(r.get("used")) is int and not st.startswith("cancel"):
                n = max(1,r["used"])
            elif type(get(r,"cancelled_at","canceled_at")) is int:
                n = int(r["start"]-get(r,"cancelled_at","canceled_at") <= 2)
            else:
                complete = False
                continue
            if n > r["length"]:
                continue
            amounts = split(r,n,full)
            actual = get(r,"charged","charge","charges","paid")
            if isinstance(actual,dict):
                for lab,value in amounts.items():
                    yield "charge",value,actual.get(lab,0)
            elif type(actual) is int:
                yield "charge",sum(amounts.values()),actual
            for lab,value in amounts.items():
                charges[lab] += value
    for group in occupied:
        if group:
            yield "capacity",True,len(group)==len(set(group)) and len(group)+group.count("arc")<=3
    pub = reports.get("/publications")
    rows = get(pub,"publications","pending","outstanding") if isinstance(pub,dict) else pub
    if isinstance(rows,list) and all(isinstance(r,str) or get(r,"run","id") for r in rows):
        yield "public",sorted(pending),sorted(r if isinstance(r,str) else get(r,"run","id") for r in rows)
    sched = index(reports.get("/schedule"),"station","stations","schedule")
    for station in PRICE:
        for field,st in (("reserved","reserved"),("reservations","reserved"),("waiting","waiting")):
            rows = get(sched.get(station),field)
            if isinstance(rows,list) and all(isinstance(r,str) or get(r,"run","id") for r in rows):
                ids = [r if isinstance(r,str) else get(r,"run","id") for r in rows]
                yield "schedule",sorted(k for k,r in new.items() if phase(r)==st and r["station"]==station),sorted(ids)
                if all(k in new for k in ids):
                    starts = [new[k]["start"] for k in ids]
                    yield "schedule",sorted(starts),starts
    if ok and route == "/restore" and p["ticket"] == "P" and {"OLD","NEW"} <= new.keys() and "O" in tickets and "O" not in active:
        yield "queue",["reserved","waiting"],[phase(new[k]) for k in ("OLD","NEW")]
    for lab,base in BASE.items():
        bal = balances.get(lab,{})
        free = get(bal,"free","available")
        carry = get(bal,"incoming","carry","carry_in")
        net = get(bal,"net","transfers","net_transfers","transfer")
        yield from observed("quota",holds[lab],get(bal,"reserved","held","hold"))
        if complete:
            yield from observed("quota",charges[lab],get(bal,"charged","spent"))
        if type(free) is int:
            yield "quota", True, free >= 0
            if complete and type(net) is int and type(carry) is int:
                yield "quota",base+carry+net-holds[lab]-charges[lab],free
        if ok and route == "/close":
            previous = index(get(b,"balances","labs","ledger"),"lab").get(lab)
            prior = get(previous,"incoming","carry","carry_in")
            avail = get(previous,"free","available")
            if type(prior) is int and type(avail) is int:
                yield from observed("carry",min(8,max(0,avail-prior)),carry)
            elif cycle == 2 and lab == "vale" and "G" in index(get(b,"grants","transfers"),"grant") and not any(r.get("cycle")==2 for r in runs.values()):
                grant = index(get(b,"grants","transfers"),"grant")["G"]
                if get(grant,"units")==21 and get(grant,"donor")=="vale":
                    yield from observed("carry",3,carry)


assert split(dict(weights=dict(fen=1,vale=2),station="arc",start=14),6)==dict(fen=7,vale=15)
