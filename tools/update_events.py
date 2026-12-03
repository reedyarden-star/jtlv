#!/usr/bin/env python3
"""Rewrite the events list in index.html from events.json.

events.json:
  {"tickchak": [{"eid": 118294, "title": "...", "start": "2026-12-04T19:00", "price": 149}],
   "coming":   [{"title": "...", "date": "2026-12-09"}]}
"tickchak" = events on sale in the JTLV Tickchak account (public page: https://tickchak.co.il/<eid>).
"coming"   = announced events with no ticket page yet.
Past events are dropped. Run from the repo root: python3 tools/update_events.py
"""
import json, sys, html
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ROW = "display: flex; flex-wrap: wrap; align-items: center; gap: 8px 24px; padding: 18px 0; border-bottom: 1px solid #33225F; text-decoration: none; color: #F2EFE8"
D = '<span style="flex: none; width: 170px; font-family: \'Space Mono\', monospace; font-size: 14px; font-weight: 700; color: #D4FF3A; text-transform: uppercase">%s</span>'
T = '<span style="flex: 1 1 260px; font-family: Anton, Impact, sans-serif; font-size: 30px; text-transform: uppercase; line-height: 1.05">%s</span>'
ON = '<span style="font-family: \'Space Mono\', monospace; font-size: 13px; font-weight: 700; text-transform: uppercase; background: #D4FF3A; color: #14092E; padding: 8px 12px">%s</span>'
SOON = '<span style="font-family: \'Space Mono\', monospace; font-size: 13px; font-weight: 700; text-transform: uppercase; border: 1px solid #6B5AA8; color: #B9AEE0; padding: 7px 11px">Tickets soon</span>'
BTN = '<a href="%s"%s style="background: #D4FF3A; color: #14092E; font-family: \'Space Mono\', monospace; font-weight: 700; text-transform: uppercase; font-size: 15px; letter-spacing: 0.06em; text-decoration: none; padding: 18px 28px">%s</a>'
NEW = ' target="_blank" rel="noopener"'

def day(d): return d.strftime("%a %d %b")

def render(ev, now):
    tick = []
    for e in ev.get("tickchak", []):
        s = datetime.fromisoformat(e["start"])
        if s + timedelta(hours=4) >= now: tick.append((s, e))
    tick.sort(key=lambda x: x[0])
    taken = {s.date() for s, _ in tick}
    coming = []
    for e in ev.get("coming", []):
        d = datetime.fromisoformat(e["date"]).date()
        if d >= now.date() and d not in taken: coming.append((d, e))
    coming.sort(key=lambda x: x[0])
    rows = []
    for s, e in tick:
        p = e.get("price")
        label = "Free · RSVP →" if p in (0, "0", None) else "Tickets ₪%s →" % (int(p) if float(p) == int(float(p)) else p)
        rows.append('<a href="https://tickchak.co.il/%d"%s style="%s">\n%s\n%s\n%s\n</a>' % (int(e["eid"]), NEW, ROW, D % (day(s) + " · " + s.strftime("%H:%M")), T % html.escape(e["title"]), ON % label))
    for d, e in coming:
        rows.append('<div style="%s">\n%s\n%s\n%s\n</div>' % (ROW, D % day(d), T % html.escape(e["title"]), SOON))
    if not rows:
        rows.append('<div style="%s">\n%s\n%s\n</div>' % (ROW, D % "Soon", T % "New events are on the way. Join the WhatsApp group to hear first."))
    btn = BTN % ("https://tickchak.co.il/%d" % int(tick[0][1]["eid"]), NEW, "Tickets for " + day(tick[0][0])) if tick else BTN % ("#connect", "", "Get event updates")
    return "\n".join(rows), btn

def swap(t, name, body):
    a, z = "<!--%s:START-->" % name, "<!--%s:END-->" % name
    i, j = t.index(a) + len(a), t.index(z)
    return t[:i] + "\n" + body + "\n" + t[j:]

if __name__ == "__main__":
    now = datetime.now(ZoneInfo("Asia/Jerusalem")).replace(tzinfo=None)
    ev = json.load(open("events.json"))
    t = open("index.html", encoding="utf-8").read()
    rows, btn = render(ev, now)
    n = swap(swap(t, "EVENTS", rows), "EVBTN", btn)
    if n != t:
        open("index.html", "w", encoding="utf-8").write(n); print("index.html updated")
    else: print("no change")
