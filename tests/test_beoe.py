from pathlib import Path

from jobtrap.beoe import BeoeRegistry

REG = BeoeRegistry.from_csv(Path(__file__).resolve().parents[1] / "data" / "beoe_oep_sample.csv")


def test_active_licence_and_name():
    r = REG.check_text("Sample Orion Overseas Employment Promoters (Pvt) Ltd, Licence No. 1001")
    assert r["status"] == "licensed_active"


def test_inactive_licence():
    assert REG.check_text("Our licence no: 1006, apply now")["status"] == "licence_inactive"


def test_unknown_licence_claim():
    assert REG.check_text("Licence # 9123 genuine agent")["status"] == "licence_claimed_not_in_list"


def test_urdu_licence_keyword():
    assert REG.check_text("لائسنس نمبر 1006")["status"] == "licence_inactive"


def test_name_with_wrong_number_is_flagged():
    r = REG.check_text("Sample Orion Overseas Employment Promoters, licence 1006")
    assert r["status"] == "licence_name_mismatch"


def test_no_claim():
    assert REG.check_text("Urgent hiring, call now")["status"] == "no_licence_claim"


def test_fuzzy_name():
    hit = REG.match_name("Sample Orion Overseas Employment Promoter Pvt Ltd")
    assert hit and hit[0].licence_no == "1001"
