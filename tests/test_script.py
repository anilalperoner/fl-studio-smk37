#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""The FL Studio script without FL Studio: stand-in modules (mixer, channels, plugins, transport, ui) record the
calls; a made-up measurement (not a real map) goes through tools/make_map.py into a copy of the script, which is
then fed made-up MIDI events."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
calls = []
fails = 0


def check(what, ok):
    global fails
    print(f"{what:<64} {'ok' if ok else 'FAIL'}")
    fails += not ok


def stub(name, **funcs):
    m = types.ModuleType(name)
    for f, ret in funcs.items():
        setattr(m, f, (lambda f, ret: lambda *a, **k: (calls.append((name + "." + f,) + a), ret)[1])(f, ret))
    sys.modules[name] = m


stub("mixer", setTrackVolume=None)
stub("channels", selectedChannel=2, setChannelVolume=None, setChannelPan=None, channelCount=5, selectOneChannel=None)
stub("plugins", isValid=True, getParamCount=10, setParamValue=None, getParamName="Cutoff")
stub("transport", start=None, stop=None, record=None)
stub("ui", setHintMsg=None)


class Ev:
    def __init__(self, status, d1, d2):
        self.status, self.data1, self.data2, self.handled = status, d1, d2, False


def load(path):
    spec = importlib.util.spec_from_file_location("dev" + str(len(calls)), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# 1. as shipped: no map, everything passes
d = load(os.path.join(ROOT, "device_SMK37.py"))
d.OnInit()
e = Ev(0xB0, 21, 100)
d.OnControlChange(e)
check("no map: a CC passes to FL Studio", not e.handled)
check("no map: a hint says so", any(c[0] == "ui.setHintMsg" for c in calls))

# 2. a made-up measurement through make_map
made_up = {"label": "test", "firmware": "made-up", "date": "2026-12-03", "controls": {
    **{f"K{k}": [{"type": "control_change", "channel": 0, "number": 20 + k, "count": 9, "min": 0, "max": 127}]
       for k in range(1, 9)},
    **{f"F{f}": [{"type": "control_change", "channel": 0, "number": 40 + f, "count": 9, "min": 0, "max": 127}]
       for f in range(1, 5)},
    "P1": [{"type": "note_on", "channel": 9, "number": 36, "count": 2, "min": 30, "max": 120}],
    "MOD": [{"type": "control_change", "channel": 0, "number": 1, "count": 3, "min": 0, "max": 127}],
    "B:PLAY": [{"type": "control_change", "channel": 0, "number": 118, "count": 2, "min": 0, "max": 127}],
    "B:FADER BANK": [{"type": "control_change", "channel": 0, "number": 119, "count": 2, "min": 0, "max": 127}],
    "B:>": [{"type": "note_on", "channel": 0, "number": 100, "count": 1, "min": 127, "max": 127}],
    "B:ARP": [{"type": "control_change", "channel": 0, "number": 21, "count": 1, "min": 127, "max": 127}],
    "B:GLOBE": [],
}}
with tempfile.TemporaryDirectory() as tmp:
    j = os.path.join(tmp, "m.json")
    json.dump(made_up, open(j, "w"))
    dev = os.path.join(tmp, "device_SMK37.py")
    shutil.copy(os.path.join(ROOT, "device_SMK37.py"), dev)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_map.py"), j, dev], capture_output=True,
                       text=True)
    check("make_map: runs", r.returncode == 0)
    check("make_map: a button on K1's CC is left out, with a warning", "B:ARP sends the same as K1" in r.stdout)
    d = load(dev)
    check("make_map: 12 knobs/faders + 3 buttons", len(d.MAP) == 15)
    check("make_map: pads and the mod wheel are not in the map", ("note", 9, 36) not in d.MAP and
          ("cc", 0, 1) not in d.MAP)
    check("make_map: the source line names the measurement", "made-up" in d.MAP_SOURCE)
    r2 = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_map.py"), j, dev], capture_output=True,
                        text=True)
    check("make_map: a second run gives the same file", r2.returncode == 0 and load(dev).MAP == d.MAP)

    def send(status, d1, d2, fn="OnControlChange"):
        calls.clear()
        e = Ev(status, d1, d2)
        getattr(d, fn)(e)
        return e, list(calls)

    e, c = send(0xB0, 41, 127)
    check("F1 -> mixer track 1 at full", e.handled and ("mixer.setTrackVolume", 1, 1.0) in c)
    e, c = send(0xB0, 44, 0)
    check("F4 -> mixer track 4", ("mixer.setTrackVolume", 4, 0.0) in c)
    e, c = send(0xB0, 21, 127)
    check("K1 -> the selected channel's volume", ("channels.setChannelVolume", 2, 1.0) in c)
    e, c = send(0xB0, 22, 0)
    check("K2 -> pan, left", ("channels.setChannelPan", 2, -1.0) in c)
    e, c = send(0xB0, 23, 127)
    check("K3 -> plugin parameter 1 of the selected channel", ("plugins.setParamValue", 1.0, 0, 2) in c)
    e, c = send(0xB0, 1, 64)
    check("the mod wheel passes", not e.handled)
    e, c = send(0x99, 36, 100, "OnNoteOn")
    check("a pad's note passes (it plays)", not e.handled)
    e, c = send(0xB0, 118, 127)
    check("PLAY pressed -> transport.start", ("transport.start",) in c and e.handled)
    e, c = send(0xB0, 118, 0)
    check("PLAY released -> nothing more", ("transport.start",) not in c and e.handled)
    e, c = send(0xB0, 119, 127)
    send(0xB0, 119, 0)
    e, c = send(0xB0, 41, 127)
    check("FADER BANK -> F1 drives mixer track 5", ("mixer.setTrackVolume", 5, 1.0) in c)
    e, c = send(0x90, 100, 127, "OnNoteOn")
    check("> (a note button) -> the next channel", ("channels.selectOneChannel", 3) in c and e.handled)
    e, c = send(0xB1, 41, 127)
    check("the same CC on another MIDI channel is not mapped", not e.handled)

print("all passed" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
