from jobtrap.extractors import extract_all
from jobtrap.graph import build_graph, connected_components, largest_component_share


def test_graph_links_selectors_and_phash_with_reasons():
    records = [
        {"ad_id": "a1", "text": "WhatsApp 03991112222", "phash": "0000000000000000",
         "extracted": extract_all("WhatsApp 03991112222")},
        {"ad_id": "a2", "text": "Pay JazzCash 03991112222", "phash": None,
         "extracted": extract_all("Pay JazzCash 03991112222")},
        {"ad_id": "a3", "text": "Flyer", "phash": "000000000000000f",  # hamming=4 <= 10
         "extracted": {"selectors": []}},
        {"ad_id": "a4", "text": "Unrelated 03999998888", "phash": "ffffffffffffffff",
         "extracted": extract_all("Unrelated 03999998888")},
    ]
    g = build_graph(records)
    assert all(e["reason"] for e in g["edges"])
    comps = connected_components(g)
    sizes = [c["size"] for c in comps]
    assert sizes == [3, 1]
    assert set(comps[0]["ad_ids"]) == {"a1", "a2", "a3"}
    assert largest_component_share(comps) == 0.75
