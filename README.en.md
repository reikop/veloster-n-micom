# Veloster N head unit MICOM research

[한국어](README.md) · Korean-market JSN · six-speed manual · standard Gen5 navigation · 2026-12-28

This independent study traces how the head unit's microcontroller (MICOM) receives CAN messages and forwards selected data to Android. It combines static analysis, a short idle capture from the stock head unit, and host-side experiments.

**Two open questions** concern `0x3F0` (a possible e-LSD torque signal) and `0x555` (a possible low-side fuel pressure signal). Neither appears in the receive table or the direct C7 mapping studied here. The physical presence of either message on the CAN segment at this head unit remains unknown. See the [signal notes and independent references](docs/signals.md).

## Data and scope

| Table | What it contains |
|---|---|
| [receive.csv](data/receive.csv) | 195 controller registrations for 188 distinct IDs. Controller 2 has 135 registered IDs. Of these, 119 map directly to periodic C7 records, 14 enter transport processing and two feed change events. |
| [c7.csv](data/c7.csv) | Android-side counts for all 120 C7 tags. A separate buffer accounts for tag `0x3B`. The 10.027-second idle capture contains 691 transfer frames and 15,669 records. Repeated values can occur within a single group. |
| [simulation.csv](data/simulation.csv) | 55 matched scenarios for two experimental queue designs. Each row covers ten seconds. Time columns ending in `_us` use microseconds. Each arrival was submitted, dropped or still pending when the run ended. |

The observed unit ran V141.250902. Static analysis used the V141.260114 download. Both show MICOM version 293.230109. The installed flash contents have not been compared byte for byte.

## Offline lookup

Python 3.9 or later, standard library only. Both identifiers are hexadecimal. The checker validates the tables and accounting relationships.

```sh
python3 tools/lookup.py --can 0x316
python3 tools/lookup.py --c7 0x20
python3 tools/lookup.py --check
```

## Results and limits

The host experiment recovered 18,432 synthetic combinations of 2,048 standard Classic CAN IDs and data lengths 0–8. Continuous traffic can still cause losses before the interrupt handler or in the forwarding queue.

At 4,505 arrivals/s, 64 MHz, two cycles per instruction and 2 ms channel occupancy per packet, the 224-entry design submitted 45,006 records, dropped zero and ended with 44 pending. Raising the assumed cost to four cycles per instruction produced 282 queue drops. These are model results. Real CPU headroom, in-vehicle delivery, and recovery after a failed MICOM boot remain unverified.

The stock update path depends on serial communication with the MICOM. A working Android debug connection alone does not establish a recovery path. The experimental design has not been installed in the vehicle.

Detailed notes in Korean cover [architecture](docs/architecture.md), [signals](docs/signals.md), [timing and memory](docs/experiments.md), [boot and recovery](docs/recovery.md), and [column definitions](data/README.md).

Please share only anonymized observations in [issues](https://github.com/reikop/veloster-n-micom/issues). Keep firmware, device identifiers, VINs, raw logs and location data private. This repository distributes aggregate findings and an offline lookup tool.

## License

© 2026 reikop. Free for personal research and your own car. Selling, business use and redistribution are not permitted. See the [license](LICENSE) for the full terms. The manufacturer's firmware belongs to its owner and is not included here.
