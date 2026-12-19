"""Selector graph and connected components (Day 4, report P1 & P5).

Nodes are ads (``ad:<ad_id>``), extracted selectors (phone, whatsapp, wallet,
iban, email, domain), and pHash buckets (images within hamming distance <= 10).
Every edge stores a human-readable ``reason`` string. Connected components form
candidate operations for investigator review.
"""
from collections import defaultdict
from typing import Any

from .images import hamming


def _cluster_phashes(phashes: list[str], max_dist: int = 10) -> dict[str, str]:
    """Map each pHash hex string to a bucket representative (single-linkage <= max_dist)."""
    unique = sorted(set(phashes))
    if not unique:
        return {}
    parent = {h: h for h in unique}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for i, h1 in enumerate(unique):
        for h2 in unique[i + 1:]:
            if hamming(h1, h2) <= max_dist:
                union(h1, h2)

    groups: dict[str, list[str]] = defaultdict(list)
    for h in unique:
        groups[find(h)].append(h)

    mapping: dict[str, str] = {}
    for members in groups.values():
        rep = min(members)
        for h in members:
            mapping[h] = rep
    return mapping


def build_graph(records: list[dict[str, Any]], phash_max_dist: int = 10) -> dict[str, Any]:
    """Build an ad-selector-pHash bipartite graph preserving all records and edge reasons."""
    ads: dict[str, dict[str, Any]] = {}
    selectors: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []

    phash_map = _cluster_phashes(
        [r["phash"] for r in records if r.get("phash")],
        max_dist=phash_max_dist,
    )

    for r in records:
        ad_id = r["ad_id"]
        ad_node = f"ad:{ad_id}"
        ads[ad_node] = {
            "ad_id": ad_id,
            "original_file": r.get("original_file"),
            "platform": r.get("platform"),
            "posted_at": r.get("posted_at"),
            "kind": r.get("kind"),
            "phash": r.get("phash"),
            "text": r.get("text", ""),
            "beoe": r.get("beoe"),
            "risk": r.get("risk"),
            "scheme": r.get("scheme"),
            "extracted": r.get("extracted", {}),
            "sha256": r.get("sha256"),
            "source": r.get("source"),
        }

        for sel in (r.get("extracted") or {}).get("selectors", []):
            kind = sel.split(":", 1)[0]
            selectors.setdefault(sel, {"node": sel, "kind": kind, "weight": 1.0})
            edges.append({
                "ad_node": ad_node,
                "target_node": sel,
                "kind": kind,
                "reason": f"shared {kind} selector ({sel})",
                "similarity": 1.0,
                "weight": 1.0,
                "active": True,
            })

        if r.get("phash"):
            rep = phash_map[r["phash"]]
            bucket_node = f"phash:{rep}"
            dist = hamming(r["phash"], rep)
            selectors.setdefault(bucket_node, {"node": bucket_node, "kind": "phash", "weight": 1.0})
            edges.append({
                "ad_node": ad_node,
                "target_node": bucket_node,
                "kind": "phash",
                "reason": f"flyer pHash bucket <= {phash_max_dist} (d={dist})",
                "similarity": 1.0,
                "weight": 1.0,
                "active": True,
            })

    return {"ads": ads, "selectors": selectors, "edges": edges}


def connected_components(graph: dict[str, Any], include_cut: bool = False) -> list[dict[str, Any]]:
    """Return connected components of ad nodes as candidate operation groups."""
    ads = graph["ads"]
    adj: dict[str, set[str]] = defaultdict(set)
    active_edges: list[dict[str, Any]] = []
    for e in graph["edges"]:
        if not include_cut and not e.get("active", True):
            continue
        active_edges.append(e)
        adj[e["ad_node"]].add(e["target_node"])
        adj[e["target_node"]].add(e["ad_node"])

    visited: set[str] = set()
    comps: list[dict[str, Any]] = []
    for ad_node in ads:
        if ad_node in visited:
            continue
        stack = [ad_node]
        comp_ads: list[str] = []
        comp_sels: list[str] = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            if cur.startswith("ad:"):
                comp_ads.append(ads[cur]["ad_id"])
            else:
                comp_sels.append(cur)
            for nxt in adj.get(cur, ()):
                if nxt not in visited:
                    stack.append(nxt)
        ad_node_set = {f"ad:{aid}" for aid in comp_ads}
        comp_edges = [e for e in active_edges if e["ad_node"] in ad_node_set]
        comps.append({
            "ad_ids": sorted(comp_ads),
            "selectors": sorted(comp_sels),
            "edges": comp_edges,
            "size": len(comp_ads),
        })

    comps.sort(key=lambda c: (-c["size"], c["ad_ids"][0] if c["ad_ids"] else ""))
    for idx, comp in enumerate(comps, start=1):
        comp["group_id"] = f"OP-{idx:03d}"
    return comps


def largest_component_share(components: list[dict[str, Any]]) -> float:
    """Fraction of all ads sitting inside the single largest component."""
    total = sum(c["size"] for c in components)
    if total == 0:
        return 0.0
    largest = max(c["size"] for c in components)
    return round(largest / total, 4)
