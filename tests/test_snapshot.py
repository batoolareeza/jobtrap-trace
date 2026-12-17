from jobtrap.snapshot import read_manifest, save_snapshot, verify_manifest


def test_store_once_log_every_sighting(tmp_path):
    a = save_snapshot(b"same flyer", tmp_path, "http://a.example/1", ext="jpg")
    b = save_snapshot(b"same flyer", tmp_path, "http://b.example/2", ext="jpg")
    assert a["sha256"] == b["sha256"] and not a["duplicate_blob"] and b["duplicate_blob"]
    assert len(read_manifest(tmp_path)) == 2
    assert len(list((tmp_path / "raw").rglob("*.jpg"))) == 1
    assert verify_manifest(tmp_path) == []


def test_tampering_is_detected(tmp_path):
    e = save_snapshot(b"evidence", tmp_path, "x", ext="txt")
    (tmp_path / e["path"]).write_bytes(b"changed")
    assert "hash mismatch" in verify_manifest(tmp_path)[0]
