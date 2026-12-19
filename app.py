"""Streamlit investigator review UI for JobTrap Trace (Day 4, report Section 8).

Run with:
    streamlit run app.py
"""
import json
from pathlib import Path

import streamlit as st

from jobtrap.blob_guard import apply_blob_guard
from jobtrap.case_file import build_case_data, export_case_html, export_case_json, export_case_stix
from jobtrap.graph import build_graph
from jobtrap.review import (
    append_audit_entry,
    build_summary_rows,
    latest_reviews,
    load_audit_log,
    render_image_bytes,
)
from jobtrap.rules import score_record
from jobtrap.schemes import classify_record

DEFAULT_DATA_DIR = Path("data/work")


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


def main() -> None:
    st.set_page_config(page_title="JobTrap Trace — Investigator Review", layout="wide")
    st.title("JobTrap Trace — Candidate Operation Review")
    st.info("Outputs indicate **risk, never a legal verdict**. Nothing is marked confirmed without human sign-off.")

    with st.sidebar:
        data_dir = Path(st.text_input("Data directory", value=str(DEFAULT_DATA_DIR)))
        threshold = st.slider("Giant-blob guard threshold", min_value=0.1, max_value=0.95, value=0.70, step=0.05)
        reviewer = st.text_input("Reviewer name", value="")

    records = _load_records(data_dir)
    if not records:
        st.warning(f"No records found in {data_dir / 'records.jsonl'}. Run scripts/ingest.py first.")
        return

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
                    st.image(render_image_bytes(img_path, blurred=not unblur_all), caption=f"{ad.get('original_file')} ({'blurred' if not unblur_all else 'unblurred'})")

    st.subheader("Human Audit Log")
    st.dataframe(list(reversed(audit_entries)), use_container_width=True)


if __name__ == "__main__":
    main()
