"""Check the published simulation table. No device or network access."""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def require(test, message):
    if not test:
        raise ValueError(message)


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


if __name__ == "__main__":
    with (DATA / "simulation.csv").open(encoding="utf-8", newline="") as stream:
        check_simulation(list(csv.DictReader(stream)))
