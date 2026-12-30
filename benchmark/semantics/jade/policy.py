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
    "atomic": "A 400 error changes nothing and leaves a new ref available.",
    "retry": "Repeat the identical request with the same ref to retrieve the original receipt, even after close.",
    "conflict": "A different action or changed fields with that ref fail.",
    "code": "Codes are case-sensitive, start with an ASCII letter",
    "enroll": "Enroll each studio once.",
    "schedule": "Each kiln has 1 to 200 tile spaces and two prices in cents per tile.",
    "tariff": "Tariff changes are allowed until firing.",
    "reserve": "Reservations together cannot exceed capacity.",
    "price": "The first five tiles on that ticket cost base each and any additional tiles cost bulk each.",
    "resize": "Resize replaces quantity using the locked rates.",
    "move": "Move transfers the whole reservation to a different unfired kiln, taking its current rates.",
    "cancel": "Cancel releases every space and keeps the cancelled quote on file.",
    "fire": "Fire a nonempty kiln once to invoice every reservation at its quote.",
    "loads": "GET /loads shows each kiln's occupied and bookable spaces, live reserved quotes and fired charges.",
    "accounts": "GET /accounts gives each studio's wallet, billed, paid and due cents plus individual invoice balances.",
    "journal": "GET /journal totals signed cash, wallet changes, billed and paid by period, including offsets for reversals.",
    "cash": "Across periods total cash equals total paid plus remaining wallets.",
    "bills": "Total billed equals fired charges and also paid plus due.",
    "deposit": "Deposit cash as studio credit.",
    "refund": "Refund unused credit as cash.",
    "settle": "Settle 1 to 30 distinct fired tickets from one studio in the submitted order.",
    "allocation": "Use available studio credit first, then cash, filling each ticket before the next.",
    "reverse": "Reverse one active deposit, refund or settlement by entry ref in its original posting period.",
    "undo": "This undoes its exact allocations, cash and credit once.",
    "close": "Close the current numbered period to seal its postings and start the next.",
}
REPORTS = ["/accounts","/loads","/journal"]


def act(action,ref,**body):
    return "/"+action,dict(ref=ref,**body)


def pay(ref,cash,credit,*tickets):
    return act("settle",ref,studio="Ash",tickets=list(tickets),cash=cash,credit=credit)


def reverse(ref,entry):
    return act("reverse",ref,entry=entry)


def reserve(ref,ticket,tiles):
    return act("reserve",ref,ticket=ticket,kiln="K",studio="Ash",tiles=tiles)


schedule = act("schedule","S",kiln="K",capacity=10,base=101,bulk=23)
fire = act("fire","F",kiln="K")
close = act("close","C",period=2)
deposit = act("deposit","D",studio="Ash",cents=500)
refund = act("refund","R",studio="Ash",cents=501)
payment = pay("P",1,400,"F2","F1")
STORIES = {
    "tariff": [schedule,reserve("A","T",5),act("tariff","B",kiln="K",base=200,bulk=190),
               act("resize","X",ticket="T",tiles=6),reserve("Y","U",5),reserve("Y","U",4),fire,fire],
    "move": [schedule,reserve("A","T",6),act("schedule","B",kiln="L",capacity=7,base=97,bulk=32),
             act("move","M",ticket="T",kiln="L"),act("tariff","N",kiln="L",base=1,bulk=1),
             act("resize","O",ticket="T",tiles=7),fire,act("fire","J",kiln="L")],
    "cancel": [schedule,reserve("A","T",10),act("cancel","B",ticket="T"),reserve("Z","T",1),reserve("Z","U",10),close,fire],
    "reverse order": [payment,pay("Q",100,0,"F1"),reverse("V","P"),reverse("W","P"),reverse("W","Q"),payment],
    "unused": [pay("A",0,1,"F1","F2"),pay("B",0,1,"F1","F1"),pay("B",0,399,"F2"),reverse("V","A")],
    "cross": [deposit,pay("A",100,800,"F1","F2"),reverse("X","D"),reverse("Y","A"),reverse("X","D")],
    "sealed": [deposit,refund,reverse("V","R"),close,deposit,refund,reverse("V","R"),reverse("X","D"),close],
    "conflicts": [refund,deposit,refund,act("deposit","D",studio="Ash",cents=501),act("enroll","D",studio="New"),reverse("V","R")],
    "exact": [pay("A",601,400,"F1","F2"),pay("A",600,400,"F1","F2"),close,payment,reverse("Z","A")],
    "bounds": [act("schedule","S",kiln="K",capacity=200,base=10000,bulk=10000),reserve("A","T",200),fire,
               act("deposit","B",studio="Ash",cents=100000000),pay("Z",0,2000000,"T"),close],
}


def quote(tiles,rate):
    return min(tiles,5)*rate["base"] + max(0,tiles-5)*rate["bulk"]


def phase(t):
    return str(get(t,"status","state")).lower()


def fired(k):
    return bool(k.get("fired") or k.get("fired_period") or phase(k)=="fired")


def wallet(studios,s):
    row = studios.get(s)
    return row if type(row) is int else get(row,"wallet","credit","balance")


def paid(t):
    if type(t.get("paid")) is int:
        return t["paid"]
    if type(t.get("due")) is int:
        return t["quote"]-t["due"]


def check(before, route, payload, status, after, reports):
    if status >= 400:
        yield "atomic",before,after
    for fn in (transition,reconcile):
        try:
            yield from fn(before,route[1:],payload,status,after,reports)
        except (KeyError,TypeError,ValueError,AttributeError):
            continue


def transition(b,op,p,status,a,reports):
    ok = status == 200
    ref = p["ref"]
    requests = index(get(b,"requests","receipts","accepted"),"ref")
    if ref in requests:
        prior = requests[ref]
        data = get(prior,"payload","body","request","fields","data")
        action = get(prior,"action","route","path")
        if isinstance(data,dict) and isinstance(action,str):
            same = action.strip("/") == op and dict(data,ref=ref)==p
            yield "retry" if same else "conflict",same,ok
        yield "retry",b,a
        return
    if not all(re.fullmatch("[A-Za-z][A-Za-z0-9-]{0,23}",v) for v in p.values() if isinstance(v,str)):
        yield "code",False,ok
        return
    if ok and a == b:
        yield "retry",b,a
        return
    studios = index(b["studios"],"studio")
    kilns = index(b["kilns"],"kiln")
    tickets = index(b["tickets"],"ticket")
    new = index(a["tickets"],"ticket")
    s = p.get("studio")
    t = tickets.get(p.get("ticket"),{})
    k = p.get("kiln",t.get("kiln"))
    kiln = kilns.get(k,{})
    live = {i:r for i,r in tickets.items() if r["kiln"]==k and phase(r)=="reserved"}
    used = sum(r["tiles"] for r in live.values())
    free = kiln.get("capacity",0)-used
    if op == "enroll":
        yield op,s not in studios,ok
    elif op in ("tariff","schedule"):
        valid = integer(p["base"],1,10000) and integer(p["bulk"],1,p["base"])
        yield op,valid and ((k not in kilns and integer(p["capacity"],1,200)) if op=="schedule" else (k in kilns and not fired(kiln))),ok
    elif op in ("reserve","resize","move","cancel"):
        n = p.get("tiles",t.get("tiles"))
        if op == "reserve":
            allowed = not t and s in studios and k in kilns and not fired(kiln) and integer(n,1,min(200,free))
        elif op == "resize":
            allowed = phase(t)=="reserved" and integer(n,1,min(200,free+t["tiles"]))
        elif op == "move":
            allowed = phase(t)=="reserved" and k!=t["kiln"] and k in kilns and not fired(kiln) and n<=free
        else:
            allowed = phase(t)=="reserved"
        yield op,allowed,ok
        if ok and allowed:
            row = new.get(p["ticket"],{})
            yield op,k,row.get("kiln")
            yield op,n,row.get("tiles")
            rates = kiln if op in ("reserve","move") else t
            yield op,quote(n,rates),row.get("quote")
            for field in ("base","bulk"):
                yield from observed(op,rates[field],row.get(field))
    elif op == "fire":
        yield op,bool(live) and not fired(kiln),ok
        if ok:
            for i,r in live.items():
                yield op,r["quote"],get(new.get(i),"charge","billed","quote")
    elif op == "close":
        yield op,p["period"]==b["period"],ok
        if ok:
            yield op,b["period"]+1,a["period"]
            for field in ("tickets","studios"):
                yield op,b[field],a[field]
    elif op in ("deposit","refund","settle"):
        w = wallet(studios,s)
        if s not in studios:
            yield op,False,ok
            return
        if op == "settle":
            ids,cash,credit = p["tickets"],p["cash"],p["credit"]
            if not (1<=len(ids)<=30 and len(set(ids))==len(ids) and integer(cash,0,10**8) and integer(credit,0,10**8)
                    and cash+credit and all(i in tickets and tickets[i]["studio"]==s and phase(tickets[i]) in ("fired","invoiced") for i in ids)):
                yield op,False,ok
                return
            dues = {i:tickets[i]["quote"]-paid(tickets[i]) for i in ids}
            yield op,min(dues.values())>0 and cash+credit<=sum(dues.values()) and credit<=w,ok
            if not ok:
                return
            change = -credit
            entry = index(get(a,"entries","postings"),"ref").get(ref)
            parts = index(get(entry,"allocations","parts"),"ticket")
            for i,due in dues.items():
                c = min(due,credit)
                m = min(due-c,cash)
                credit -= c
                cash -= m
                yield "allocation",paid(tickets[i])+c+m,paid(new[i])
                for field,amount in (("cash",m),("credit",c)):
                    yield from observed("allocation",amount,get(parts.get(i),field))
        else:
            change = p["cents"]*(1 if op=="deposit" else -1)
            yield op,integer(p["cents"],1,10**8) and (op=="deposit" or w+change>=0),ok
        if ok:
            yield from observed(op,w+change,wallet(index(a["studios"],"studio"),s))
    elif op == "reverse":
        entries = index(get(b,"entries","postings"),"ref")
        e = entries.get(p["entry"])
        if e:
            kind = str(get(e,"action","kind","type")).strip("/")
            s = e["studio"]
            w = wallet(studios,s)
            value = get(e,"cents","amount","cash")
            active = not get(e,"reversed","reversed_by","reversal") and e.get("active",True)
            if kind in ("deposit","refund","settle","reverse"):
                yield op,bool(active and kind!="reverse" and e["period"]==b["period"] and (kind!="deposit" or w>=value)),ok
            if ok:
                for i,part in index(e.get("allocations"),"ticket").items():
                    yield "undo",paid(tickets[i])-part["cash"]-part["credit"],paid(new[i])
                delta = -value if kind=="deposit" else abs(value) if kind=="refund" else abs(e["credit"])
                yield "undo",w+delta,wallet(index(a["studios"],"studio"),s)


def reconcile(b,op,p,status,a,reports):
    tickets = index(a["tickets"],"ticket")
    kilns = index(a["kilns"],"kiln")
    studios = index(a["studios"],"studio")
    loads = index(reports.get("/loads"),"kiln","kilns","loads")
    accounts = index(reports.get("/accounts"),"studio","studios","accounts")
    journal = index(reports.get("/journal"),"period","periods","journal")
    for t in tickets.values():
        if all(type(t.get(f)) is int for f in ("tiles","base","bulk","quote")):
            yield "price",quote(t["tiles"],t),t["quote"]
    for key,k in kilns.items():
        rows = [t for t in tickets.values() if t["kiln"]==key and not phase(t).startswith("cancel")]
        used = sum(t["tiles"] for t in rows)
        yield "reserve",True,used<=k["capacity"]
        report = loads.get(key)
        yield from observed("loads",used,get(report,"occupied","used"))
        yield from observed("loads",0 if fired(k) else k["capacity"]-used,get(report,"bookable","available","free"))
        total = sum(t["quote"] for t in rows)
        for field,value in (("reserved",0 if fired(k) else total),("charges",total if fired(k) else 0)):
            actual = get(report,field,"quotes" if field=="reserved" else "billed")
            if type(actual) is int:
                yield "loads",value,actual
    billed = 0
    for s in studios:
        invoice = {i:t for i,t in tickets.items() if t["studio"]==s and fired(kilns[t["kiln"]]) and not phase(t).startswith("cancel")}
        account = accounts.get(s)
        amount = sum(r["quote"] for r in invoice.values())
        billed += amount
        yield from observed("accounts",amount,get(account,"billed"))
        yield from observed("accounts",wallet(studios,s),get(account,"wallet","credit"))
        if type(get(account,"paid")) is int and type(get(account,"due")) is int:
            yield "bills",amount,account["paid"]+account["due"]
        if all(paid(t) is not None for t in invoice.values()):
            settled = sum(paid(t) for t in invoice.values())
            yield from observed("accounts",settled,get(account,"paid"))
            yield from observed("accounts",amount-settled,get(account,"due"))
            details = index(get(account,"invoices","balances"),"ticket")
            for i,t in invoice.items():
                actual = details.get(i)
                yield from observed("accounts",t["quote"]-paid(t),actual if type(actual) is int else get(actual,"due","balance"))
    periods = [v for key,v in journal.items() if key.isdigit()]
    if periods:
        yield "journal",billed,sum(v["billed"] for v in periods)
        yield "cash",sum(accounts[s]["paid"]+wallet(accounts,s) for s in studios),sum(v["cash"] for v in periods)
        yield "journal",sum(accounts[s]["paid"] for s in studios),sum(v["paid"] for v in periods)
        for v in periods:
            yield from observed("journal",v["cash"]-v["paid"],get(v,"wallet","wallet_change","credit"))


assert quote(7,dict(base=200,bulk=150))==1300
