#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
# Copyright (C) 2026 Anıl Öner
"""Writes the MAP of device_SMK37.py from a smk37-midi-map measurement.
  python3 tools/make_map.py path/to/smk37-midi-map/maps/stock-v016.json [device_SMK37.py]
Each control takes the message it sent most (a CC, or a note for a button); keys, pads and the wheels are left out
(FL Studio plays and reads them itself). Two controls on one message: the second is left out, with a warning."""
import json
import os
import re
import sys

USED = ("F1", "F2", "F3", "F4", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8")


def entries(data):
    out, seen, warn = {}, {}, []
    for cid, rows in data["controls"].items():
        if cid not in USED and not cid.startswith("B:"):
            continue
        rows = [r for r in rows if r["type"] in ("control_change", "note_on")]
        if not rows:
            continue
        r = max(rows, key=lambda r: r["count"])
        kind = "cc" if r["type"] == "control_change" else "note"
        if kind == "note" and not cid.startswith("B:"):
            warn.append(f"{cid} sends notes: left out")
            continue
        key = (kind, r["channel"], r["number"])
        lo, hi = (r["min"], r["max"]) if r["min"] != r["max"] else (0, 127)
        if cid.startswith("B:"):
            lo, hi = 0, 127
        if key in seen:
            warn.append(f"{cid} sends the same as {seen[key]} ({kind} {r['number']} ch{r['channel'] + 1}): left out")
            continue
        seen[key] = cid
        out[key] = (cid, lo, hi)
    return out, warn


def render(data, out):
    lines = ["# BEGIN MAP (written by tools/make_map.py; hand edits are kept until the next run)",
             f"MAP_SOURCE = {json.dumps(data.get('label', '?') + ' · ' + (data.get('firmware') or '?') + ' · ' + data.get('date', ''))}",
             "MAP = {"]
    for key in sorted(out, key=lambda k: (out[k][0][:2], out[k][0])):
        cid, lo, hi = out[key]
        lines.append(f"    ({key[0]!r}, {key[1]}, {key[2]}): ({cid!r}, {lo}, {hi}),")
    lines += ["}", "# END MAP"]
    return "\n".join(lines)


def main(argv):
    if not argv or len(argv) > 2:
        print(__doc__)
        return 2
    data = json.load(open(argv[0], encoding="utf-8"))
    dev = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "device_SMK37.py")
    src = open(dev, encoding="utf-8").read()
    out, warn = entries(data)
    new, n = re.subn(r"# BEGIN MAP.*?# END MAP", lambda m: render(data, out), src, flags=re.S)
    if n != 1:
        print("no '# BEGIN MAP' ... '# END MAP' block in", dev)
        return 1
    open(dev, "w", encoding="utf-8").write(new)
    for w in warn:
        print("!", w)
    print(f"{len(out)} controls mapped into {dev}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
