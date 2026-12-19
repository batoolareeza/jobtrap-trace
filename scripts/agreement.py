"""Compute Cohen's kappa between two labellers (SPEC Day 2).

Supports either two separate CSV files (matched by ``ad_id``):
    python scripts/agreement.py labels_a.csv labels_b.csv --col label

Or one shared CSV exported by export_for_labelling.py with two label columns:
    python scripts/agreement.py data/labelling_batch.csv --col-a label_1 --col-b label_2
"""
import argparse
import csv
from collections import Counter
from pathlib import Path


def cohens_kappa(labels_a: list[str], labels_b: list[str]) -> dict:
    """Return observed agreement, expected agreement, Cohen's kappa, and counts."""
    if len(labels_a) != len(labels_b):
        raise ValueError("Label lists must have the same length")
    n = len(labels_a)
    if n == 0:
        raise ValueError("No overlapping non-empty labels to compare")

    agree = sum(a == b for a, b in zip(labels_a, labels_b))
    p_o = agree / n
    counts_a = Counter(labels_a)
    counts_b = Counter(labels_b)
    categories = set(counts_a) | set(counts_b)
    p_e = sum((counts_a[c] / n) * (counts_b[c] / n) for c in categories)
    kappa = 1.0 if p_e == 1.0 and p_o == 1.0 else (0.0 if p_e == 1.0 else (p_o - p_e) / (1.0 - p_e))
    return {
        "n": n,
        "agree": agree,
        "observed_agreement": round(p_o, 4),
        "expected_agreement": round(p_e, 4),
        "kappa": round(kappa, 4),
    }


def _read_csv_map(path: Path, key_col: str, val_col: str) -> dict[str, str]:
    with open(path, newline="", encoding="utf-8") as f:
        return {
            row[key_col].strip(): row[val_col].strip()
            for row in csv.DictReader(f)
            if row.get(key_col, "").strip()
        }


def _compare_maps(map_a: dict[str, str], map_b: dict[str, str]) -> dict:
    shared = [k for k in map_a if k in map_b and map_a[k] != "" and map_b[k] != ""]
    labels_a = [map_a[k] for k in shared]
    labels_b = [map_b[k] for k in shared]
    disagreements = [
        {"ad_id": k, "a": map_a[k], "b": map_b[k]}
        for k in shared if map_a[k] != map_b[k]
    ]
    return {**cohens_kappa(labels_a, labels_b), "disagreements": disagreements}


def compare_two_files(path_a: Path, path_b: Path, col: str = "label", id_col: str = "ad_id") -> dict:
    return _compare_maps(_read_csv_map(path_a, id_col, col), _read_csv_map(path_b, id_col, col))


def compare_two_columns(path: Path, col_a: str = "label_1", col_b: str = "label_2", id_col: str = "ad_id") -> dict:
    return _compare_maps(_read_csv_map(path, id_col, col_a), _read_csv_map(path, id_col, col_b))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file_a")
    ap.add_argument("file_b", nargs="?")
    ap.add_argument("--col", default="label")
    ap.add_argument("--col-a", default="label_1")
    ap.add_argument("--col-b", default="label_2")
    ap.add_argument("--id-col", default="ad_id")
    args = ap.parse_args()

    if args.file_b:
        res = compare_two_files(Path(args.file_a), Path(args.file_b), col=args.col, id_col=args.id_col)
    else:
        res = compare_two_columns(Path(args.file_a), col_a=args.col_a, col_b=args.col_b, id_col=args.id_col)

    print(
        f"Compared {res['n']} ads: agree={res['agree']}/{res['n']} "
        f"({res['observed_agreement']:.2%}), expected={res['expected_agreement']:.2%}, "
        f"kappa={res['kappa']:.4f}"
    )
    if res["disagreements"]:
        print(f"Disagreements ({len(res['disagreements'])}):")
        for d in res["disagreements"][:20]:
            print(f"  {d['ad_id']}: {d['a']} vs {d['b']}")


if __name__ == "__main__":
    main()
