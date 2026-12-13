"""
Sync taken Copilot Clinic slots from your Outlook calendar into booked.json.

How it works (runs inside GitHub Actions, every 15 minutes):
  1. Reads agenda.json to work out the upcoming visit dates and the Clinic slots.
  2. Downloads your published Outlook calendar (availability only: no titles, no names).
     Bookings appointments land on that calendar, so a booked slot shows as busy.
  3. Marks a slot "taken" when a busy block overlaps it.
  4. Writes booked.json with times only. The workflow commits it if anything changed.

Settings (environment variables, set in the workflow file or as repo secrets):
  CAL_ICS_URL         required  the ICS link from Outlook "Publish a calendar" (keep it secret)
  TIMEZONE            optional  default America/Chicago
  MAX_BLOCK_MINUTES   optional  default 90. Longer events are ignored, so an all-afternoon
                                "AI Day at JPMC" block on your calendar doesn't close every slot.
  LOOKAHEAD_DAYS      optional  default 45
"""
import json, os, sys, urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ = ZoneInfo(os.environ.get("TIMEZONE", "America/Chicago"))
MAX_BLOCK = int(os.environ.get("MAX_BLOCK_MINUTES", "90"))
LOOKAHEAD = int(os.environ.get("LOOKAHEAD_DAYS", "45"))


def mins(hhmm):
    h, m = (hhmm or "0:0").split(":")
    return int(h) * 60 + int(m)


def visit_dates(a, today):
    """Same rules as assets/schedule.js: first date, repeat every N weeks, moves and cancels."""
    first = a.get("firstDate")
    if not first:
        return []
    start = date.fromisoformat(first)
    every = int(a.get("repeatWeeks") or 0)
    changes = {c["date"]: c.get("moveTo", "") for c in a.get("changes", [])}
    out, d, end = [], start, today + timedelta(days=LOOKAHEAD)
    while d <= end:
        iso = d.isoformat()
        moved = changes.get(iso, iso) if iso in changes else iso
        if moved:                                   # "" means cancelled
            md = date.fromisoformat(moved)
            if today <= md <= end:
                out.append(md)
        if not every:
            break
        d += timedelta(weeks=every)
    return sorted(set(out))


def busy_blocks(ics_bytes, start, end):
    cal = icalendar.Calendar.from_ical(ics_bytes)
    blocks = []
    for ev in recurring_ical_events.of(cal).between(start, end):
        if str(ev.get("TRANSP", "")).upper() == "TRANSPARENT":      # shown as Free
            continue
        if str(ev.get("STATUS", "")).upper() == "CANCELLED":
            continue
        s, e = ev.get("DTSTART").dt, ev.get("DTEND").dt if ev.get("DTEND") else None
        if not isinstance(s, datetime):                              # all-day event
            continue
        s = s if s.tzinfo else s.replace(tzinfo=TZ)
        e = (e if e.tzinfo else e.replace(tzinfo=TZ)) if isinstance(e, datetime) else s + timedelta(minutes=30)
        if (e - s) > timedelta(minutes=MAX_BLOCK):
            continue
        blocks.append((s.astimezone(TZ), e.astimezone(TZ)))
    return blocks


def main():
    url = os.environ.get("CAL_ICS_URL", "").strip()
    if not url:
        sys.exit("CAL_ICS_URL is not set. Add it under Settings > Secrets and variables > Actions.")
    agenda = json.load(open(os.path.join(ROOT, "agenda.json"), encoding="utf-8"))
    c = agenda.get("clinic", {})
    length = max(5, int(c.get("slotMinutes") or 20))
    cs, ce = mins(c.get("start", "15:00")), mins(c.get("end", "17:00"))

    today = datetime.now(TZ).date()
    dates = visit_dates(agenda, today)
    taken = []
    if dates:
        req = urllib.request.Request(url, headers={"User-Agent": "ai-day-booked-sync"})
        ics = urllib.request.urlopen(req, timeout=30).read()
        lo = datetime.combine(dates[0], datetime.min.time(), TZ)
        hi = datetime.combine(dates[-1] + timedelta(days=1), datetime.min.time(), TZ)
        blocks = busy_blocks(ics, lo, hi)
        for d in dates:
            m = cs
            while m + length <= ce:
                s = datetime.combine(d, datetime.min.time(), TZ) + timedelta(minutes=m)
                e = s + timedelta(minutes=length)
                if any(bs < e and be > s for bs, be in blocks):
                    taken.append(f"{d.isoformat()}T{m // 60:02d}:{m % 60:02d}")
                m += length

    path = os.path.join(ROOT, "booked.json")
    try:
        old = json.load(open(path, encoding="utf-8")).get("taken", [])
    except Exception:
        old = None
    if old == taken:
        print(f"No change. {len(taken)} taken slot(s).")
        return
    json.dump({"taken": taken, "synced": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
              open(path, "w", encoding="utf-8"), indent=2)
    open(path, "a").write("\n")
    print(f"Updated booked.json: {len(taken)} taken slot(s): {', '.join(taken) or 'none'}")


if __name__ == "__main__":
    main()
