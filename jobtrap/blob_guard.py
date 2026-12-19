"""Giant-blob guard and linking quality evaluation (Day 4, report P1 & P5).

Scores links with masked-text similarity, detects selectors (aggregator
numbers, stock flyers) that bridge multiple unrelated ad groups, down-weights
those selectors, and cuts weak bridge links below ``threshold`` without deleting
any underlying ad or edge data.
"""
import copy
from collections import defaultdict
from typing import Any

import numpy as np

from .graph import connected_components, largest_component_share
from .models import TfidfEmbedder
from .weak_labels import mask_selectors


def _ad_vectors(graph: dict[str, Any]) -> dict[str, np.ndarray]:
    ad_nodes = sorted(graph["ads"])
    texts = [mask_selectors(graph["ads"][n].get("text", "")) for n in ad_nodes]
    if not any(texts):
        return {n: np.zeros(1, dtype=np.float32) for n in ad_nodes}
    vec = TfidfEmbedder(max_features=3000)
    mat = vec.fit_transform(texts)
    return {n: mat[i] for i, n in enumerate(ad_nodes)}


def _selector_subgroups(
    sel_node: str,
    ad_nodes: list[str],
    ad_to_selectors: dict[str, set[str]],
    vectors: dict[str, np.ndarray],
    threshold: float,
) -> list[list[str]]:
    """Cluster ads attached to ``sel_node`` using ONLY other selectors or high text similarity."""
    parent = {n: n for n in ad_nodes}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # Same phone/whatsapp/wallet identity (e.g. phone:+92X and whatsapp:+92X) shouldn't
    # be treated as independent if we already share another selector.
    for i, a in enumerate(ad_nodes):
        other_a = ad_to_selectors[a] - {sel_node}
        va = vectors[a]
        na = float(np.linalg.norm(va))
        for b in ad_nodes[i + 1:]:
            other_b = ad_to_selectors[b] - {sel_node}
            if other_a & other_b:
                union(a, b)
                continue
            vb = vectors[b]
            nb = float(np.linalg.norm(vb))
            if na > 0 and nb > 0 and float(va @ vb) >= threshold:
                union(a, b)

    groups: dict[str, list[str]] = defaultdict(list)
    for n in ad_nodes:
        groups[find(n)].append(n)
    return list(groups.values())


def _cross_group_similarity(
    subgroups: list[list[str]],
    vectors: dict[str, np.ndarray],
) -> float:
    """Mean cosine similarity between centroids of distinct subgroups."""
    centroids = []
    for grp in subgroups:
        mat = np.vstack([vectors[n] for n in grp])
        mean_v = mat.mean(axis=0)
        norm = float(np.linalg.norm(mean_v))
        if norm > 0:
            centroids.append(mean_v / norm)
    if len(centroids) < 2:
        return 1.0
    sims = [
        float(centroids[i] @ centroids[j])
        for i in range(len(centroids))
        for j in range(i + 1, len(centroids))
    ]
    return sum(sims) / len(sims)


def apply_blob_guard(
    graph: dict[str, Any],
    threshold: float = 0.7,
    min_unrelated_groups: int = 2,
) -> dict[str, Any]:
    """Return a guarded copy of ``graph`` plus before/after component diagnostics.

    Detects selectors/pHash buckets that bridge unrelated ad subgroups with low
    cross-group text similarity (< ``threshold``), down-weights those selectors,
    and cuts their bridge edges (marking ``active = False`` without deleting data).
    """
    guarded = copy.deepcopy(graph)
    before_comps = connected_components(graph)
    before_share = largest_component_share(before_comps)

    vectors = _ad_vectors(guarded)
    ad_to_selectors: dict[str, set[str]] = defaultdict(set)
    by_sel: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in guarded["edges"]:
        ad_to_selectors[e["ad_node"]].add(e["target_node"])
        by_sel[e["target_node"]].append(e)

    cut_edges: list[dict[str, Any]] = []
    downweighted: list[dict[str, Any]] = []

    for sel_node, sel_edges in by_sel.items():
        ad_nodes = [e["ad_node"] for e in sel_edges]
        if len(ad_nodes) <= 1:
            continue

        subgroups = _selector_subgroups(sel_node, ad_nodes, ad_to_selectors, vectors, threshold)
        # Only count subgroups that have their own independent selectors (size >= 2 or
        # carry other selectors), so language variants of one small operation aren't penalized.
        anchored = [
            g for g in subgroups
            if len(g) >= 2 or any(len(ad_to_selectors[n] - {sel_node}) > 0 for n in g)
        ]
        # For pHash stock flyers, many unrelated ads may have no other text/selectors.
        n_distinct = len(anchored) if sel_node.split(":", 1)[0] != "phash" else len(subgroups)
        cross_sim = _cross_group_similarity(anchored if len(anchored) >= 2 else subgroups, vectors)

        # A selector bridging >= min_unrelated_groups with low cross-group similarity is a hub.
        is_hub = n_distinct >= min_unrelated_groups and cross_sim < threshold
        # Avoid false positives on small 2-group language splits on non-phash phones unless >=3
        # anchored groups or clear low-similarity split with >=2 anchored multi-ad/multi-selector groups.
        if sel_node.split(":", 1)[0] != "phash" and len(anchored) < min_unrelated_groups:
            is_hub = False

        sel_weight = round(1.0 / max(1, n_distinct), 4) if is_hub else 1.0
        guarded["selectors"][sel_node]["weight"] = sel_weight
        guarded["selectors"][sel_node]["cross_similarity"] = round(cross_sim, 4)

        if is_hub:
            downweighted.append({
                "selector": sel_node,
                "degree": len(ad_nodes),
                "unrelated_groups": n_distinct,
                "cross_similarity": round(cross_sim, 4),
                "weight": sel_weight,
            })
            # Score each ad against all OTHER subgroups; cut bridge links < threshold.
            for e in sel_edges:
                ad_n = e["ad_node"]
                va = vectors[ad_n]
                na = float(np.linalg.norm(va))
                other_sims = []
                for g in subgroups:
                    if ad_n in g:
                        continue
                    for other_n in g:
                        vb = vectors[other_n]
                        if na > 0 and float(np.linalg.norm(vb)) > 0:
                            other_sims.append(float(va @ vb))
                score = max(other_sims) if other_sims else 0.0
                e["similarity"] = round(score, 4)
                e["weight"] = sel_weight
                if score < threshold:
                    e["active"] = False
                    e["cut_reason"] = (
                        f"blob_guard: bridge link score {score:.2f} < {threshold:.2f} "
                        f"({n_distinct} unrelated groups)"
                    )
                    cut_edges.append(e)
        else:
            for e in sel_edges:
                e["similarity"] = round(cross_sim, 4)
                e["weight"] = 1.0

    after_comps = connected_components(guarded)
    after_share = largest_component_share(after_comps)
    report = {
        "threshold": threshold,
        "total_ads": len(guarded["ads"]),
        "groups_before": len(before_comps),
        "groups_after": len(after_comps),
        "largest_share_before": before_share,
        "largest_share_after": after_share,
        "edges_total": len(guarded["edges"]),
        "edges_cut": len(cut_edges),
        "downweighted_selectors": downweighted,
    }
    return {"graph": guarded, "components": after_comps, "report": report}


def evaluate_linking(
    components: list[dict[str, Any]],
    ad_to_truth: dict[str, str],
) -> dict[str, Any]:
    """Measure pairwise precision, recall, and F1 against ground-truth op_id."""
    pred_group: dict[str, str] = {}
    for comp in components:
        for aid in comp["ad_ids"]:
            pred_group[aid] = comp["group_id"]

    op_ads = sorted(aid for aid, op in ad_to_truth.items() if op and aid in pred_group)
    tp = fp = fn = 0
    for i, a in enumerate(op_ads):
        for b in op_ads[i + 1:]:
            same_true = ad_to_truth[a] == ad_to_truth[b]
            same_pred = pred_group[a] == pred_group[b]
            if same_true and same_pred:
                tp += 1
            elif not same_true and same_pred:
                fp += 1
            elif same_true and not same_pred:
                fn += 1

    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return {
        "n_op_ads": len(op_ads),
        "pairwise_precision": round(prec, 4),
        "pairwise_recall": round(rec, 4),
        "pairwise_f1": round(f1, 4),
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }
