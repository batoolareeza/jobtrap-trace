"""Streamlit investigator review & live ad triage UI for JobTrap Trace.

Run locally with:
    streamlit run app.py
"""
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from jobtrap.blob_guard import apply_blob_guard
from jobtrap.case_file import build_case_data, export_case_html, export_case_json, export_case_stix
from jobtrap.collectors import WebPageCollector
from jobtrap.graph import build_graph
from jobtrap.review import (
    analyze_ad_text,
    analyze_uploaded_image,
    append_audit_entry,
    append_record_jsonl,
    build_summary_rows,
    html_to_text,
    latest_reviews,
    load_audit_log,
    render_image_bytes,
)
from jobtrap.rules import score_record
from jobtrap.schemes import classify_record
from jobtrap.ui_theme import CUSTOM_CSS, HERO_SHOWCASE_HTML, SPARKLE_CURSOR_SCRIPT, feature_cards_html

DEFAULT_DATA_DIR = Path("data/work")
DEFAULT_BEOE_CSV = Path("data/beoe_oep_sample.csv")


def _load_records(data_dir: Path) -> list[dict]:
    records_path = data_dir / "records.jsonl"
    if not records_path.exists():
        return []
    records = [json.loads(line) for line in records_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in records:
        if "risk" not in r:
            r["risk"] = score_record(r)
        if "scheme" not in r:
            r["scheme"] = classify_record(r)
    return records


def _manifest_paths(data_dir: Path) -> dict[str, Path]:
    manifest = data_dir / "manifest.jsonl"
    if not manifest.exists():
        return {}
    mapping: dict[str, Path] = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entry = json.loads(line)
            mapping[entry["sha256"]] = data_dir / entry["path"]
    return mapping


def _render_triage_result(rec: dict, data_dir: Path) -> None:
    score = rec["risk"]["score"]
    scheme = rec["scheme"]
    beoe = rec.get("beoe") or {}

    c1, c2, c3 = st.columns(3)
    label = "HIGH RISK" if score >= 50 else ("MEDIUM RISK" if score >= 30 else "LOW RISK")
    c1.metric("Risk Score (0-100)", f"{score} ({label})")
    c2.metric("Possible Scheme", f"{scheme['type']} ({scheme['confidence']:.0%})")
    c3.metric("BEOE Licence Check", beoe.get("status", "not checked"))

    for w in rec.get("warnings", []):
        st.warning(w)

    col_l, col_r = st.columns(2)
    with col_l:
        st.write("**Red-Flag Signals**")
        if rec["risk"]["flags"]:
            st.dataframe(rec["risk"]["flags"], use_container_width=True)
        else:
            st.success("No red-flag patterns matched.")
    with col_r:
        st.write("**Extracted Selectors (Link Clues)**")
        sels = rec["extracted"]["selectors"]
        st.write(sels if sels else "No phone, wallet, IBAN, email, or URL found.")
        if beoe.get("licence_claims") or beoe.get("named_oeps"):
            st.write("**BEOE Details (signal only):**", beoe)

    if st.button("Save Ad to Operation Graph", type="primary"):
        append_record_jsonl(data_dir / "records.jsonl", rec)
        st.success(f"Saved ad `{rec['ad_id']}` to `{data_dir / 'records.jsonl'}`. Switch to the Operation Graph tab to see linked groups.")


def _render_live_check_tab(data_dir: Path, beoe_csv: Path) -> None:
    st.subheader("Check a Job Ad, Flyer Image, or Public Link")
    st.caption(
        "Paste any suspicious job post text, upload a flyer screenshot, or fetch a public URL "
        "(respecting robots.txt). Results show **risk indicators**, never legal guilt."
    )

    mode = st.radio("Input type", ["Paste Ad Text", "Upload Flyer Image", "Fetch Public URL"], horizontal=True)

    if mode == "Paste Ad Text":
        sample = (
            "URGENT HIRING Dubai! Driver needed, salary AED 2500. No interview, no IELTS. "
            "Done base visa guaranteed, pay after visa. WhatsApp: 0399-1234567"
        )
        ad_text = st.text_area("Job ad / post text (English, Roman Urdu, or Urdu)", value=sample, height=150)
        if st.button("Analyze Text", type="primary"):
            st.session_state["last_triage"] = analyze_ad_text(ad_text, beoe_csv=beoe_csv)

    elif mode == "Upload Flyer Image":
        up = st.file_uploader("Upload flyer (.png, .jpg, .jpeg, .webp)", type=["png", "jpg", "jpeg", "webp"])
        if up is not None and st.button("Run OCR & Analyze Flyer", type="primary"):
            st.session_state["last_triage"] = analyze_uploaded_image(
                up.getvalue(), up.name, data_dir=data_dir, beoe_csv=beoe_csv
            )

    else:
        url = st.text_input("Public job listing URL (https://...)")
        if st.button("Fetch & Analyze URL", type="primary") and url.strip():
            try:
                collector = WebPageCollector(data_dir)
                entries = collector.collect(url.strip())
                raw_html = (data_dir / entries[0]["path"]).read_text(encoding="utf-8", errors="replace")
                text = html_to_text(raw_html)
                st.session_state["last_triage"] = analyze_ad_text(
                    text, beoe_csv=beoe_csv, source=url.strip(), platform="web_page", sha256=entries[0]["sha256"]
                )
            except Exception as e:
                st.error(f"Could not fetch URL: {e}")

    if "last_triage" in st.session_state:
        st.divider()
        _render_triage_result(st.session_state["last_triage"], data_dir)


def _render_operations_tab(data_dir: Path, threshold: float, reviewer: str) -> None:
    records = _load_records(data_dir)
    if not records:
        st.warning(f"No records found in `{data_dir / 'records.jsonl'}`. Analyze an ad in Tab 1 or run `scripts/ingest.py`.")
        return

    st.caption(
        f"Showing **{len(records)}** ingested ads from `{data_dir}` grouped by shared phone, WhatsApp, "
        "wallet, IBAN, email, URL domain, and flyer pHash after cutting hub links with the Giant-Blob Guard."
    )

    graph = build_graph(records)
    guarded = apply_blob_guard(graph, threshold=threshold)
    rep = guarded["report"]
    components = guarded["components"]
    ads_by_id = {r["ad_id"]: r for r in records}

    audit_path = data_dir / "audit_log.jsonl"
    audit_entries = load_audit_log(audit_path)
    reviews = latest_reviews(audit_entries)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Ads", rep["total_ads"])
    c2.metric("Groups (Before -> After)", f"{rep['groups_before']} -> {rep['groups_after']}")
    c3.metric("Largest Blob Before", f"{rep['largest_share_before']:.1%}")
    c4.metric("Largest Blob After", f"{rep['largest_share_after']:.1%}")

    st.subheader("Candidate Operations Summary")
    summary_rows = build_summary_rows(components, ads_by_id, reviews)
    st.dataframe(summary_rows, use_container_width=True)

    group_ids = [c["group_id"] for c in components]
    selected_gid = st.selectbox("Inspect operation group", group_ids)
    group = next(c for c in components if c["group_id"] == selected_gid)
    rev = reviews.get(selected_gid, {"status": "unreviewed", "reviewer": None, "time": None})

    st.subheader(f"Group Detail: {selected_gid} ({rev['status']})")
    col_a, col_b = st.columns([2, 1])
    with col_a:
        st.write("**Shared selectors:**", group["selectors"])
        st.write("**Link reasons:**")
        st.dataframe(
            [{"ad_id": e["ad_node"].removeprefix("ad:"), "target": e["target_node"],
              "reason": e["reason"], "similarity": e.get("similarity", 1.0)} for e in group["edges"]],
            use_container_width=True,
        )
    with col_b:
        note = st.text_input("Review note", key=f"note_{selected_gid}")
        b1, b2 = st.columns(2)
        if b1.button("Confirm Operation", type="primary"):
            if not reviewer.strip():
                st.error("Enter your Reviewer name in the sidebar first.")
            else:
                append_audit_entry(audit_path, selected_gid, reviewer, "confirm", note)
                st.rerun()
        if b2.button("Reject / False Alarm"):
            if not reviewer.strip():
                st.error("Enter your Reviewer name in the sidebar first.")
            else:
                append_audit_entry(audit_path, selected_gid, reviewer, "reject", note)
                st.rerun()

        case_data = build_case_data(group, ads_by_id, review=rev, audit_log=[
            e for e in audit_entries if e["group_id"] == selected_gid
        ])
        st.download_button("Download Case JSON", export_case_json(case_data), file_name=f"{selected_gid}.json")
        st.download_button("Download Case HTML", export_case_html(case_data), file_name=f"{selected_gid}.html")
        st.download_button("Download STIX 2.1", export_case_stix(case_data), file_name=f"{selected_gid}.stix.json")

    raw_paths = _manifest_paths(data_dir)
    unblur_all = st.checkbox("Unblur flyer images (off by default for reviewer safety)", value=False)
    for aid in group["ad_ids"]:
        ad = ads_by_id[aid]
        risk = ad.get("risk") or {}
        scheme = ad.get("scheme") or {}
        with st.expander(f"{aid} | risk={risk.get('score', 0)} | scheme={scheme.get('type', 'none')} | {ad.get('platform')}"):
            st.write("**BEOE:**", (ad.get("beoe") or {}).get("status"))
            st.write("**Flags:**", risk.get("flags", []))
            st.text(ad.get("text", ""))
            if ad.get("kind") == "image" and ad.get("sha256") in raw_paths:
                img_path = raw_paths[ad["sha256"]]
                if img_path.exists():
                    st.image(
                        render_image_bytes(img_path, blurred=not unblur_all),
                        caption=f"{ad.get('original_file')} ({'blurred' if not unblur_all else 'unblurred'})",
                    )

    st.subheader("Human Audit Log")
    st.dataframe(list(reversed(audit_entries)), use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="JobTrap Trace — Scam Triage & Operation Review", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    components.html(SPARKLE_CURSOR_SCRIPT, height=0)
    components.html(HERO_SHOWCASE_HTML, height=420)
    st.markdown(feature_cards_html(), unsafe_allow_html=True)

    with st.sidebar:
        available_dirs = [str(p) for p in [Path("data/real"), Path("data/work")] if (p / "records.jsonl").exists()]
        default_dir = available_dirs[0] if available_dirs else str(DEFAULT_DATA_DIR)
        data_dir = Path(st.text_input("Dataset directory", value=default_dir))
        beoe_csv = Path(st.text_input("BEOE OEP CSV", value=str(DEFAULT_BEOE_CSV)))
        threshold = st.slider("Giant-blob guard threshold", min_value=0.1, max_value=0.95, value=0.70, step=0.05)
        reviewer = st.text_input("Reviewer name", value="")

    tab_check, tab_ops = st.tabs(["1. Check Ad / Flyer / URL", "2. Linked Operations & Case Files"])
    with tab_check:
        _render_live_check_tab(data_dir, beoe_csv)
    with tab_ops:
        _render_operations_tab(data_dir, threshold, reviewer)


if __name__ == "__main__":
    main()
