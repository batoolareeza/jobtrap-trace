"""Streamlit investigator review & live ad triage UI for JobTrap Trace.

Run locally with:
    streamlit run app.py
"""
import importlib
import json
import os
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import jobtrap.blob_guard as _blob_guard_mod
import jobtrap.case_file as _case_file_mod
import jobtrap.graph as _graph_mod
import jobtrap.models as _models_mod
import jobtrap.review as _review_mod
import jobtrap.rules as _rules_mod
import jobtrap.schemes as _schemes_mod
import jobtrap.security as _security_mod
import jobtrap.ui_theme as _ui_theme_mod
import jobtrap.weak_labels as _weak_labels_mod

for _mod in (
    _rules_mod,
    _schemes_mod,
    _weak_labels_mod,
    _models_mod,
    _graph_mod,
    _blob_guard_mod,
    _case_file_mod,
    _review_mod,
    _security_mod,
    _ui_theme_mod,
):
    importlib.reload(_mod)

from jobtrap.blob_guard import apply_blob_guard
from jobtrap.case_file import build_case_data, export_case_stix
from jobtrap.collectors import WebPageCollector
from jobtrap.graph import build_graph
from jobtrap.models import load_model_bundle, predict_masked_text
from jobtrap.review import (
    analyze_ad_text,
    analyze_uploaded_image,
    append_audit_entry,
    append_record_jsonl,
    build_summary_rows,
    html_to_text,
    latest_reviews,
    load_audit_log,
    public_summary_rows,
    render_image_bytes,
)
from jobtrap.rules import score_record
from jobtrap.schemes import classify_record
from jobtrap.security import validate_public_url, verify_investigator_access
from jobtrap.weak_labels import mask_selectors
from jobtrap.ui_theme import (
    CUSTOM_CSS,
    EXPLODED_PIPELINE_HTML,
    HERO_SHOWCASE_HTML,
    SPARKLE_CURSOR_SCRIPT,
    render_clue_pills_html,
    render_highlighted_text_html,
    render_operation_graph_html,
    render_risk_gauge_svg,
    render_scam_indicator_html,
    render_signal_bars_html,
)

DEFAULT_DATA_DIR = Path("data/work")
DEFAULT_BEOE_CSV = Path("data/beoe_oep_sample.csv")
DEFAULT_MODEL_BUNDLE = Path("data/work/trained_ensemble.pkl")
MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024


def _get_investigator_key() -> str | None:
    env_key = os.environ.get("JOBTRAP_INVESTIGATOR_KEY")
    if env_key:
        return env_key
    try:
        return str(st.secrets.get("JOBTRAP_INVESTIGATOR_KEY") or "") or None
    except Exception:
        return None


def _request_headers() -> dict[str, str]:
    try:
        return {str(k): str(v) for k, v in st.context.headers.items()}
    except Exception:
        return {}


@st.cache_resource
def _cached_model_bundle():
    if DEFAULT_MODEL_BUNDLE.exists():
        return load_model_bundle(DEFAULT_MODEL_BUNDLE)
    return None

PRESETS = {
    "Done Base Visa (EN)": (
        "URGENT HIRING for Dubai! Driver needed. Salary AED 2500. No interview, no IELTS, "
        "no experience needed. Done base visa guaranteed, pay after visa. WhatsApp: 0399-1234567"
    ),
    "Dunki / Hundi (Urdu)": (
        "اٹلی جانے کا سفر، گیم گارنٹی، ادائیگی پہنچنے کے بعد ہنڈی سے۔ واٹس ایپ: 0399-6330434 جاز کیش 0399 954 8620"
    ),
    "OLX Typing Scam (Obfuscated)": (
        "Online Typing & Data Entry part time job! No experience needed, daily income 3500. "
        "Pay via EasyPaisa / JazzCash. Whatsapp : O3O3 / 5O2 / 45 / 77"
    ),
    "Licensed OEP (Low Risk)": (
        "Sample Orion Overseas Employment Promoters (Licence No. 1001), Rawalpindi office. "
        "Vacancies: 10 welders for Qatar. Requirements: 3 years experience, valid passport, "
        "trade test and interview. Service charges as per Emigration Rules. Apply hr@orion.com.pk or 051-5551234."
    ),
}


def _load_records(data_dir: Path) -> list[dict]:
    records_path = data_dir / "records.jsonl"
    if not records_path.exists():
        return []
    records = [json.loads(line) for line in records_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in records:
        if "risk" not in r or "scam_indicator" not in (r.get("risk") or {}):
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


def _find_graph_matches(rec: dict, existing_records: list[dict]) -> list[dict]:
    """Find existing ads in the dataset sharing any selector or close pHash with ``rec``."""
    target_sels = set((rec.get("extracted") or {}).get("selectors", []))
    if not target_sels:
        return []
    matches = []
    for r in existing_records:
        if r.get("ad_id") == rec.get("ad_id"):
            continue
        shared = sorted(target_sels & set((r.get("extracted") or {}).get("selectors", [])))
        if shared:
            matches.append({
                "ad_id": r["ad_id"],
                "platform": r.get("platform"),
                "risk": (r.get("risk") or {}).get("score", 0),
                "shared_selectors": shared,
            })
    return matches


def _render_triage_result(
    rec: dict,
    data_dir: Path,
    existing_records: list[dict],
    investigator_mode: bool = False,
) -> None:
    score = rec["risk"]["score"]
    scheme = rec["scheme"]
    beoe = rec.get("beoe") or {}
    sels = rec["extracted"]["selectors"]
    scam_ind = rec["risk"].get("scam_indicator") or {"level": "LOW", "label": "Low Scam Signals", "reasons": []}

    st.markdown(
        '<div class="jt-pipeline-strip">'
        f'<span class="jt-step-pill done">1. Fingerprint: {rec["sha256"][:10]}…</span>'
        f'<span class="jt-step-pill done">2. Selectors: {len(sels)}</span>'
        f'<span class="jt-step-pill {"warn" if score >= 50 else "done"}">3. Risk Score: {score}/100</span>'
        f'<span class="jt-step-pill {"warn" if scam_ind.get("level") != "LOW" else "done"}">4. {scam_ind.get("label")}</span>'
        f'<span class="jt-step-pill {"warn" if beoe.get("status") not in ("licensed_active", None) else "done"}">5. BEOE: {beoe.get("status", "none")}</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    if rec.get("warnings"):
        st.info("Image OCR is unavailable in this environment; paste the flyer text directly for text analysis.")

    col_gauge, col_bars = st.columns([1, 2])
    with col_gauge:
        st.markdown(render_risk_gauge_svg(score, scheme["type"], scheme["confidence"]), unsafe_allow_html=True)
        st.markdown(render_scam_indicator_html(scam_ind), unsafe_allow_html=True)
        bundle = _cached_model_bundle()
        if bundle is not None and rec.get("text"):
            ml_out = predict_masked_text(bundle, mask_selectors(rec["text"]))
            ml_pct = int(round(ml_out["probability"] * 100))
            st.metric("Trained ML Ensemble", f"{ml_pct}% risk", help="Trained on JobTrap + 17.8k job postings (masked text)")
    with col_bars:
        st.write("**Signal Breakdown**")
        st.markdown(render_signal_bars_html(rec["risk"]["flags"]), unsafe_allow_html=True)

    col_text, col_clues = st.columns([1.3, 1])
    with col_text:
        st.write("**Highlighted Text Inspector**")
        st.markdown(render_highlighted_text_html(rec.get("text", ""), rec["risk"]["flags"]), unsafe_allow_html=True)
    with col_clues:
        st.write("**Extracted Link Clues**")
        st.markdown(render_clue_pills_html(sels), unsafe_allow_html=True)
        beoe_labels = {
            "licensed_active": "Matched active OEP licence record",
            "licence_claimed_not_in_list": "Licence claimed (not verified in loaded registry)",
            "name_not_in_list": "Promoter name not verified in loaded registry",
            "licence_expired": "Licence record expired or inactive",
        }
        if beoe.get("licence_claims") or beoe.get("named_oeps"):
            st.caption(f"**Registry Check:** {beoe_labels.get(beoe.get('status'), 'Requires manual verification')}")
        matches = _find_graph_matches(rec, existing_records)
        if matches:
            st.warning(f"Linked to **{len(matches)}** existing ad(s) in the active dataset via shared selectors.")
            st.dataframe(matches[:5], use_container_width=True)
        else:
            st.caption("No existing ads in the dataset share these selectors yet.")

    if investigator_mode:
        if st.button("Save Ad to Operation Graph", type="primary"):
            append_record_jsonl(data_dir / "records.jsonl", rec)
            st.success(f"Saved reference `{rec['ad_id']}` to the active operation graph.")
    else:
        st.caption("Public read-only triage mode: authorize Investigator Mode to persist analyzed records.")


def _render_live_check_tab(
    data_dir: Path,
    beoe_csv: Path,
    existing_records: list[dict],
    investigator_mode: bool = False,
) -> None:
    st.markdown('<div id="jt-triage"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="jt-workbench-banner">'
        '<div class="jt-charm-row">'
        '<span class="jt-charm">&#128269; Urdu &middot; Roman Urdu &middot; English</span>'
        '<span class="jt-charm">&#128247; Flyer OCR &amp; pHash</span>'
        '<span class="jt-charm">&#128279; Selector Link Preview</span>'
        '<span class="jt-charm">&#128737; SHA-256 Snapshot</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    mode = st.radio("Input type", ["Paste Ad Text", "Upload Flyer Image", "Fetch Public URL"], horizontal=True)

    if mode == "Paste Ad Text":
        preset_cols = st.columns(2)
        if "ad_text_input" not in st.session_state:
            st.session_state["ad_text_input"] = PRESETS["Done Base Visa (EN)"]
        for idx, (label, sample_txt) in enumerate(PRESETS.items()):
            if preset_cols[idx % 2].button(label, use_container_width=True):
                st.session_state["ad_text_input"] = sample_txt
                st.session_state["last_triage"] = analyze_ad_text(sample_txt, beoe_csv=beoe_csv)

        ad_text = st.text_area(
            "Job ad / post text (English, Roman Urdu, or Urdu)",
            key="ad_text_input",
            height=135,
            max_chars=15000,
        )
        if st.button("Analyze Text", type="primary"):
            if not (ad_text or "").strip():
                st.warning("Enter job-posting text to analyze.")
            else:
                st.session_state["last_triage"] = analyze_ad_text(ad_text, beoe_csv=beoe_csv)

    elif mode == "Upload Flyer Image":
        up = st.file_uploader("Upload flyer (.png, .jpg, .jpeg, .webp)", type=["png", "jpg", "jpeg", "webp"])
        if up is not None and st.button("Run OCR & Analyze Flyer", type="primary"):
            raw_bytes = up.getvalue()
            if len(raw_bytes) > MAX_IMAGE_UPLOAD_BYTES:
                st.error("Uploaded file exceeds the 5 MB safety limit.")
            else:
                try:
                    st.session_state["last_triage"] = analyze_uploaded_image(
                        raw_bytes, "uploaded_flyer.png", data_dir=data_dir, beoe_csv=beoe_csv
                    )
                except Exception:
                    st.error("Unable to process that image safely. Please check the file or paste the ad text instead.")

    else:
        url = st.text_input("Public job listing URL (https://...)", placeholder="https://www.olx.com.pk/item/...")
        if st.button("Fetch & Analyze URL", type="primary") and url.strip():
            try:
                safe_url = validate_public_url(url.strip(), resolve_dns=True)
                collector = WebPageCollector(data_dir, respect_robots=False)
                entries = collector.collect(safe_url)
                raw_html = (data_dir / entries[0]["path"]).read_text(encoding="utf-8", errors="replace")
                text = html_to_text(raw_html)
                st.session_state["last_triage"] = analyze_ad_text(
                    text, beoe_csv=beoe_csv, source=safe_url, platform="web_page", sha256=entries[0]["sha256"]
                )
            except (ValueError, PermissionError):
                st.error("URL rejected: only accessible public http:// or https:// web pages are permitted.")
            except Exception:
                st.error(
                    "Unable to retrieve that webpage directly (the site may block automated requests or require login). "
                    "Please paste the ad text or upload a flyer screenshot instead."
                )

    if "last_triage" in st.session_state:
        st.divider()
        _render_triage_result(st.session_state["last_triage"], data_dir, existing_records, investigator_mode=investigator_mode)


def _render_operations_tab(
    data_dir: Path,
    threshold: float,
    reviewer: str,
    records: list[dict],
    investigator_mode: bool = False,
) -> None:
    st.markdown('<div id="jt-operations"></div>', unsafe_allow_html=True)
    if not records:
        st.warning("No records are loaded yet. Analyze an ad first to populate the operation graph.")
        return

    st.caption(
        f"Showing **{len(records)}** analyzed ads grouped by shared phone, WhatsApp, "
        "wallet, IBAN, email, domain, and flyer fingerprint after hub filtering."
    )

    graph = build_graph(records)
    guarded = apply_blob_guard(graph, threshold=threshold)
    rep = guarded["report"]
    components_list = guarded["components"]
    ads_by_id = {r["ad_id"]: r for r in records}

    audit_path = data_dir / "audit_log.jsonl"
    audit_entries = load_audit_log(audit_path) if investigator_mode else []
    reviews = latest_reviews(audit_entries) if investigator_mode else {}

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Ads", rep["total_ads"])
    c2.metric("Groups (Before -> After)", f"{rep['groups_before']} -> {rep['groups_after']}")
    c3.metric("Largest Blob Before", f"{rep['largest_share_before']:.1%}")
    c4.metric("Largest Blob After", f"{rep['largest_share_after']:.1%}")

    st.subheader("Candidate Operations Summary")
    summary_rows = (
        build_summary_rows(components_list, ads_by_id, reviews)
        if investigator_mode
        else public_summary_rows(components_list, ads_by_id)
    )
    st.dataframe(summary_rows, use_container_width=True)

    group_ids = [c["group_id"] for c in components_list]
    selected_gid = st.selectbox("Inspect operation group", group_ids)
    group = next(c for c in components_list if c["group_id"] == selected_gid)
    rev = reviews.get(selected_gid, {"status": "unreviewed", "reviewer": None, "time": None})

    heading = f"Interactive Selector Graph — {selected_gid}"
    if investigator_mode:
        heading += f" ({rev['status']})"
    st.subheader(heading)
    ad_node_set = {f"ad:{aid}" for aid in group["ad_ids"]}
    cut_for_group = [
        e for e in guarded["graph"]["edges"]
        if not e.get("active", True) and e["ad_node"] in ad_node_set
    ]
    components.html(render_operation_graph_html(group, cut_edges=cut_for_group), height=540)

    col_a, col_b = st.columns([2, 1])
    with col_a:
        st.write("**Shared selectors:**")
        st.markdown(render_clue_pills_html(group["selectors"]), unsafe_allow_html=True)
        st.write("**Link reasons:**")
        st.dataframe(
            [{"ad_id": e["ad_node"].removeprefix("ad:"), "target": e["target_node"],
              "reason": e["reason"], "similarity": e.get("similarity", 1.0)} for e in group["edges"]],
            use_container_width=True,
        )
    with col_b:
        st.markdown('<div id="jt-case-export"></div>', unsafe_allow_html=True)
        if investigator_mode:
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

        case_data = build_case_data(
            group,
            ads_by_id,
            review=rev if investigator_mode else None,
            audit_log=[e for e in audit_entries if e["group_id"] == selected_gid] if investigator_mode else [],
        )
        st.download_button(
            "Download STIX 2.1",
            export_case_stix(case_data),
            file_name=f"{selected_gid}.stix.json",
            mime="application/stix+json",
        )

    raw_paths = _manifest_paths(data_dir)
    unblur_all = (
        st.checkbox("Unblur flyer images (off by default for reviewer safety)", value=False)
        if investigator_mode
        else False
    )
    for aid in group["ad_ids"]:
        ad = ads_by_id[aid]
        risk = ad.get("risk") or {}
        scheme = ad.get("scheme") or {}
        with st.expander(f"{aid} | risk={risk.get('score', 0)} | scheme={scheme.get('type', 'none')} | {ad.get('platform')}"):
            st.write("**BEOE:**", (ad.get("beoe") or {}).get("status"))
            st.markdown(render_signal_bars_html(risk.get("flags", [])), unsafe_allow_html=True)
            st.markdown(render_highlighted_text_html(ad.get("text", ""), risk.get("flags", [])), unsafe_allow_html=True)
            if ad.get("kind") == "image" and ad.get("sha256") in raw_paths:
                img_path = raw_paths[ad["sha256"]]
                if img_path.exists():
                    st.image(
                        render_image_bytes(img_path, blurred=not unblur_all),
                        caption="Captured flyer preview (blurred)" if not unblur_all else "Captured flyer preview (unblurred)",
                    )

    if investigator_mode:
        st.subheader("Human Audit Log")
        st.dataframe(list(reversed(audit_entries)), use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="JobTrap Trace — Scam Triage & Operation Review", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    components.html(SPARKLE_CURSOR_SCRIPT, height=0)
    components.html(HERO_SHOWCASE_HTML, height=385)
    components.html(EXPLODED_PIPELINE_HTML, height=470)

    with st.sidebar:
        dataset_options = {}
        if (Path("data/real") / "records.jsonl").exists():
            dataset_options["Collected Dataset"] = Path("data/real")
        if (Path("data/work") / "records.jsonl").exists():
            dataset_options["Synthetic Demo Dataset"] = Path("data/work")
        if not dataset_options:
            dataset_options["Default Workspace"] = DEFAULT_DATA_DIR
        selected_label = st.selectbox("Active dataset", list(dataset_options))
        data_dir = dataset_options[selected_label]
        beoe_csv = DEFAULT_BEOE_CSV
        threshold = st.slider("Link similarity threshold", min_value=0.1, max_value=0.95, value=0.70, step=0.05)
        investigator_requested = st.checkbox("Investigator mode", value=False)
        investigator_mode = False
        reviewer = ""
        if investigator_requested:
            inv_key = _get_investigator_key()
            passcode = st.text_input("Investigator access key", type="password") if inv_key else ""
            allowed, auth_msg = verify_investigator_access(passcode, inv_key, _request_headers())
            if allowed:
                investigator_mode = True
                reviewer = st.text_input("Reviewer name", value="")
            else:
                st.warning(auth_msg)

    records = _load_records(data_dir)
    tab_check, tab_ops = st.tabs(["1. Check Ad / Flyer / URL", "2. Linked Operations & Case Files"])
    with tab_check:
        _render_live_check_tab(data_dir, beoe_csv, records, investigator_mode=investigator_mode)
    with tab_ops:
        _render_operations_tab(data_dir, threshold, reviewer, records, investigator_mode=investigator_mode)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        st.error("The application hit a temporary processing issue. Please refresh the page and try again.")
