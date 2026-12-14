#!/usr/bin/env python3
"""Turn shared-spending exports into expenses.json for the Wrapped "receipt" stories.

Supported (auto-detected from the header row):
  * Tricount export (CSV or XLSX; ES/EN headers: Título/Title, Importe/Amount, Fecha/Date,
    Pagado por/Paid by, Categoría/Category)
  * Revolut statement CSV (Type, Product, Started Date, Completed Date, Description, Amount, Currency, State)
  * Splitwise export CSV (Date, Description, Category, Cost, Currency, <person columns>)
  * Generic bank CSV/XLSX: auto-detects date / amount (or debit+credit) / description /
    category columns, ';' or ',' delimiters and decimal commas.

Spending = money going out. For bank-style files (signed amounts) only negative
amounts count (use --sign positive if your bank writes expenses as positive).
Tricount/Splitwise amounts are all expenses. Transfers between the couple, top-ups and
refunds are skipped when recognisable.

Usage
  python3 expenses.py tricount.csv revolut.csv --out work/expenses.json --year 2026 \
      --trip "Viena:2026-11-06:2026-11-09" --trip "Lisboa:2026-04-10:2026-04-13" [--currency EUR]
"""
import argparse
import collections
import csv
import datetime as dt
import io
import json
import os
import re
import sys

SKIP = re.compile(r"\b(top[- ]?up|recarga|transfer(?:encia)?|traspaso|bizum (?:de|a)|exchange|cambio de divisa|refund|reembolso|devoluci[oó]n|interest|intereses|saldo|balance|payment from|pago de)\b", re.I)
CATS = {  # keyword fallback when the file has no category column (English keys; make_content translates)
    "Food & drinks": r"restaurant|restaurante|bar\b|caf[eé]|coffee|burger|pizz|chiringuito|bistro|trattoria|tasca|sushi|kebab|taper[ií]a|cervecer|brasa|asador|mcdonald|telepizza|glovo|just ?eat|uber ?eats|deliveroo|food",
    "Groceries": r"mercadona|carrefour|lidl|aldi|dia\b|alcampo|eroski|consum|super|supermarket|grocer|tesco|sainsbury|spar\b|hipercor",
    "Transport": r"renfe|ouigo|iryo|alsa|uber|cabify|bolt|taxi|metro|bus\b|gasolin|repsol|cepsa|bp\b|shell|galp|parking|aparcamiento|peaje|toll|ryanair|vueling|iberia|easyjet|airline|vuelo|flight|train|tren",
    "Accommodation": r"hotel|hostal|airbnb|booking|apartament|hostel|parador",
    "Entertainment": r"cine|cinema|teatro|concierto|concert|ticketmaster|entradas|museo|museum|netflix|spotify|hbo|disney|prime video|steam|playstation|ocio|escape",
    "Shopping": r"amazon|zara|primark|decathlon|ikea|el corte ingl|mercadillo|market|shop|tienda|store|aliexpress|shein",
}

ALIASES = {
    "date": ["fecha", "date", "started date", "completed date", "fecha valor", "fecha operación", "fecha operacion", "booking date", "transaction date", "día", "dia"],
    "amount": ["importe", "amount", "cantidad", "cost", "coste", "monto", "valor", "importe (eur)", "amount (eur)", "importe en la moneda del tricount", "amount in tricount currency"],
    "debit": ["debe", "cargo", "debit", "gasto", "salida", "money out", "paid out"],
    "credit": ["haber", "abono", "credit", "ingreso", "entrada", "money in", "paid in"],
    "desc": ["descripción", "descripcion", "description", "concepto", "título", "titulo", "title", "merchant", "comercio", "detalle", "payee", "name"],
    "cat": ["categoría", "categoria", "category", "tipo de gasto"],
    "payer": ["pagado por", "paid by", "pagador", "payer"],
    "currency": ["moneda", "currency", "divisa"],
    "state": ["state", "estado"],
    "type": ["type", "tipo", "tipo de transacción", "transaction type"],
}


def num(s):
    if s is None:
        return None
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip().replace("−", "-").replace("€", "").replace("$", "").replace("£", "").replace(" ", "").replace(" ", "")
    if not s:
        return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s) or re.fullmatch(r"-?\d+,\d{1,2}", s):
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def date(s):
    if isinstance(s, dt.datetime):
        return s.date()
    if isinstance(s, dt.date):
        return s
    s = str(s or "").strip()[:19]
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d.%m.%Y", "%m/%d/%Y", "%Y/%m/%d", "%d/%m/%Y %H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    try:
        return dt.date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def read_table(path):
    if path.lower().endswith((".xlsx", ".xlsm", ".xls")):
        import openpyxl  # pip install openpyxl
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        rows = [list(r) for r in wb.active.iter_rows(values_only=True)]
    else:
        raw = open(path, encoding="utf-8-sig", errors="replace").read()
        try:
            dialect = csv.Sniffer().sniff(raw[:5000], delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.reader(io.StringIO(raw), dialect))
    # header = first row with >=2 recognisable column names
    for i, r in enumerate(rows[:15]):
        low = [str(c or "").strip().lower() for c in r]
        hits = sum(1 for c in low if any(c == a or c.startswith(a) for al in ALIASES.values() for a in al))
        if hits >= 2:
            return low, rows[i + 1:]
    return [str(c or "").strip().lower() for c in rows[0]], rows[1:]


def find(header, key):
    for a in ALIASES[key]:
        for i, c in enumerate(header):
            if c == a:
                return i
    for a in ALIASES[key]:
        for i, c in enumerate(header):
            if c.startswith(a):
                return i
    return None


def detect_kind(header):
    h = set(header)
    if {"type", "product", "started date"} <= h:
        return "revolut"
    if "cost" in h and "description" in h and "category" in h:
        return "splitwise"
    if any("tricount" in c for c in header) or ("pagado por" in h or "paid by" in h):
        return "tricount"
    return "generic"


def load(path, sign):
    header, rows = read_table(path)
    kind = detect_kind(header)
    ix = {k: find(header, k) for k in ALIASES}
    if kind == "revolut":
        ix["date"] = header.index("completed date") if "completed date" in header else header.index("started date")
    date_cols = [i for i, c in enumerate(header) if any(c == a or c.startswith(a) for a in ALIASES["date"])]
    out = []
    for r in rows:
        g = lambda k: (r[ix[k]] if ix[k] is not None and ix[k] < len(r) else None)  # noqa: E731
        d = date(g("date"))
        if not d:  # blank/broken in the preferred column: try the other date columns of the row
            d = next((x for x in (date(r[i]) for i in date_cols if i < len(r)) if x), None)
        if not d:
            continue
        desc = str(g("desc") or "").strip()
        if kind == "revolut":
            if str(g("state") or "").upper() not in ("COMPLETED", ""):
                continue
            if str(g("type") or "").upper() in ("TOPUP", "TRANSFER", "EXCHANGE", "REFUND"):
                continue
        if kind == "splitwise" and desc.lower() in ("total balance", "saldo total"):
            continue
        amt = num(g("amount"))
        if amt is None and ix["debit"] is not None:
            deb, cre = num(g("debit")), num(g("credit"))
            amt = -abs(deb) if deb else (abs(cre) if cre else None)
        if amt is None or amt == 0:
            continue
        if kind in ("tricount", "splitwise"):
            spend = abs(amt)
        else:
            if SKIP.search(desc):
                continue
            spend = -amt if sign == "negative" else amt
            if spend <= 0:
                continue
        cat = str(g("cat") or "").strip()
        if kind == "splitwise" and cat.lower() == "payment":
            continue
        if not cat:
            cat = next((c for c, rx in CATS.items() if re.search(rx, desc, re.I)), "Other")
        out.append({"date": d, "amount": round(spend, 2), "desc": desc or "?", "cat": cat, "payer": str(g("payer") or "").strip(), "src": kind,
                    "cur": str(g("currency") or "").strip().upper()[:3]})
    return kind, out


def merchant(desc):
    """Short, safe label: no card/account numbers, no IBANs, no long digit runs."""
    d = re.sub(r"\b[A-Z]{2}\d{2}(?: ?[\dA-Z]{4}){3,}\b|\b[\dXx*]{6,}\b|[*#]\S+|\d{4,}", " ", desc)
    d = re.sub(r"\s+", " ", re.sub(r"\b(compra|pago|payment|card|tarjeta|tarj\.?|en|at)(?=\s|$)", " ", d, flags=re.I)).strip()
    return d[:32].strip(" -·,.").title() or desc[:32]


def summarise(items, trips):
    def r2(x):
        return round(x, 2)

    tot = sum(i["amount"] for i in items)
    byc = collections.defaultdict(float)
    bym = collections.defaultdict(float)
    mer_sum = collections.defaultdict(float)
    mer_n = collections.Counter()
    pay = collections.defaultdict(float)
    for i in items:
        byc[i["cat"]] += i["amount"]
        bym[i["date"].strftime("%Y-%m")] += i["amount"]
        k = merchant(i["desc"])
        mer_sum[k] += i["amount"]
        mer_n[k] += 1
        if i["payer"]:
            pay[i["payer"]] += i["amount"]
    big = max(items, key=lambda i: i["amount"]) if items else None
    res = {
        "total": r2(tot), "count": len(items), "avg": r2(tot / len(items)) if items else 0,
        "by_category": [[c, r2(v)] for c, v in sorted(byc.items(), key=lambda x: -x[1])],
        "by_month": {k: r2(v) for k, v in sorted(bym.items())},
        "top_merchants_by_spend": [[k, r2(v), mer_n[k]] for k, v in sorted(mer_sum.items(), key=lambda x: -x[1])[:10]],
        "most_frequent": [[k, n, r2(mer_sum[k])] for k, n in mer_n.most_common(10)],
        "biggest": {"date": big["date"].isoformat(), "amount": big["amount"], "desc": merchant(big["desc"]), "cat": big["cat"]} if big else None,
        "paid_by": {k: r2(v) for k, v in pay.items()},
        "trips": [],
    }
    if bym:
        m = max(bym, key=bym.get)
        res["top_month"] = [m, r2(bym[m])]
    for t in trips:
        name, a, b = t
        sel = [i for i in items if a <= i["date"] <= b]
        if sel:
            s = sum(i["amount"] for i in sel)
            cc = collections.defaultdict(float)
            for i in sel:
                cc[i["cat"]] += i["amount"]
            days = (b - a).days + 1
            res["trips"].append({"name": name, "from": a.isoformat(), "to": b.isoformat(), "total": r2(s), "count": len(sel),
                                 "per_day": r2(s / days), "by_category": [[c, r2(v)] for c, v in sorted(cc.items(), key=lambda x: -x[1])]})
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="expenses.json")
    ap.add_argument("--year", type=int)
    ap.add_argument("--from", dest="dfrom")
    ap.add_argument("--to", dest="dto")
    ap.add_argument("--trip", action="append", default=[], help="Name:YYYY-MM-DD:YYYY-MM-DD")
    ap.add_argument("--sign", default="negative", choices=["negative", "positive"], help="how bank files write expenses")
    ap.add_argument("--currency", help="default: the most common currency in the files (EUR if none is stated); other currencies are skipped, never summed")
    a = ap.parse_args()
    items, sources = [], {}
    for f in a.files:
        kind, rows = load(f, a.sign)
        sources[os.path.basename(f)] = {"kind": kind, "rows": len(rows)}
        items += rows
    if a.year:
        items = [i for i in items if i["date"].year == a.year]
    if a.dfrom:
        items = [i for i in items if i["date"] >= date(a.dfrom)]
    if a.dto:
        items = [i for i in items if i["date"] <= date(a.dto)]
    curs = collections.Counter(i["cur"] for i in items if i["cur"])
    cur = (a.currency or (curs.most_common(1)[0][0] if curs else "EUR")).upper()
    other = [i for i in items if i["cur"] and i["cur"] != cur]
    if other:
        print(f"WARNING: skipped {len(other)} expense(s) in other currencies ({dict(collections.Counter(i['cur'] for i in other))}); totals are {cur} only.", file=sys.stderr)
        items = [i for i in items if not (i["cur"] and i["cur"] != cur)]
    if not items:
        print("WARNING: no expenses found. Check the period, --sign (bank files that write expenses as positive numbers) and the column names.", file=sys.stderr)
    trips = []
    for t in a.trip:
        n, x, y = t.rsplit(":", 2)
        trips.append((n, date(x), date(y)))
    res = {"currency": cur, "sources": sources, **summarise(items, trips),
           "_note": "Amounts are the couple's own data: show them only if the user wants spending in the Wrapped."}
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(items)} expenses, total {res['total']} {cur}; sources {sources}")
    for c, v in res["by_category"][:6]:
        print(f"  {c:24s} {v:10.2f}")
    if res["biggest"]:
        print(f"  biggest: {res['biggest']['amount']} {res['biggest']['desc'][:40]} ({res['biggest']['date']})")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
