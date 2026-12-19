from jobtrap.blob_guard import apply_blob_guard, evaluate_linking
from jobtrap.extractors import extract_all
from jobtrap.graph import build_graph


def test_blob_guard_cuts_aggregator_hub_without_deleting_data():
    records = []
    truth = {}
    # Op A: 5 similar ads sharing OP-A phone AND an aggregator number
    for i in range(5):
        txt = f"Dubai driver urgent hiring done base visa WhatsApp 0399111111{i} Posted by JobsHub 03990000000"
        if i > 0:
            txt = f"Dubai driver urgent hiring done base visa WhatsApp 03991111110 Posted by JobsHub 03990000000"
        aid = f"a{i}"
        records.append({"ad_id": aid, "text": txt, "extracted": extract_all(txt)})
        truth[aid] = "OP1"

    # Op B: 5 different ads (dunki Italy) sharing OP-B phone AND the same aggregator number
    for i in range(5):
        txt = f"Italy europe travel game hundi after arrival Call 03992222220 Posted by JobsHub 03990000000"
        aid = f"b{i}"
        records.append({"ad_id": aid, "text": txt, "extracted": extract_all(txt)})
        truth[aid] = "OP2"

    g = build_graph(records)
    res = apply_blob_guard(g, threshold=0.7)
    rep = res["report"]

    assert rep["largest_share_before"] == 1.0
    assert rep["largest_share_after"] < rep["largest_share_before"]
    assert rep["edges_cut"] > 0
    assert len(res["graph"]["edges"]) == len(g["edges"])  # no data deleted
    assert len(res["graph"]["ads"]) == 10

    ev = evaluate_linking(res["components"], truth)
    assert ev["pairwise_precision"] >= 0.9
    assert ev["pairwise_f1"] >= 0.9
