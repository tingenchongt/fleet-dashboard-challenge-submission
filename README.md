# Fleet Dashboard Challenge

SolidGPS technical challenge submission by Ting En Chong Ting.

A Python script reads `fleet_status.csv` and generates a single self-contained `fleet_dashboard.html` — a fleet map and device list you can open in any browser with zero setup.

## Quick Start

```bash
python fleet_dashboard.py
```

Open `fleet_dashboard.html` in your browser. No install, no API keys, no internet required.

## Files

| File | Description |
|------|-------------|
| `fleet_dashboard.py` | Generator script |
| `fleet_dashboard.html` | Generated dashboard (open this) |
| `fleet_status.csv` | Input data — 35 GPS trackers across Australia |

## Dashboard Features

- **Map** — each device plotted at its GPS location, colour-coded by status (mainland + Tasmania)
- **Device list** — status, battery level, time since last seen, location
- **Summary** — total count per status (active / idle / offline / low battery)
- **Alerts** — low-battery, offline, and bad-data devices listed first

## Requirements

| Rule | How this project meets it |
|------|---------------------------|
| **Python standard library only** | Uses only `csv`, `json`, `datetime`, `html`, `pathlib`, `sys` — no pandas, folium, requests, or other third-party packages |
| **One script → one output file** | `fleet_dashboard.py` reads the CSV and writes `fleet_dashboard.html` |
| **Runs in under 30 seconds** | Completes in under 1 second on a typical machine |
| **Self-contained HTML** | All CSS, JavaScript, and SVG map are embedded inline — no external files, CDN links, or network requests |

## Regenerate the output

```bash
python fleet_dashboard.py
# Optional: custom paths
python fleet_dashboard.py fleet_status.csv fleet_dashboard.html
```

---

## My Approach

### How you used AI to complete this task

I used Cursor and Claude to work through this challenge efficiently. First, I had AI read the brief and inspect `fleet_status.csv` for edge cases (missing coordinates, invalid batteries, future timestamps on rows TRK031–TRK035). AI helped scaffold the Python script and HTML layout quickly, but I reviewed every requirement stdlib only, one output file, self-contained HTML and fixed issues myself, including a bug where a future timestamp made every device show the wrong "last seen" time. AI sped up drafting; I owned the logic, testing, and final output.

### What colour/status logic you chose and why

| Status | Colour | Why |
|--------|--------|-----|
| **Active** | Green `#16a34a` | On the road, healthy — no action needed |
| **Idle** | Amber `#ca8a04` | Online but parked — monitor, not urgent |
| **Offline** | Grey `#64748b` | No recent ping — investigate |
| **Low battery** | Red `#dc2626` | Charge before the tracker dies |
| **Maintenance** | Blue `#2563eb` | Planned downtime (extra CSV status) |

Battery text turns orange below 25% and red below 10%. Devices with bad data get a **!** badge and are excluded from the map if coordinates are invalid.

### One thing you would add if this were a real product

Live alerts and auto-refresh. This dashboard is a static snapshot from CSV. In production, I'd connect to a live GPS API, auto-refresh the dashboard, and push notifications when a vehicle goes offline or hits low battery so fleet managers get warned before a tracker goes dark, not after.
