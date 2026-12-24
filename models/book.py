"""Single-instrument replay. Integer ticks, lots, price-time priority."""

from .common import chart, result

EXAMPLE = """SELL A 10002 80
SELL B 10002 20
SELL C 10005 75
BUY D 9999 50
BUY E 9998 100
BUY F 10002 90
REPLACE C 10004 65
MARKET BUY G 25
SELL H 10003 40
CANCEL E
BUY I 9997 80
SELL J 9999 75 IOC
BUY K 10004 200 FOK
BUY L 10000 120
SELL M 10002 80"""


class Book:
    def __init__(self):
        self.rest = {}
        self.seen = set()
        self.fills = []
        self.removed = self.submitted = 0

    def queue(self, side):
        return sorted(
            (k for k, v in self.rest.items() if v[0] == side),
            key=lambda k: self.rest[k][1] * (-1 if side == "BUY" else 1),
        )

    def number(self, x):
        if not x.isascii() or not x.isdigit() or not 0 < int(x) <= 10**7:
            raise ValueError("Use positive integer ticks and lots up to 10000000")
        return int(x)

    def execute(self, n, line):
        a = line.upper().split()
        if not a:
            raise ValueError("Empty command")
        op = a[0]
        if op in ("CANCEL", "REPLACE"):
            if len(a) != (2 if op == "CANCEL" else 4) or a[1] not in self.rest:
                raise ValueError("Expected an active order ID")
            key = a[1]
            side, px, old = self.rest[key]
            if op == "CANCEL":
                del self.rest[key]
                self.removed += old
                return "cancelled"
            price, qty = map(self.number, a[2:])
            if price == px and qty <= old:
                self.removed += old - qty
                self.rest[key][2] = qty
                return "priority kept"
            del self.rest[key]
            self.removed += old
            tif = "GTC"
        else:
            if op == "MARKET" and len(a) == 4:
                _, side, key, size = a
                qty = self.number(size)
                price = None
                tif = "IOC"
            elif op in ("BUY", "SELL") and len(a) in (4, 5):
                side, key = a[:2]
                price, qty = map(self.number, a[2:4])
                tif = a[4] if len(a) == 5 else "GTC"
            else:
                raise ValueError("Check order syntax in the guide")
            if side not in ("BUY", "SELL") or tif not in ("GTC", "IOC", "FOK"):
                raise ValueError("Unknown side or time in force")
            if (
                key in self.seen
                or not key.isascii()
                or not key.isalnum()
                or len(key) > 20
            ):
                raise ValueError("Use a new alphanumeric ID up to 20 characters")
            self.seen.add(key)
        self.submitted += qty
        opposite = "SELL" if side == "BUY" else "BUY"
        queue = [
            k
            for k in self.queue(opposite)
            if price is None
            or (self.rest[k][1] <= price if side == "BUY" else self.rest[k][1] >= price)
        ]
        if tif == "FOK" and sum(self.rest[k][2] for k in queue) < qty:
            self.removed += qty
            return "FOK killed"
        for maker in queue:
            _, p, left = self.rest[maker]
            fill = min(left, qty)
            qty -= fill
            self.rest[maker][2] -= fill
            self.fills.append(
                dict(event=n, maker=maker, taker=key, price=p, lots=fill, side=side)
            )
            if fill == left:
                del self.rest[maker]
            if not qty:
                return "filled"
        if tif == "GTC":
            self.rest[key] = [side, price, qty]
            return "resting"
        self.removed += qty
        return "IOC remainder killed"


def run(events):
    commands = events.strip().splitlines()
    if not 1 <= len(commands) <= 500:
        raise ValueError("Supply 1 to 500 commands")
    book = Book()
    history = []
    for i, cmd in enumerate(commands, 1):
        at = len(book.fills)
        try:
            status = book.execute(i, cmd)
        except ValueError as e:
            raise ValueError(f"Event {i}. {e}") from e
        bids, asks = book.queue("BUY"), book.queue("SELL")
        bid = book.rest[bids[0]][1] if bids else None
        ask = book.rest[asks[0]][1] if asks else None
        if bid and ask and bid >= ask:
            raise RuntimeError("Crossed book")
        history.append(
            dict(
                event=i,
                order=cmd.strip().upper(),
                status=status,
                bid=bid,
                ask=ask,
                filled=sum(f["lots"] for f in book.fills[at:]),
                resting=len(book.rest),
            )
        )
    lots = sum(t["lots"] for t in book.fills)
    vwap = sum(t["lots"] * t["price"] for t in book.fills) / lots if lots else None
    check = (
        book.submitted - book.removed - 2 * lots - sum(r[2] for r in book.rest.values())
    )
    if check:
        raise RuntimeError("Lot mismatch")
    return result(
        {
            "Executed lots": lots,
            "VWAP ticks": f"{vwap:.2f}" if lots else "No fills",
            "Open orders": len(book.rest),
            "Final spread": ask - bid if ask and bid else "One-sided",
        },
        chart(
            "Best quotes · ticks",
            range(1, len(history) + 1),
            Bid=[r["bid"] for r in history],
            Ask=[r["ask"] for r in history],
        ),
        history,
        "Simulated order replay. Orders at the same price match oldest first. Gaps indicate an empty side. The audit trail includes each individual fill.",
        trades=book.fills,
        open_orders=book.rest,
        submitted=book.submitted,
        removed=book.removed,
        lot_check=check,
    )
