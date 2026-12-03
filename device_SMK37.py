# name=M-VAVE SMK-37 Pro
# url=https://github.com/anilalperoner/fl-studio-smk37
# SPDX-License-Identifier: MPL-2.0
# Copyright (C) 2026 Anıl Öner
"""FL Studio controller script for the M-VAVE SMK-37 Pro (stock firmware).

  faders 1-4        mixer tracks 1-4 (FADER BANK: 5-8, 9-12 ...)
  K1, K2            the selected channel's volume and pan
  K3-K8             the selected channel's plugin, parameters 1-6
  < >               the previous / next channel
  PLAY, REC, SEQ    play/pause, record, stop
  keys, pads        notes to the selected channel (select an FPC for the pads); the wheels as they come

What each control sends comes from a measurement (smk37-midi-map); tools/make_map.py writes it into MAP below. A
control the map does not know, and every note, goes to FL Studio as it came."""
import channels
import mixer
import plugins
import transport
import ui

# BEGIN MAP (written by tools/make_map.py; hand edits are kept until the next run)
MAP_SOURCE = "none: waiting for the first measurement (smk37-midi-map)"
MAP = {}   # (kind 'cc' or 'note', MIDI channel 0-15, number) -> (control id, low, high)
# END MAP

FADERS = ("F1", "F2", "F3", "F4")
PARAM_KNOBS = ("K3", "K4", "K5", "K6", "K7", "K8")
state = {"bank": 0, "hint": False, "last": {}}


def norm(v, lo, hi):
    return 0.0 if hi <= lo else min(1.0, max(0.0, (v - lo) / float(hi - lo)))


def hint(text):
    try:
        ui.setHintMsg(text)
    except Exception:
        pass


def OnInit():
    if not MAP:
        hint("SMK-37: no map yet: notes and CCs pass through as they come")


def pressed(cid, value, lo, hi):
    """a button: act on the press only (high value), not on the release"""
    was = state["last"].get(cid, lo)
    state["last"][cid] = value
    return value > (lo + hi) / 2.0 and was <= (lo + hi) / 2.0


def act(cid, value, lo, hi):
    """one mapped control moved; True when it was used"""
    x = norm(value, lo, hi)
    ch = channels.selectedChannel()
    if cid in FADERS:
        track = 1 + state["bank"] * 4 + FADERS.index(cid)
        mixer.setTrackVolume(track, x)
        return True
    if cid == "K1":
        channels.setChannelVolume(ch, x)
        return True
    if cid == "K2":
        channels.setChannelPan(ch, x * 2.0 - 1.0)
        return True
    if cid in PARAM_KNOBS:
        p = PARAM_KNOBS.index(cid)
        if plugins.isValid(ch) and p < plugins.getParamCount(ch):
            plugins.setParamValue(x, p, ch)
            hint(plugins.getParamName(p, ch) + ": " + str(int(x * 100)) + "%")
            return True
        return False
    if cid.startswith("B:"):
        if not pressed(cid, value, lo, hi):
            return True                      # the release of a mapped button: used, nothing to do
        b = cid[2:]
        if b == "PLAY":
            transport.start()
        elif b == "REC":
            transport.record()
        elif b == "SEQ":
            transport.stop()
        elif b == "FADER BANK":
            state["bank"] = (state["bank"] + 1) % 4
            hint("SMK-37 faders: mixer " + str(1 + state["bank"] * 4) + "-" + str(4 + state["bank"] * 4))
        elif b in ("<", ">"):
            n = channels.channelCount()
            if n:
                channels.selectOneChannel((ch + (1 if b == ">" else -1)) % n)
        else:
            return False                     # a button the script gives no job: FL Studio gets it
        return True
    return False


def handle(event, kind):
    hit = MAP.get((kind, event.status & 0x0F, event.data1))
    if hit and act(hit[0], event.data2, hit[1], hit[2]):
        event.handled = True


def OnControlChange(event):
    handle(event, "cc")


def OnNoteOn(event):
    hit = MAP.get(("note", event.status & 0x0F, event.data1))
    if hit and hit[0].startswith("B:"):      # only buttons that send notes; keys and pads play
        handle(event, "note")


def OnNoteOff(event):
    hit = MAP.get(("note", event.status & 0x0F, event.data1))
    if hit and hit[0].startswith("B:"):
        state["last"][hit[0]] = hit[1]
        event.handled = True
