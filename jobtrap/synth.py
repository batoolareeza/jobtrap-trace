"""Synthetic ad generator with PLANTED operations, so linking and the giant-blob guard
can be tested against a known answer key.

Everything here is fake and labelled synthetic. Phone numbers use the 0399 prefix,
which as far as we know is not an assigned mobile range, so they should not belong
to real people. Report this data as synthetic, never as real Pakistani results.

Planted difficulty (this is what makes it a useful test):
  * burner ops: a fresh phone number in most ads, linked only by wallet/IBAN/email/flyer
  * generic text shared across unrelated operations (text-node blob trigger)
  * one stock flyer design reused by unrelated operations (image-node blob trigger)
  * an aggregator number that reposts ads for many unrelated advertisers
  * licensed agents (clean) and fraud ops that claim inactive or unknown licences
  * Urdu script, Roman Urdu and English, Urdu digits, odd spacing, stretched letters
"""
import csv
import json
import random
import textwrap
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .beoe import BeoeRegistry
from .extractors import make_pk_iban

BASE_DATE = datetime(2026, 12, 1)
DESTS = {"Dubai": ("دبئی", "AED"), "Saudi Arabia": ("سعودی عرب", "SAR"), "Qatar": ("قطر", "QAR"),
         "Romania": ("رومانیہ", "EUR"), "Italy": ("اٹلی", "EUR"), "Portugal": ("پرتگال", "EUR"),
         "Malaysia": ("ملائیشیا", "MYR"), "Oman": ("عمان", "OMR")}
JOBS_M = {"driver": "ڈرائیور", "welder": "ویلڈر", "cleaner": "کلینر",
          "security guard": "سیکیورٹی گارڈ", "electrician": "الیکٹریشن", "salesman": "سیلز مین"}
JOBS_W = {"receptionist": "ریسیپشنسٹ", "beautician": "بیوٹیشن", "cabin crew": "کیبن کریو"}
WALLET_LABEL = {"easypaisa": ("EasyPaisa", "ایزی پیسہ"), "jazzcash": ("JazzCash", "جاز کیش")}
PLATFORMS = ["facebook_group", "tiktok_caption", "telegram_channel", "board_post"]
SCHEMES = ["done_base_visa", "dunki", "women_jobs", "generic_fraud"]
GENERIC_TEXT = "Urgent hiring! Apply now. Limited seats. Contact us today."
URDU_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

# {dest} {job} {sal} {name} {contact} {pay}
TEMPLATES = {
    "done_base_visa": {
        "en": "URGENT HIRING for {dest}! {job} needed. Salary {sal}. No interview, no IELTS, no experience needed. Done base visa guaranteed, pay after visa. {contact} {pay}",
        "ru": "{dest} ke liye {job} ki urgent bharti. Salary {sal}. Koi interview nahi, IELTS nahi, experience zaroori nahi. Done base visa, visa lagne ke baad payment. {name} {contact} {pay}",
        "ur": "{dest} کے لیے {job} کی فوری بھرتی۔ تنخواہ {sal}۔ کوئی انٹرویو نہیں، آئیلٹس نہیں۔ ڈن بیس ویزہ۔ {contact} {pay}",
    },
    "dunki": {
        "en": "Europe travel service. Game guaranteed, direct {dest} route, payment through hundi after arrival. Limited seats, urgent departure. {name} {contact}",
        "ru": "{dest} jane ka safar, game lagwayen, hundi se payment pohanchne ke baad. Seats kam hain, urgent departure. {name} {contact} {pay}",
        "ur": "{dest} جانے کا سفر، گیم گارنٹی، ادائیگی پہنچنے کے بعد ہنڈی سے۔ {contact} {pay}",
    },
    "women_jobs": {
        "en": "Female staff required in {dest}: {job}. Good looking, age 18-25. High salary {sal}, free accommodation, urgent departure. {name} {contact}",
        "ru": "{dest} mein ladies staff chahiye: {job}. Good looking, umar 18-25. Salary {sal}, rehaish free, urgent departure. {name} {contact}",
        "ur": "{dest} میں خواتین اسٹاف درکار: {job}۔ خوبصورت، عمر ١٨ سے ٢٥۔ تنخواہ {sal}، رہائش مفت۔ {contact}",
    },
    "generic_fraud": {
        "en": "Job offer letter within 24 hours! {job} in {dest}, salary {sal}. Registration fee only PKR {fee}. Limited seats, urgent departure. {name} {contact} {pay}",
        "ru": "24 ghante mein offer letter! {dest} mein {job}, salary {sal}. Sirf PKR {fee} registration fee. Seats limited, urgent departure. {name} {contact} {pay}",
        "ur": "٢٤ گھنٹے میں آفر لیٹر! {dest} میں {job}، تنخواہ {sal}۔ صرف {fee} روپے رجسٹریشن فیس۔ {contact} {pay}",
    },
}
LEGIT = ("{name} (Licence No. {lic}), {city} office. Vacancies: {n} {job} for {dest}. Requirements: "
         "{exp} years experience, valid passport, trade test and interview. Service charges as per "
         "Emigration Rules. Apply with CV at {email} or call {landline}.")
BENIGN = "Looking for a {job} in {city}. Salary PKR {sal}. Experience preferred. Apply at {email} or call {phone}."


# ---------- small helpers ----------
def fake_mobile(rng): return "0399" + "".join(rng.choice("0123456789") for _ in range(7))


def fake_landline(rng): return "051-555" + "".join(rng.choice("0123456789") for _ in range(4))


def fmt_phone(d, rng):
    return rng.choice([d, f"{d[:4]}-{d[4:]}", f"{d[:4]} {d[4:7]} {d[7:]}", f"+92{d[1:]}",
                       f"+92 {d[1:4]} {d[4:]}", f"0092-{d[1:4]}-{d[4:]}", f"92{d[1:]}"])


def slug(rng, n=6): return "".join(rng.choice("abcdefghjkmnpqrstuvwxyz") for _ in range(n))


def fake_agency(rng):
    return f"{rng.choice(['Golden', 'Global', 'Royal', 'Al-Noor', 'Star', 'Elite', 'Prime', 'Skyline'])} " \
           f"{rng.choice(['Travel & Tours', 'Visa Consultants', 'Manpower', 'Overseas Services'])}"


def noisify(text, rng, emoji=True):
    if rng.random() < 0.4:
        text = " ".join(w.upper() if rng.random() < 0.15 else w for w in text.split(" "))
    if rng.random() < 0.3:
        text = text.replace("urgent", "urgenttt").replace("URGENT", "URGENTTT").replace("visa", "visaaa")
    if emoji and rng.random() < 0.3:
        text += " " + rng.choice(["📞", "✅🔥", "🙏", "💰"])
    return text


# ---------- operations ----------
def make_ops(rng, n_ops, registry):
    inactive = [o.licence_no for o in registry.oeps if not o.is_active]
    ops = []
    for i in range(n_ops):
        phones = [fake_mobile(rng) for _ in range(rng.choice([1, 2, 3]))]
        claim = rng.choice([None, None, "inactive", "unknown"])
        ops.append({
            "id": f"OP{i + 1:02d}", "scheme": SCHEMES[i % 4], "phones": phones,
            "burner": i % 3 == 0, "wallet_no": rng.choice([phones[0], fake_mobile(rng)]),
            "wallet": rng.choice(list(WALLET_LABEL)),
            "iban": make_pk_iban("SCBL", "".join(rng.choice("0123456789") for _ in range(16))) if rng.random() < .5 else None,
            "email": f"{slug(rng)}{rng.randint(10, 99)}@gmail.com" if rng.random() < .5 else None,
            "name": fake_agency(rng) if rng.random() < .7 else None,
            "claim": claim, "claim_no": (rng.choice(inactive) if claim == "inactive" and inactive
                                         else f"9{rng.randint(100, 999)}") if claim else None,
            "lang_w": [rng.random() + .2 for _ in range(3)], "platform": rng.choice(PLATFORMS),
            "start_day": rng.randint(0, 80), "design_seed": rng.randrange(10**6),
        })
    return ops


# ---------- flyers ----------
def _font(size):
    for name in ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_flyer(design_seed, text, size=(900, 1200)):
    """Each design_seed gives a distinct block layout, so pHash tells designs apart."""
    r = random.Random(design_seed)
    w, h = size
    img = Image.new("RGB", size, tuple(r.randint(30, 225) for _ in range(3)))
    d = ImageDraw.Draw(img)
    for _ in range(r.randint(5, 8)):                       # blocks only in the margins
        zone = r.choice([(0, 0, w, 260), (0, 1030, w, h), (0, 0, 50, h), (850, 0, w, h)])
        x0, y0 = r.randint(zone[0], zone[2] - 40), r.randint(zone[1], zone[3] - 40)
        d.rectangle([x0, y0, min(zone[2], x0 + r.randint(80, 600)), min(zone[3], y0 + r.randint(60, 300))],
                    fill=tuple(r.randint(0, 255) for _ in range(3)))
    d.rectangle([60, 290, w - 60, 1000], fill=(250, 250, 245))
    for fs in range(40, 22, -2):
        lines = textwrap.wrap(text, width=int(1150 / fs * 1.05))
        if len(lines) * (fs + 12) <= 680:
            break
    y = 305
    for line in lines:
        d.text((80, y), line, fill=(15, 15, 15), font=_font(fs))
        y += fs + 12
    return img


def _save_jpeg(img, path, rng):
    scale = rng.uniform(0.7, 1.0)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    img.save(path, "JPEG", quality=rng.randint(60, 92))


def _strip_emoji(t): return "".join(c for c in t if ord(c) < 0x2000 or 0x0600 <= ord(c) <= 0x06FF)


# ---------- main generator ----------
def generate(out_dir, beoe_csv, n_ads=600, n_ops=12, seed=7, image_share=0.35):
    rng = random.Random(seed)
    out_dir = Path(out_dir)
    inbox = out_dir / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    registry = BeoeRegistry.from_csv(beoe_csv)
    active = [o for o in registry.oeps if o.is_active]
    ops = make_ops(rng, n_ops, registry)
    aggregator = fake_mobile(rng)
    flyer_cache = {}
    rows = []

    for n in range(1, n_ads + 1):
        kind = rng.choices(["op", "legit", "benign"], [0.60, 0.28, 0.12])[0]
        op = rng.choice(ops) if kind == "op" else None
        flags = {"decoy_text": 0, "decoy_aggregator": 0, "decoy_design": 0, "claims_licence": "none"}
        posted = BASE_DATE - timedelta(days=rng.randint(0, 119)) if op is None else \
            BASE_DATE - timedelta(days=max(0, 119 - op["start_day"] - rng.randint(0, 30)), hours=rng.randint(0, 23))
        lang, design_seed, scheme, platform, label = "en", None, "", rng.choice(PLATFORMS), 0

        if kind == "op":
            scheme, platform, label = op["scheme"], op["platform"], 1
            lang = rng.choices(["en", "ru", "ur"], op["lang_w"])[0]
            dest = rng.choice(list(DESTS))
            job = rng.choice(list(JOBS_W if scheme == "women_jobs" else JOBS_M))
            cur = DESTS[dest][1]
            sal = f"{cur} {rng.choice([1200, 1500, 2000, 2500, 3000])}"
            phone = fake_mobile(rng) if op["burner"] and rng.random() < .75 else rng.choice(op["phones"])
            wa = rng.random() < .7
            contact_label = {"en": "WhatsApp" if wa else "Call", "ru": "WhatsApp" if wa else "Call karein",
                             "ur": "واٹس ایپ" if wa else "رابطہ"}[lang]
            shown = fmt_phone(phone, rng)
            if lang == "ur" and rng.random() < .4:
                shown = shown.translate(URDU_DIGITS)
            contact = f"{contact_label}: {shown}"
            pay = ""
            if scheme != "women_jobs" and (op["burner"] or rng.random() < .55):
                wl = WALLET_LABEL[op["wallet"]][1 if lang == "ur" else 0]
                wno = fmt_phone(op["wallet_no"], rng)
                pay = (f"Pay via {wl} {wno}" if lang == "en" else
                       f"Payment {wl} {wno} par bhejein" if lang == "ru" else f"{wl} {wno}")
                if lang == "ur" and rng.random() < .4:
                    pay = pay.translate(URDU_DIGITS)
            if op["iban"] and rng.random() < .35:
                pay += f" IBAN {op['iban'][:4]} {op['iban'][4:8]} {op['iban'][8:12]} {op['iban'][12:16]} {op['iban'][16:20]} {op['iban'][20:]}"
            if op["email"] and rng.random() < .4:
                pay += f" Email: {op['email']}"
            name = op["name"] or ""
            if op["claim"] and rng.random() < .6:
                name += f" Licence No: {op['claim_no']}" if lang != "ur" else f" لائسنس نمبر {op['claim_no']}"
                flags["claims_licence"] = op["claim"]
            if rng.random() < .10:                                   # generic text decoy
                text = f"{GENERIC_TEXT} {contact} {pay}"
                flags["decoy_text"] = 1
            else:
                body = TEMPLATES[scheme][lang]
                text = body.format(dest=dest if lang != "ur" else DESTS[dest][0],
                                   job=job if lang != "ur" else {**JOBS_M, **JOBS_W}[job],
                                   sal=sal, name=name, contact=contact, pay=pay,
                                   fee=rng.choice([5000, 15000, 25000]))
            design_seed = 424242 if rng.random() < .10 else op["design_seed"]
            flags["decoy_design"] = int(design_seed == 424242)
        elif kind == "legit":
            o = rng.choice(active)
            dest = rng.choice(list(DESTS))
            text = LEGIT.format(name=o.name, lic=o.licence_no, city=o.city or "Lahore",
                                n=rng.choice([5, 10, 20, 50]), job=rng.choice(list(JOBS_M)), dest=dest,
                                exp=rng.choice([1, 2, 3, 5]), email=f"hr@{slug(rng, 7)}.com.pk",
                                landline=fake_landline(rng))
            design_seed = 100000 + int(o.licence_no)
        else:
            text = BENIGN.format(job=rng.choice(list(JOBS_M)), city=rng.choice(["Lahore", "Karachi", "Rawalpindi"]),
                                 sal=rng.choice([40000, 60000, 80000]), email=f"{slug(rng)}@gmail.com",
                                 phone=fmt_phone(fake_mobile(rng), rng))
            design_seed = rng.randrange(10**6)

        if rng.random() < .06 and kind != "benign":                    # aggregator reposts anyone
            text += f" Posted by JobsHub Pakistan {fmt_phone(aggregator, rng)}"
            flags["decoy_aggregator"] = 1
        text = noisify(text, rng)

        is_image = rng.random() < image_share and lang != "ur"
        repost_of = ""
        if is_image:
            fname = f"flyer_{n:04d}.jpg"
            key = (op["id"] if op else f"x{n}", design_seed)
            if key in flyer_cache and rng.random() < .5:              # exact repost, recompressed
                img, repost_of = flyer_cache[key]
            else:
                img, repost_of = draw_flyer(design_seed, _strip_emoji(text)), None
                flyer_cache[key] = (img, fname)
            _save_jpeg(img, inbox / fname, rng)
            repost_of = repost_of or ""
        else:
            fname = f"ad_{n:04d}.txt"
            (inbox / fname).write_text(text, encoding="utf-8")
        (inbox / f"{fname}.meta.json").write_text(json.dumps({
            "source_url": f"synthetic://{platform}/{fname}", "platform": platform,
            "posted_at": posted.isoformat(timespec="minutes")}), encoding="utf-8")
        rows.append({"file": fname, "kind": "image" if is_image else "text", "synthetic": 1,
                     "op_id": op["id"] if op else "", "label_risky": label, "scheme_type": scheme,
                     "language": lang, "repost_of": repost_of, **flags})

    with open(out_dir / "ground_truth.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (out_dir / "operations.json").write_text(json.dumps(
        {"aggregator_phone": aggregator, "operations": ops}, indent=1, ensure_ascii=False), encoding="utf-8")
    return {"inbox": str(inbox), "n_ads": len(rows), "n_ops": len(ops),
            "n_images": sum(r["kind"] == "image" for r in rows)}
