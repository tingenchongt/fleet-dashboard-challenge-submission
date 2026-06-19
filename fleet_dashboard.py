#!/usr/bin/env python3
"""Generate a self-contained fleet dashboard HTML from fleet_status.csv."""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime
from html import escape
from pathlib import Path

CSV_PATH = Path(__file__).with_name("fleet_status.csv")
OUTPUT_PATH = Path(__file__).with_name("fleet_dashboard.html")

KNOWN_STATUSES = ("active", "idle", "offline", "low_battery")

STATUS_META = {
    "active": {"label": "Active", "color": "#16a34a", "bg": "#dcfce7"},
    "idle": {"label": "Idle", "color": "#ca8a04", "bg": "#fef9c3"},
    "offline": {"label": "Offline", "color": "#64748b", "bg": "#f1f5f9"},
    "low_battery": {"label": "Low Battery", "color": "#dc2626", "bg": "#fee2e2"},
    "maintenance": {"label": "Maintenance", "color": "#2563eb", "bg": "#dbeafe"},
    "unknown": {"label": "Unknown", "color": "#9333ea", "bg": "#f3e8ff"},
}

# Australia bounding box for SVG projection (with padding).
MAP_BOUNDS = {"min_lat": -44.5, "max_lat": -9.5, "min_lon": 112.5, "max_lon": 154.5}
MAP_WIDTH = 900
MAP_HEIGHT = 620

# Simplified Australia outlines (lon, lat), baked in for self-contained HTML.
# Source: public-domain world.geo.json — mainland + Tasmania as separate polygons.
AUSTRALIA_MAINLAND_OUTLINE = [
    (143.561811, -13.763656), (144.563714, -14.171176), (145.374724, -14.984976), (145.485260, -16.285672),
    (145.888904, -16.906926), (146.063674, -18.280073), (147.471082, -19.480723), (148.848414, -20.391210),
    (149.289420, -21.260511), (150.077382, -22.122784), (150.727265, -22.402405), (151.609175, -24.076256),
    (152.855197, -25.267501), (153.161949, -26.641319), (153.569469, -28.110067), (153.339095, -29.458202),
    (153.089602, -30.923642), (152.450002, -32.550003), (151.343972, -33.816023), (150.714139, -35.173460),
    (150.075212, -36.420206), (149.997284, -37.425261), (148.304622, -37.809061), (146.922123, -38.606532),
    (145.489652, -38.593768), (145.032212, -37.896188), (143.609974, -38.809465), (142.178330, -38.380034),
    (140.638579, -38.019333), (139.806588, -36.643603), (139.082808, -35.732754), (138.449462, -35.127261),
    (137.719170, -35.076825), (137.352371, -34.707339), (137.890116, -33.640479), (136.996837, -33.752771),
    (135.989043, -34.890118), (135.239218, -33.947953), (134.085904, -32.848072), (132.990777, -32.011224),
    (131.326331, -31.495803), (128.240938, -31.948489), (126.148714, -32.215966), (124.221648, -32.959487),
    (123.659667, -33.890179), (122.183064, -34.003402), (120.580268, -33.930177), (119.298899, -34.509366),
    (118.505718, -34.746819), (117.295507, -35.025459), (115.564347, -34.386428), (115.048616, -33.623425),
    (115.714674, -33.259572), (115.801645, -32.205062), (115.160909, -30.601594), (115.040038, -29.461095),
    (114.616498, -28.516399), (114.048884, -27.334765), (113.338953, -26.116545), (113.440962, -25.621278),
    (114.232852, -26.298446), (113.721255, -24.998939), (113.393523, -24.384764), (113.706993, -23.560215),
    (113.736552, -22.475475), (114.225307, -22.517488), (115.460167, -21.495173), (116.711615, -20.701682),
    (117.441545, -20.746899), (118.836085, -20.263311), (119.252494, -19.952942), (120.856220, -19.683708),
    (121.655138, -18.705318), (122.286624, -17.798603), (123.012574, -16.405200), (123.859345, -17.069035),
    (123.817073, -16.111316), (124.379726, -15.567060), (125.167275, -14.680396), (125.685796, -14.230656),
    (126.142823, -14.095987), (127.065867, -13.817968), (128.359690, -14.869170), (129.621473, -14.969784),
    (129.888641, -13.618703), (130.183506, -13.107520), (131.223495, -12.183649), (132.575298, -12.114041),
    (131.824698, -11.273782), (133.019561, -11.376411), (134.393068, -12.042365), (135.298491, -12.248606),
    (136.258381, -12.049342), (136.951620, -12.351959), (136.305407, -13.291230), (136.077617, -13.724278),
    (135.428664, -14.715432), (136.295175, -15.550265), (137.580471, -16.215082), (138.585164, -16.806622),
    (139.260575, -17.371601), (140.875463, -17.369069), (141.274095, -16.388870), (141.702183, -15.044921),
    (141.635520, -14.270395), (141.650920, -12.944688), (141.686990, -12.407614), (142.118488, -11.328042),
    (142.515260, -10.668186), (142.866763, -11.784707), (143.158632, -12.325656), (143.597158, -13.400422),
]

TASMANIA_OUTLINE = [
    (145.397978, -40.792549), (146.364121, -41.137695), (146.908584, -41.000546), (147.689259, -40.808258),
    (148.289068, -40.875438), (148.359865, -42.062445), (148.017301, -42.407024), (147.914052, -43.211522),
    (147.564564, -42.937689), (146.870343, -43.634597), (146.663327, -43.580854), (146.048378, -43.549745),
    (145.431930, -42.693776), (145.295090, -42.033610), (144.718071, -41.162552), (144.743755, -40.703975),
    (145.397978, -40.792549),
]

AUSTRALIA_LAND_OUTLINES = (AUSTRALIA_MAINLAND_OUTLINE, TASMANIA_OUTLINE)

# Major cities for map orientation (lat, lon, label).
CITY_LABELS = [
    (-31.95, 115.86, "Perth"),
    (-12.46, 130.84, "Darwin"),
    (-27.47, 153.03, "Brisbane"),
    (-33.87, 151.21, "Sydney"),
    (-37.81, 144.96, "Melbourne"),
    (-34.93, 138.60, "Adelaide"),
    (-42.88, 147.33, "Hobart"),
]


def parse_float(value: str) -> float | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def parse_int(value: str) -> int | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return int(float(value))
    except ValueError:
        return None


def parse_timestamp(value: str) -> datetime | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def normalize_status(raw: str) -> str:
    status = (raw or "").strip().lower()
    if status in STATUS_META:
        return status
    return "unknown"


def format_relative(delta_seconds: int) -> str:
    if delta_seconds < 0:
        return "in the future"
    if delta_seconds < 60:
        return "just now" if delta_seconds < 10 else f"{delta_seconds}s ago"
    minutes = delta_seconds // 60
    if minutes < 60:
        return f"{minutes}m ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h {minutes % 60}m ago" if minutes % 60 else f"{hours}h ago"
    days = hours // 24
    return f"{days}d {hours % 24}h ago" if hours % 24 else f"{days}d ago"


def project(lat: float, lon: float) -> tuple[float, float]:
    x = (lon - MAP_BOUNDS["min_lon"]) / (MAP_BOUNDS["max_lon"] - MAP_BOUNDS["min_lon"])
    y = (MAP_BOUNDS["max_lat"] - lat) / (MAP_BOUNDS["max_lat"] - MAP_BOUNDS["min_lat"])
    return x * MAP_WIDTH, y * MAP_HEIGHT


def outline_to_svg_path(outline: list[tuple[float, float]]) -> str:
    parts: list[str] = []
    for index, (lon, lat) in enumerate(outline):
        x, y = project(lat, lon)
        parts.append(f"{'M' if index == 0 else 'L'} {x:.1f} {y:.1f}")
    return " ".join(parts) + " Z"


def build_australia_path() -> str:
    paths = [outline_to_svg_path(outline) for outline in AUSTRALIA_LAND_OUTLINES if outline]
    return " ".join(paths)


def render_city_labels() -> str:
    labels: list[str] = []
    for lat, lon, name in CITY_LABELS:
        x, y = project(lat, lon)
        safe = escape(name)
        labels.append(
            f'<text class="city-label" x="{x:.1f}" y="{y + 14:.1f}" text-anchor="middle">{safe}</text>'
        )
    return "\n            ".join(labels)


def load_devices(path: Path) -> list[dict]:
    devices: list[dict] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            device_id = (row.get("device_id") or "").strip()
            name = (row.get("name") or "").strip() or "Unnamed device"
            status = normalize_status(row.get("status", ""))
            battery_raw = parse_int(row.get("battery_pct", ""))
            lat = parse_float(row.get("lat", ""))
            lon = parse_float(row.get("lon", ""))
            last_seen = parse_timestamp(row.get("last_seen", ""))
            location = (row.get("location") or "").strip() or "Unknown location"

            issues: list[str] = []
            if not device_id:
                issues.append("missing device ID")
            if lat is None or lon is None:
                issues.append("invalid coordinates")
            elif not (-90 <= lat <= 90 and -180 <= lon <= 180):
                issues.append("coordinates out of range")
            if battery_raw is None:
                issues.append("missing battery")
            elif battery_raw < 0 or battery_raw > 100:
                issues.append("battery out of range")
            if last_seen is None:
                issues.append("invalid timestamp")

            battery_display: str
            battery_pct: int | None
            if battery_raw is None:
                battery_display = "—"
                battery_pct = None
            elif battery_raw < 0:
                battery_display = f"{battery_raw}%"
                battery_pct = 0
            elif battery_raw > 100:
                battery_display = f"{battery_raw}%"
                battery_pct = 100
            else:
                battery_display = f"{battery_raw}%"
                battery_pct = battery_raw

            map_ready = lat is not None and lon is not None and -90 <= lat <= 90 and -180 <= lon <= 180
            map_x, map_y = project(lat, lon) if map_ready else (None, None)

            devices.append(
                {
                    "device_id": device_id or "UNKNOWN",
                    "name": name,
                    "status": status,
                    "status_label": STATUS_META[status]["label"],
                    "status_color": STATUS_META[status]["color"],
                    "status_bg": STATUS_META[status]["bg"],
                    "battery_raw": battery_raw,
                    "battery_pct": battery_pct,
                    "battery_display": battery_display,
                    "lat": lat,
                    "lon": lon,
                    "last_seen": last_seen.isoformat(sep=" ") if last_seen else None,
                    "location": location,
                    "issues": issues,
                    "map_ready": map_ready,
                    "map_x": map_x,
                    "map_y": map_y,
                }
            )
    return devices


def compute_reference_time(devices: list[dict]) -> datetime:
    """Use the latest non-future ping as the snapshot moment."""
    valid_times = [
        datetime.strptime(device["last_seen"], "%Y-%m-%d %H:%M:%S")
        for device in devices
        if device["last_seen"]
    ]
    if not valid_times:
        return datetime.now()
    now = datetime.now()
    current = [t for t in valid_times if t <= now]
    return max(current) if current else min(valid_times)


def enrich_devices(devices: list[dict], reference: datetime) -> None:
    for device in devices:
        if device["last_seen"]:
            seen = datetime.strptime(device["last_seen"], "%Y-%m-%d %H:%M:%S")
            delta = int((reference - seen).total_seconds())
            device["last_seen_relative"] = format_relative(delta)
            device["last_seen_future"] = delta < 0
            device["last_seen_seconds"] = max(delta, 0)
        else:
            device["last_seen_relative"] = "unknown"
            device["last_seen_future"] = False
            device["last_seen_seconds"] = None
        device["needs_attention"] = needs_attention(device)


def needs_attention(device: dict) -> bool:
    if device["issues"]:
        return True
    if device["status"] in ("low_battery", "offline"):
        return True
    return False


def device_sort_key(device: dict) -> tuple:
    status_order = {
        "low_battery": 0,
        "offline": 1,
        "unknown": 2,
        "maintenance": 3,
        "idle": 4,
        "active": 5,
    }
    stale = device.get("last_seen_seconds")
    stale_rank = stale if stale is not None else -1
    return (status_order.get(device["status"], 9), -stale_rank, device["device_id"])


def sort_devices_for_display(devices: list[dict]) -> list[dict]:
    return sorted(devices, key=device_sort_key)


def build_brief(summary: dict[str, int]) -> str:
    parts: list[str] = []
    if summary["low_battery"]:
        parts.append(f"<strong>{summary['low_battery']}</strong> low battery")
    if summary["offline"]:
        parts.append(f"<strong>{summary['offline']}</strong> offline")
    if summary["active"]:
        parts.append(f"<strong>{summary['active']}</strong> active")
    if summary["data_issues"]:
        parts.append(f"<strong>{summary['data_issues']}</strong> data errors")
    return " · ".join(parts) if parts else "All devices look healthy"


def render_attention_items(devices: list[dict]) -> str:
    urgent = [device for device in devices if device["needs_attention"]]
    if not urgent:
        return '<p class="attention-clear">All tracked devices are online with healthy batteries.</p>'
    items: list[str] = []
    for device in urgent[:8]:
        did = escape(device["device_id"])
        reason = escape(device["status_label"])
        if device["issues"]:
            reason = "Data issue"
        detail = escape(f"{device['battery_display']} · {device['last_seen_relative']}")
        items.append(
            f'<button type="button" class="attention-item" data-device-id="{did}">'
            f'<strong>{escape(device["name"])}</strong>'
            f'<span>{reason} · {detail} · {escape(device["location"])}</span></button>'
        )
    extra = len(urgent) - 8
    extra_html = f'<p class="attention-more">{extra} more in the device list below.</p>' if extra > 0 else ""
    return "".join(items) + extra_html


def build_summary(devices: list[dict]) -> dict[str, int]:
    summary = {status: 0 for status in KNOWN_STATUSES}
    summary["maintenance"] = 0
    summary["unknown"] = 0
    summary["data_issues"] = 0
    for device in devices:
        status = device["status"]
        if status in summary:
            summary[status] += 1
        else:
            summary["unknown"] += 1
        if device["issues"]:
            summary["data_issues"] += 1
    summary["total"] = len(devices)
    return summary


def render_marker(device: dict) -> str:
    if not device["map_ready"]:
        return ""
    did = escape(device["device_id"])
    title = escape(f"{device['name']} ({device['status_label']})")
    color = device["status_color"]
    x = device["map_x"]
    y = device["map_y"]
    return f"""
      <g class="marker" data-device-id="{did}" tabindex="0" role="button"
         aria-label="{title} at {escape(device['location'])}">
        <circle class="marker-halo" cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{color}" opacity="0.18"/>
        <circle class="marker-dot" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{color}" stroke="#fff" stroke-width="2"/>
      </g>"""


def render_device_row(device: dict) -> str:
    did = escape(device["device_id"])
    issues_html = ""
    if device["issues"]:
        issue_text = escape("; ".join(device["issues"]))
        issues_html = f'<span class="issue-badge" title="{issue_text}">!</span>'

    future_class = " future" if device.get("last_seen_future") else ""
    battery_class = ""
    if device["battery_pct"] is not None:
        if device["battery_pct"] <= 10:
            battery_class = " critical"
        elif device["battery_pct"] <= 25:
            battery_class = " low"

    urgent_class = " urgent" if device.get("needs_attention") else ""

    return f"""
      <tr class="device-row{urgent_class}" data-device-id="{did}" data-status="{escape(device['status'])}">
        <td><span class="status-pill" style="--pill-color:{device['status_color']};--pill-bg:{device['status_bg']}">{escape(device['status_label'])}</span></td>
        <td class="device-name">{issues_html}{escape(device['name'])}<div class="subtle">{did}</div></td>
        <td>{escape(device['location'])}</td>
        <td class="battery-cell{battery_class}">{escape(device['battery_display'])}</td>
        <td class="last-seen{future_class}">{escape(device['last_seen_relative'])}</td>
      </tr>"""


def build_html(devices: list[dict], summary: dict[str, int], reference: datetime) -> str:
    display_devices = sort_devices_for_display(devices)
    markers = "".join(render_marker(device) for device in display_devices)
    rows = "".join(render_device_row(device) for device in display_devices)
    snapshot = reference.strftime("%Y-%m-%d %H:%M:%S")
    devices_json = json.dumps(display_devices)
    australia_path = build_australia_path()
    city_labels = render_city_labels()
    brief = build_brief(summary)
    attention_html = render_attention_items(display_devices)
    attention_count = sum(1 for device in display_devices if device["needs_attention"])

    summary_cards = ""
    card_order = [
        ("active", "Active", "On the road"),
        ("idle", "Idle", "Parked / online"),
        ("offline", "Offline", "No recent ping"),
        ("low_battery", "Low Battery", "Needs charging"),
    ]
    for key, label, hint in card_order:
        meta = STATUS_META[key]
        count = summary.get(key, 0)
        summary_cards += f"""
        <article class="summary-card" data-status="{key}" style="--accent:{meta['color']};--accent-bg:{meta['bg']}">
          <div class="summary-count">{count}</div>
          <div class="summary-label">{label}</div>
          <div class="summary-hint">{hint}</div>
        </article>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fleet Dashboard — SolidGPS</title>
  <style>
    :root {{
      --bg: #0b1220;
      --panel: #121a2b;
      --panel-2: #182235;
      --border: #24324a;
      --text: #e5eefb;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --danger: #f87171;
      --shadow: 0 18px 50px rgba(0,0,0,.35);
      --radius: 16px;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: linear-gradient(180deg, #0a1020 0%, #111827 100%);
      color: var(--text);
      min-height: 100vh;
    }}
    header {{
      padding: 28px 32px 12px;
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: end;
      justify-content: space-between;
    }}
    h1 {{
      margin: 0;
      font-size: 1.75rem;
      letter-spacing: -0.02em;
    }}
    .subtitle {{
      color: var(--muted);
      margin-top: 6px;
      font-size: 0.95rem;
    }}
    .meta {{
      color: var(--muted);
      font-size: 0.9rem;
      text-align: right;
    }}
    main {{
      padding: 12px 32px 32px;
      display: grid;
      gap: 20px;
    }}
    .summary-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 14px;
    }}
    .summary-card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 16px;
      box-shadow: var(--shadow);
      border-top: 4px solid var(--accent);
      cursor: pointer;
      transition: transform .15s ease, border-color .15s ease;
    }}
    .summary-card:hover {{ transform: translateY(-2px); }}
    .summary-card.active-filter {{ outline: 2px solid var(--accent); }}
    .summary-count {{
      font-size: 2rem;
      font-weight: 700;
      line-height: 1;
      color: var(--accent);
    }}
    .summary-label {{ color: var(--muted); margin-top: 8px; font-size: 0.92rem; }}
    .summary-hint {{ color: var(--muted); margin-top: 4px; font-size: 0.78rem; opacity: 0.85; }}
    .brief-bar {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 18px;
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .attention-panel {{
      background: rgba(220, 38, 38, 0.08);
      border: 1px solid rgba(248, 113, 113, 0.35);
      border-radius: var(--radius);
      padding: 16px 18px;
    }}
    .attention-panel h2 {{
      margin: 0 0 12px;
      font-size: 1rem;
      color: #fecaca;
    }}
    .attention-items {{
      display: grid;
      gap: 8px;
    }}
    .attention-item {{
      display: block;
      width: 100%;
      text-align: left;
      background: rgba(15, 23, 42, 0.55);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      color: var(--text);
      cursor: pointer;
      font: inherit;
    }}
    .attention-item:hover {{ border-color: rgba(248, 113, 113, 0.55); }}
    .attention-item strong {{ display: block; margin-bottom: 2px; }}
    .attention-item span {{ color: var(--muted); font-size: 0.85rem; }}
    .attention-clear {{ margin: 0; color: #86efac; }}
    .attention-more {{ margin: 10px 0 0; color: var(--muted); font-size: 0.85rem; }}
    .layout {{
      display: grid;
      grid-template-columns: 1.15fr 1fr;
      gap: 20px;
      align-items: start;
    }}
    @media (max-width: 1100px) {{
      .layout {{ grid-template-columns: 1fr; }}
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow: hidden;
    }}
    .panel-header {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      padding: 16px 18px;
      border-bottom: 1px solid var(--border);
      background: var(--panel-2);
    }}
    .panel-header h2 {{
      margin: 0;
      font-size: 1.05rem;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    input[type="search"], select {{
      background: #0f172a;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 8px 12px;
      font: inherit;
    }}
    input[type="search"] {{ min-width: 220px; }}
    .map-wrap {{ padding: 16px; background: #0f172a; }}
    svg.map {{
      width: 100%;
      height: auto;
      display: block;
      border-radius: 12px;
      background: linear-gradient(180deg, #1a4f7a 0%, #0f2847 100%);
      border: 1px solid var(--border);
    }}
    .map-outline {{
      fill: rgba(226, 211, 181, 0.22);
      stroke: rgba(251, 191, 36, 0.55);
      stroke-width: 2;
    }}
    .city-label {{
      fill: rgba(148, 163, 184, 0.85);
      font-size: 11px;
      font-family: "Segoe UI", system-ui, sans-serif;
      pointer-events: none;
    }}
    .marker {{ cursor: pointer; }}
    .marker:hover .marker-dot, .marker:focus-visible .marker-dot {{
      r: 9;
      stroke-width: 3;
    }}
    .marker.selected .marker-dot {{
      stroke: #fff;
      stroke-width: 3;
      filter: drop-shadow(0 0 6px rgba(255,255,255,.8));
    }}
    .legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 16px;
      padding: 12px 18px 16px;
      color: var(--muted);
      font-size: 0.85rem;
    }}
    .legend-item {{ display: inline-flex; align-items: center; gap: 8px; }}
    .legend-swatch {{
      width: 11px;
      height: 11px;
      border-radius: 999px;
      display: inline-block;
    }}
    .table-wrap {{ max-height: 620px; overflow: auto; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.92rem;
    }}
    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      position: sticky;
      top: 0;
      background: var(--panel-2);
      z-index: 1;
      color: var(--muted);
      font-weight: 600;
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    tr.device-row {{ cursor: pointer; transition: background .12s ease; }}
    tr.device-row:hover, tr.device-row.selected {{ background: rgba(56,189,248,.08); }}
    tr.device-row.hidden {{ display: none; }}
    tr.device-row.urgent {{ border-left: 3px solid #f87171; }}
    .status-pill {{
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--pill-color);
      background: var(--pill-bg);
      white-space: nowrap;
    }}
    .device-name {{ font-weight: 600; }}
    .subtle {{ color: var(--muted); font-size: 0.78rem; margin-top: 3px; font-weight: 400; }}
    .battery-cell.critical {{ color: #fca5a5; font-weight: 700; }}
    .battery-cell.low {{ color: #fdba74; font-weight: 600; }}
    .last-seen.future {{ color: #fbbf24; }}
    .coords {{ color: var(--muted); font-size: 0.82rem; white-space: nowrap; }}
    .issue-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 18px;
      height: 18px;
      margin-right: 6px;
      border-radius: 999px;
      background: rgba(248,113,113,.18);
      color: #fca5a5;
      font-size: 0.75rem;
      font-weight: 700;
      vertical-align: middle;
    }}
    .footer-note {{
      color: var(--muted);
      font-size: 0.85rem;
      padding: 0 4px;
    }}
    .alert-banner {{
      margin: 0 32px 0;
      padding: 12px 16px;
      border-radius: 12px;
      background: rgba(248,113,113,.12);
      border: 1px solid rgba(248,113,113,.35);
      color: #fecaca;
      font-size: 0.92rem;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Fleet Dashboard</h1>
      <div class="subtitle">GPS fleet overview across Australia</div>
    </div>
    <div class="meta">
      <div><strong>{summary['total']}</strong> devices across Australia</div>
      <div>Data as of {escape(snapshot)}</div>
    </div>
  </header>
  <main>
    <p class="brief-bar">{brief}</p>

    <section class="summary-grid" aria-label="Fleet summary">
      {summary_cards}
      <article class="summary-card" data-status="all" style="--accent:#38bdf8;--accent-bg:#e0f2fe">
        <div class="summary-count">{summary['total']}</div>
        <div class="summary-label">Total Fleet</div>
        <div class="summary-hint">Click a card to filter</div>
      </article>
    </section>

    {"<section class='attention-panel' aria-label='Alerts'><h2>Alerts (" + str(attention_count) + ")</h2><div class='attention-items'>" + attention_html + "</div></section>" if attention_count else ""}

    <section class="layout">
      <div class="panel">
        <div class="panel-header">
          <h2>Map</h2>
          <div class="controls">
            <span class="subtle">Click a dot to find it in the list</span>
          </div>
        </div>
        <div class="map-wrap">
          <svg class="map" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}" role="img" aria-label="Map of Australia with fleet devices">
            <path class="map-outline" d="{australia_path}"/>
            {city_labels}
            {markers}
          </svg>
        </div>
        <div class="legend">
          {"".join(f'<span class="legend-item"><span class="legend-swatch" style="background:{meta["color"]}"></span>{meta["label"]}</span>' for key, meta in STATUS_META.items() if key != "unknown")}
        </div>
      </div>

      <div class="panel">
        <div class="panel-header">
          <h2>All devices</h2>
          <div class="controls">
            <input id="search" type="search" placeholder="Search vehicle, ID, city…" aria-label="Search devices">
            <select id="status-filter" aria-label="Filter by status">
              <option value="all">All statuses</option>
              <option value="low_battery">Low Battery</option>
              <option value="offline">Offline</option>
              <option value="active">Active</option>
              <option value="idle">Idle</option>
              <option value="maintenance">Maintenance</option>
            </select>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Status</th>
                <th>Vehicle</th>
                <th>Location</th>
                <th>Battery</th>
                <th>Last seen</th>
              </tr>
            </thead>
            <tbody id="device-rows">
              {rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>
    <p class="footer-note">Generated by fleet_dashboard.py · Self-contained HTML · No external dependencies</p>
  </main>
  <script>
    const devices = {devices_json};

    function selectDevice(deviceId) {{
      document.querySelectorAll('.marker, .device-row, .summary-card').forEach(el => el.classList.remove('selected', 'active-filter'));
      if (!deviceId) return;
      document.querySelectorAll(`[data-device-id="${{deviceId}}"]`).forEach(el => el.classList.add('selected'));
      const row = document.querySelector(`tr.device-row[data-device-id="${{deviceId}}"]`);
      if (row) row.scrollIntoView({{ block: 'nearest', behavior: 'smooth' }});
    }}

    document.querySelectorAll('.marker').forEach(marker => {{
      marker.addEventListener('click', () => selectDevice(marker.dataset.deviceId));
      marker.addEventListener('keydown', (event) => {{
        if (event.key === 'Enter' || event.key === ' ') {{
          event.preventDefault();
          selectDevice(marker.dataset.deviceId);
        }}
      }});
    }});

    document.querySelectorAll('tr.device-row').forEach(row => {{
      row.addEventListener('click', () => selectDevice(row.dataset.deviceId));
    }});

    document.querySelectorAll('.attention-item').forEach(item => {{
      item.addEventListener('click', () => selectDevice(item.dataset.deviceId));
    }});

    const searchInput = document.getElementById('search');
    const statusFilter = document.getElementById('status-filter');

    function applyFilters() {{
      const query = searchInput.value.trim().toLowerCase();
      const status = statusFilter.value;
      document.querySelectorAll('tr.device-row').forEach(row => {{
        const device = devices.find(d => d.device_id === row.dataset.deviceId);
        const haystack = [
          device?.device_id, device?.name, device?.location, device?.status_label
        ].join(' ').toLowerCase();
        const matchesQuery = !query || haystack.includes(query);
        const matchesStatus = status === 'all' || row.dataset.status === status;
        row.classList.toggle('hidden', !(matchesQuery && matchesStatus));
      }});
      document.querySelectorAll('.marker').forEach(marker => {{
        const device = devices.find(d => d.device_id === marker.dataset.deviceId);
        const haystack = [
          device?.device_id, device?.name, device?.location, device?.status_label
        ].join(' ').toLowerCase();
        const matchesQuery = !query || haystack.includes(query);
        const matchesStatus = status === 'all' || device?.status === status;
        marker.style.display = matchesQuery && matchesStatus ? '' : 'none';
      }});
    }}

    searchInput.addEventListener('input', applyFilters);
    statusFilter.addEventListener('change', applyFilters);

    document.querySelectorAll('.summary-card').forEach(card => {{
      card.addEventListener('click', () => {{
        const status = card.dataset.status;
        statusFilter.value = status;
        applyFilters();
        document.querySelectorAll('.summary-card').forEach(c => c.classList.remove('active-filter'));
        card.classList.add('active-filter');
      }});
    }});
  </script>
</body>
</html>
"""


def main() -> int:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else CSV_PATH
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else OUTPUT_PATH

    if not csv_path.exists():
        print(f"Error: CSV not found at {csv_path}", file=sys.stderr)
        return 1

    devices = load_devices(csv_path)
    reference = compute_reference_time(devices)
    enrich_devices(devices, reference)
    summary = build_summary(devices)
    html = build_html(devices, summary, reference)
    output_path.write_text(html, encoding="utf-8")
    print(f"Wrote {output_path} ({len(devices)} devices)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
