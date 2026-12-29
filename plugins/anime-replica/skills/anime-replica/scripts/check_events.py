"""Check recorded events, not image quality. See references/events.md for CSV fields."""
import argparse
import csv
import sys
from decimal import Decimal, DecimalException
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(raw):
    value = Decimal(raw)
    require(value.is_finite(), f"non-finite value: {raw}")
    return value


def records(args, fields):
    """Keep independent runs separate. A requested but absent run must not pass."""
    groups = {name: [] for name in args.takes}
    require(len(groups) == len(args.takes), "duplicate take selection")
    with args.csv.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        header = reader.fieldnames or []
        require(len(set(header)) == len(header), "duplicate columns")
        missing = fields.union({"take"}) - set(header)
        require(not missing, "missing columns: " + ", ".join(sorted(missing)))
        for row in reader:
            require(None not in row and None not in row.values() and row["take"].strip(),
                    f"malformed CSV at line {reader.line_num}")
            if row["take"] in groups:
                groups[row["take"]].append(row)
    for take, rows in groups.items():
        require(rows, f"missing take: {take}")
    return groups


def hits(args):
    moves = {}
    for spec in args.moves:
        seq, beats = spec.split("=", 1)
        require(seq.strip() and seq not in moves, f"invalid or duplicate move: {seq}")
        values = [int(x) for x in beats.split(",")]
        require(values[0] > 0 and values == sorted(set(values)), f"invalid beat order: {spec}")
        moves[seq] = values
    plan = [(seq, beat) for seq, beats in moves.items() for beat in beats]
    fields = {"seq", "beat", "server_tick", "damage", "remaining_hp"}
    initial = number(args.hp)
    require(initial > 0, "initial HP must be positive")
    if args.max_gain is not None:
        require(args.max_gain >= 0, "negative gain limit")
        fields.add("gain")

    for take, rows in records(args, fields).items():
        hp = initial
        tick = Decimal("-Infinity")
        gains = dict.fromkeys(moves, 0)
        target = rows[0].get("target")
        for i, (seq, beat) in enumerate(plan):
            key = f"{seq}/{beat}"
            require(i < len(rows), f"{take}: missing {key}")
            row = rows[i]
            require((row["seq"], int(row["beat"])) == (seq, beat),
                    f"{take}: expected {key}, got {row['seq']}/{row['beat']}")
            if target is not None:
                require(target.strip() and row["target"] == target, f"{take}: {key} target changed")
            now = number(row["server_tick"])
            require(now >= tick, f"{take}: {key} time reversed")
            tick = now
            amount, after = number(row["damage"]), number(row["remaining_hp"])
            require(amount > 0 and 0 <= after < hp and abs(hp - after - amount) <= Decimal("0.0001"),
                    f"{take}: {key} HP mismatch ({hp:g} -> {after:g}, damage {amount:g})")
            hp = after
            if args.max_gain is not None:
                gain = int(row["gain"])
                require(gain >= 0, f"{take}: {key} negative gain")
                gains[seq] += gain
                require(gains[seq] <= args.max_gain, f"{take}: {key} gain exceeded")
        require(len(rows) == len(plan), f"{take}: unexpected hits after {key}")
        gain_status = "gain unchecked" if args.max_gain is None else f"gain per move {gains}"
        print(f"{take}: {len(plan)} hits, {hp:g} HP, {gain_status}")


def gaps(args):
    windows = []
    for start, end, low, high in args.gap:
        lo, hi = number(low), number(high)
        require(start.strip() and end.strip() and start != end and lo <= hi,
                f"invalid window: {start} -> {end} [{low}, {high}]")
        windows.append((start, end, lo, hi))
    for take, rows in records(args, {"event", "tick"}).items():
        times = {}
        for row in rows:
            name = row["event"]
            require(name.strip() and name not in times, f"{take}: empty or duplicate {name}")
            times[name] = number(row["tick"])
        for start, end, lo, hi in windows:
            for name in (start, end):
                require(name in times, f"{take}: missing {name}")
            span = times[end] - times[start]
            result = f"{take}: {start} -> {end} = {span:g}"
            require(lo <= span <= hi, f"{result} outside [{lo:g}, {hi:g}]")
            print(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for operation, help_text in ((hits, "net HP drops on a single controlled target"),
                                 (gaps, "time differences on the same clock")):
        cmd = commands.add_parser(operation.__name__, help=help_text)
        cmd.set_defaults(run=operation)
        cmd.add_argument("csv", type=Path)
        cmd.add_argument("--takes", nargs="+", required=True, help="explicit recording IDs")
        if operation is hits:
            cmd.add_argument("--hp", required=True, help="starting health for each take")
            cmd.add_argument("--moves", nargs="+", required=True, help="ordered SEQ=BEAT[,BEAT...]")
            cmd.add_argument("--max-gain", type=int, help="maximum total gain per move, needs gain column")
        else:
            cmd.add_argument("--gap", action="append", nargs=4, required=True,
                             metavar=("START", "END", "MIN", "MAX"), help="inclusive limits, repeatable")
    args = parser.parse_args()
    try:
        args.run(args)
    except (ValueError, DecimalException, csv.Error, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("OK: selected records only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
