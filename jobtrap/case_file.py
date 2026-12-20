"""Case file export in JSON, self-contained HTML, and STIX 2.1 (Day 4, report P5 & P6)."""
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from stix2 import Bundle, EmailAddress, Identity, Indicator, Note, ObservedData, Relationship, Report, URL

_PRODUCER_ID = Identity(
    name="JobTrap Trace (Air University NCSA)",
    identity_class="organization",
    description="Academic research tool for triaging suspected fake overseas-job and migration operations.",
)


def build_case_data(
    group: dict[str, Any],
    ads_by_id: dict[str, dict[str, Any]],
    review: dict[str, Any] | None = None,
    audit_log: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble a structured case record for one candidate operation group."""
    ad_records = [ads_by_id[aid] for aid in group["ad_ids"] if aid in ads_by_id]
    risk_scores = [int((r.get("risk") or {}).get("score", 0)) for r in ad_records]
    schemes = Counter((r.get("scheme") or {}).get("type", "none") for r in ad_records)
    beoe_statuses = Counter((r.get("beoe") or {}).get("status", "unknown") for r in ad_records)

    return {
        "group_id": group["group_id"],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "disclaimer": "Risk indicators only for human investigator review — never a legal verdict.",
        "summary": {
            "ad_count": len(ad_records),
            "max_risk_score": max(risk_scores) if risk_scores else 0,
            "avg_risk_score": round(sum(risk_scores) / len(risk_scores), 1) if risk_scores else 0.0,
            "scheme_counts": dict(schemes),
            "beoe_status_counts": dict(beoe_statuses),
            "selectors": group.get("selectors", []),
        },
        "review": review or {"status": "unreviewed", "reviewer": None, "time": None},
        "audit_log": audit_log or [],
        "links": [
            {
                "ad_id": e["ad_node"].removeprefix("ad:"),
                "target": e["target_node"],
                "kind": e["kind"],
                "reason": e["reason"],
                "similarity": e.get("similarity", 1.0),
                "weight": e.get("weight", 1.0),
            }
            for e in group.get("edges", [])
        ],
        "ads": [
            {
                "ad_id": r["ad_id"],
                "sha256": r.get("sha256"),
                "source": r.get("source"),
                "platform": r.get("platform"),
                "posted_at": r.get("posted_at"),
                "kind": r.get("kind"),
                "phash": r.get("phash"),
                "risk": r.get("risk"),
                "scheme": r.get("scheme"),
                "beoe": r.get("beoe"),
                "extracted": r.get("extracted"),
                "text": r.get("text", ""),
            }
            for r in ad_records
        ],
    }


def export_case_json(case_data: dict[str, Any], out_path: Path | None = None) -> str:
    payload = json.dumps(case_data, indent=2, ensure_ascii=False)
    if out_path is not None:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
    return payload


def export_case_html(case_data: dict[str, Any], out_path: Path | None = None) -> str:
    esc = html.escape
    s = case_data["summary"]
    rev = case_data["review"]
    sel_items = "".join(f"<li><code>{esc(sel)}</code></li>" for sel in s["selectors"])
    link_rows = "".join(
        f"<tr><td>{esc(l['ad_id'])}</td><td><code>{esc(l['target'])}</code></td>"
        f"<td>{esc(l['reason'])}</td><td>{l['similarity']}</td></tr>"
        for l in case_data["links"]
    )
    ad_blocks = []
    for ad in case_data["ads"]:
        risk = ad.get("risk") or {}
        flags = ", ".join(f"{f['name']} (+{f['weight']})" for f in risk.get("flags", []))
        scheme = ad.get("scheme") or {}
        beoe = (ad.get("beoe") or {}).get("status", "")
        ad_blocks.append(
            f"<div class='ad'><h4>{esc(ad['ad_id'])} ({esc(str(ad.get('platform') or ''))}, {esc(str(ad.get('kind') or ''))})</h4>"
            f"<p><strong>SHA-256:</strong> <code>{esc(str(ad.get('sha256') or ''))}</code> | "
            f"<strong>Risk:</strong> {esc(str(risk.get('score', 0)))} | "
            f"<strong>Scheme:</strong> {esc(str(scheme.get('type', 'none')))} ({esc(str(scheme.get('confidence', '')))}) | "
            f"<strong>BEOE:</strong> {esc(beoe)}</p>"
            f"<p><strong>Flags:</strong> {esc(flags or 'none')}</p>"
            f"<pre>{esc(ad.get('text', ''))}</pre></div>"
        )

    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>JobTrap Trace Case {esc(case_data['group_id'])}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#1b1f23}}
.banner{{background:#fff3cd;border-left:4px solid #d97706;padding:.75rem 1rem;margin-bottom:1rem}}
table{{border-collapse:collapse;width:100%;margin:.75rem 0}} th,td{{border:1px solid #d0d7de;padding:6px 8px;text-align:left}}
.ad{{border:1px solid #d0d7de;border-radius:6px;padding:.75rem 1rem;margin:.75rem 0}}
pre{{white-space:pre-wrap;background:#f6f8fa;padding:.6rem;border-radius:4px}}
</style></head><body>
<h1>Case File: {esc(case_data['group_id'])}</h1>
<div class="banner"><strong>Notice:</strong> {esc(case_data['disclaimer'])}</div>
<p><strong>Generated:</strong> {esc(case_data['generated_at'])} |
<strong>Ads:</strong> {s['ad_count']} | <strong>Max Risk:</strong> {s['max_risk_score']} |
<strong>Review Status:</strong> {esc(str(rev.get('status', 'unreviewed')))}
({esc(str(rev.get('reviewer') or 'no reviewer'))})</p>
<h2>Shared Selectors</h2><ul>{sel_items or '<li>None</li>'}</ul>
<h2>Graph Links</h2>
<table><thead><tr><th>Ad</th><th>Selector / Bucket</th><th>Reason</th><th>Score</th></tr></thead>
<tbody>{link_rows}</tbody></table>
<h2>Evidence Ads</h2>{''.join(ad_blocks)}
</body></html>"""
    if out_path is not None:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(doc, encoding="utf-8")
    return doc


def export_case_stix(case_data: dict[str, Any], out_path: Path | None = None) -> str:
    """Export case observables, risk note, and report as a STIX 2.1 Bundle JSON."""
    objects: list[Any] = [_PRODUCER_ID]
    object_refs: list[str] = []

    obs_map: dict[str, dict[str, Any]] = {}
    idx = 0
    for sel in case_data["summary"]["selectors"]:
        if sel.startswith("email:"):
            email_obj = EmailAddress(value=sel.split(":", 1)[1])
            obs_map[str(idx)] = email_obj
            idx += 1
        elif sel.startswith("domain:"):
            url_obj = URL(value=f"https://{sel.split(':', 1)[1]}")
            obs_map[str(idx)] = url_obj
            idx += 1

    if obs_map:
        obs_data = ObservedData(
            first_observed=datetime.now(timezone.utc),
            last_observed=datetime.now(timezone.utc),
            number_observed=case_data["summary"]["ad_count"],
            objects=obs_map,
            created_by_ref=_PRODUCER_ID.id,
        )
        objects.append(obs_data)
        object_refs.append(obs_data.id)

    selectors_text = ", ".join(case_data["summary"]["selectors"]) or "none"
    rev_status = (case_data.get("review") or {}).get("status")
    rev_clause = f"Review={rev_status}, " if rev_status in {"confirmed", "rejected"} else ""
    note = Note(
        abstract=f"JobTrap Trace candidate group {case_data['group_id']}",
        content=(
            f"{case_data['disclaimer']} Ads={case_data['summary']['ad_count']}, "
            f"MaxRisk={case_data['summary']['max_risk_score']}, "
            f"{rev_clause}Selectors=[{selectors_text}]."
        ),
        object_refs=[_PRODUCER_ID.id],
        created_by_ref=_PRODUCER_ID.id,
    )
    objects.append(note)
    object_refs.append(note.id)

    # Include an Indicator summarizing high-risk pattern if max_risk >= 40
    if case_data["summary"]["max_risk_score"] >= 40 and obs_map:
        first_obs = next(iter(obs_map.values()))
        if first_obs.type == "email-addr":
            pattern = f"[email-addr:value = '{first_obs.value}']"
        else:
            pattern = f"[url:value = '{first_obs.value}']"
        ind = Indicator(
            name=f"Candidate fake-recruitment cluster {case_data['group_id']}",
            pattern=pattern,
            pattern_type="stix",
            valid_from=datetime.now(timezone.utc),
            created_by_ref=_PRODUCER_ID.id,
        )
        objects.append(ind)
        object_refs.append(ind.id)
        if len(object_refs) >= 1 and any(o.type == "observed-data" for o in objects):
            od = next(o for o in objects if o.type == "observed-data")
            rel = Relationship(relationship_type="based-on", source_ref=ind.id, target_ref=od.id)
            objects.append(rel)
            object_refs.append(rel.id)

    report = Report(
        name=f"JobTrap Trace Case {case_data['group_id']}",
        description=case_data["disclaimer"],
        published=datetime.now(timezone.utc),
        report_types=["threat-report"],
        object_refs=object_refs,
        created_by_ref=_PRODUCER_ID.id,
    )
    objects.append(report)

    bundle = Bundle(objects=objects)
    payload = bundle.serialize(pretty=True)
    if out_path is not None:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
    return payload
