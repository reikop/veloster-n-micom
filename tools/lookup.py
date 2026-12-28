"""Look up public JSN data or check the published tables. No device or network access."""
import argparse
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read_table(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(test, message):
    if not test:
        raise ValueError(message)


def checked_id(value, digits, limit):
    number = int(value, 16)
    require(0 <= number <= limit and value == f"0x{number:0{digits}X}", f"Invalid ID {value}")


def check(receive, c7):
    keys = {(row["controller"], row["can_id"]) for row in receive}
    require(len(receive) == len(keys) == 195, "Duplicate or missing receive entry")
    require(len({can for _, can in keys}) == 188, "Unique CAN IDs")
    for row in receive:
        checked_id(row["can_id"], 3, 0x7FF)
        require(bool(row["c7"]) == (row["route"] == "periodic"), "C7 association")
        require((row["controller"] == "2") == (row["route"] != "unclassified"), "Route scope")
    require(Counter((r["controller"], r["buffer"]) for r in receive) == {
        ("0", "fixed"): 54, ("1", "fixed"): 6, ("2", "fixed"): 61, ("2", "shared"): 74,
    }, "Controller counts")
    require(Counter(r["route"] for r in receive) == {
        "periodic": 119, "transport": 14, "event": 2, "unclassified": 60,
    }, "Route counts")
    require(len(c7) == len({r["c7"] for r in c7}) == 120, "C7 number count")
    direct = {(r["can_id"], r["c7"]) for r in receive if r["c7"]}
    require(direct == {(r["can_id"], r["c7"]) for r in c7 if r["can_id"]}, "Direct routes")
    require([r["c7"] for r in c7 if not r["can_id"]] == ["0x3B"], "Separate buffer")
    for row in c7:
        checked_id(row["c7"], 2, 0xFF)
        require(0 <= int(row["bytes"]) <= 8, "Forwarded length")
        require(1 <= int(row["distinct_payloads"]) <= int(row["records"]), "Payload count")
    require(sum(int(r["records"]) for r in c7) == 115 * 136 + 29 == 15669, "C7 sample count")
    require(sum(int(r["distinct_payloads"]) > 1 for r in c7) == 25, "Variable payloads")
    print("OK  195 receive entries / 188 IDs / 119 direct routes / 120 C7 tags / 15,669 records")


def check_simulation(rows):
    variants = {"v1": 128, "v2": 224}
    cases = Counter()
    for row in rows:
        variant = row["variant"]
        nums = {k: int(v) for k, v in row.items() if k not in ("suite", "variant")}
        case = (row["suite"], nums["frames_per_s"], nums["service_us"],
                nums["cycles_per_instruction"], nums["stall_us"], variant)
        cases[case] += 1
        require(variant in variants and min(nums.values()) >= 0, "Invalid simulation row")
        require(nums["arrivals"] == 10 * nums["frames_per_s"], "Duration")
        require(nums["arrivals"] == nums["submitted"] + nums["dropped"] + nums["pending"],
                f"Frame accounting {case}")
        require(nums["pending"] <= nums["peak_queue"] <= variants[variant], "Queue bounds")
        require(nums["p95_us"] <= nums["max_us"], "Latency bounds")
    require(len(cases) == len(rows) == 110, "Duplicate or missing run")
    require(all(case[:-1] + (v,) in cases for case in cases for v in variants), "Unpaired run")
    require(Counter(r["suite"] for r in rows) == {"load": 80, "sensitivity": 16, "stalls": 14},
            "Suite counts")
    print("OK  55 paired scenarios / 110 rows / queue bounds and frame accounting")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--can", metavar="HEX", help="CAN ID in hexadecimal, e.g. 0x316")
    choice.add_argument("--c7", metavar="HEX", help="C7 tag in hexadecimal, e.g. 0x20")
    choice.add_argument("--check", action="store_true", help="validate the three tables")
    args = parser.parse_args()
    receive, c7 = read_table("receive.csv"), read_table("c7.csv")
    if args.check:
        check(receive, c7)
        check_simulation(read_table("simulation.csv"))
        return
    by_can = args.can is not None
    field, limit = ("can_id", 0x7FF) if by_can else ("c7", 0xFF)
    try:
        value = int(args.can if by_can else args.c7, 16)
    except ValueError:
        parser.error("expected a hexadecimal number")
    if not 0 <= value <= limit:
        parser.error(f"expected 0x0 through {limit:#x}")
    key = f"0x{value:03X}" if by_can else f"0x{value:02X}"
    found = False
    for name, table in [("receive", receive), ("c7", c7)]:
        for row in table:
            if row[field] == key:
                found = True
                print(name, " ".join(f"{k}={v or '-'}" for k, v in row.items()))
    if not found:
        print(f"{key} is absent from these tables. Physical bus presence is unknown.")


if __name__ == "__main__":
    main()
