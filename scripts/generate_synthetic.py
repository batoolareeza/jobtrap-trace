"""Usage: python scripts/generate_synthetic.py --out data/synthetic --n-ads 600"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jobtrap.synth import generate  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="data/synthetic")
ap.add_argument("--beoe", default="data/beoe_oep_sample.csv")
ap.add_argument("--n-ads", type=int, default=600)
ap.add_argument("--n-ops", type=int, default=12)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
print(generate(a.out, a.beoe, a.n_ads, a.n_ops, a.seed))
