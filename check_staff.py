#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ---------------------------------------------------------------- туслах дүрмүүд
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # толь: "< 2024-09-01" бол хуучирсан
 
# Нүдэнд ижил харагдах латин үсгийг кирилл рүү буулгана (зөвхөн орлуулагч илрүүлэхэд).
_LATIN_LOOKALIKE = str.maketrans({"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х",
                                  "y": "у", "v": "ү", "k": "к", "m": "м", "h": "н", "t": "т", "b": "в"})
_CYR_NAME = re.compile(r"[А-ЯЁӨҮа-яёөү]+(?:-[А-ЯЁӨҮа-яёөү]+)*")
_EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
 
 
def is_placeholder(value):
    """Толь: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' (буруу үсэгтэй хувилбар ч) = утгагүй утга."""
    v = value.strip().lower().translate(_LATIN_LOOKALIKE)
    v = re.sub(r"\s+", " ", v)
    return v in ("", "-", "0") or re.fullmatch(r"мэдээлэл байхг[үу]й", v) is not None
 
 
def parse_date(value):
    """YYYY-MM-DD бөгөөд жинхэнэ огноо бол date, үгүй бол None."""
    if not _DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None
 
 
# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 яг ижил мөр (доод хуулбар), U2 нэг staff_id өөр овог/нэртэй хүнд (доод мөр)."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    owner = {}
    for n, r in rows:
        person = (r["lastname"].strip(), r["firstname"].strip())
        sid = r["staff_id"]
        if sid in owner and owner[sid][1] != person:
            found.append((n, f"U2 {sid} мөр {owner[sid][0]}-д өөр хүнд олгогдсон"))
        owner.setdefault(sid, (n, person))
    return sorted(found)
 
 
# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 заавал талбар хоосон/орлуулагч; C2 заавал биш талбарт орлуулагч бичигдсэн ('-', '0', 'мэдээлэл байхгүй', зай)."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} хоосон/орлуулагч ({r[f]!r})"))
        for f in OPTIONAL:
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found
 
 
# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Утга байгаа (орлуулагч биш) үед л формат шалгана.
    V1 email формат; V2 нэг нүдэнд олон email; V3 огнооны формат/жинхэнэ огноо;
    V4 hire_date as-of-оос хойш; V5 staff_id формат; V6 ext_phone 4 орон; V7 room формат."""
    found = []
    for n, r in rows:
        e = r["email"]
        if not is_placeholder(e) and not _EMAIL.fullmatch(e):
            if e.count("@") >= 2 and re.search(r"[;,\s]", e.strip()):
                found.append((n, f"V2 нэг нүдэнд олон email ({e!r})"))
            else:
                found.append((n, f"V1 email формат ({e!r})"))
        for f in ("hire_date", "updated_at"):
            if not is_placeholder(r[f]) and parse_date(r[f]) is None:
                found.append((n, f"V3 {f} YYYY-MM-DD жинхэнэ огноо биш ({r[f]!r})"))
        h = parse_date(r["hire_date"])
        if h is not None and h > AS_OF:
            found.append((n, f"V4 hire_date as-of {AS_OF}-оос хойш ({r['hire_date']})"))
        if not is_placeholder(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V5 staff_id формат ({r['staff_id']!r})"))
        if r["ext_phone"] != "" and not is_placeholder(r["ext_phone"]) and not re.fullmatch(r"\d{4}", r["ext_phone"]):
            found.append((n, f"V6 ext_phone 4 орон биш ({r['ext_phone']!r})"))
        if r["room"] != "" and not is_placeholder(r["room"]) and not re.fullmatch(r"\d{3}[а-яёөү]?", r["room"]):
            found.append((n, f"V7 room формат ({r['room']!r})"))
    return found
 
 
# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 овог/нэрэнд кирилл бус (латин) үсэг; K2 овог/нэрэнд илүү зай;
    K3 education хяналттай жагсаалтаас гадуур; K4 job_title хяналттай жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {f} илүү зай ({v!r})"))
            if not _CYR_NAME.fullmatch(v.strip()):
                bad = "".join(sorted({c for c in v.strip() if not re.match(r"[А-ЯЁӨҮа-яёөү-]", c)}))
                found.append((n, f"K1 {f} кирилл бус тэмдэгт {bad!r} ({v.strip()!r})"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K3 education жагсаалтаас гадуур ({r['education']!r})"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
    return found
 
 
# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id units.csv-д байхгүй; A2 unit_name нь лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} лавлахад байхгүй"))
        elif not is_placeholder(name) and name != units[uid]:
            found.append((n, f"A2 {uid}: {name!r} ≠ лавлах {units[uid]!r}"))
    return found
 
 
# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). 2024-09-01 өөрөө хуучирсан БИШ."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} < {STALE_BEFORE}"))
    return found
 
 
# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
