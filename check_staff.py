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


# ------------------------------------------------------------- туслах дүрмүүд
# Дүрмийн кодууд (README-ийн хүснэгт):
#   U* Uniqueness, C* Completeness, V* Validity, K* Consistency (C-г Completeness авсан),
#   A* Accuracy, T* Timeliness.
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # AS_OF-оос 2 жилийн өмнө

STAFF_ID_RE = re.compile(r"^S\d{5}$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яёөү]?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NAME_CHARS_RE = re.compile(r"^[А-ЯЁӨҮа-яёөү-]+$")   # кирилл + зураас (зай тусад нь K2)
LATIN_RE = re.compile(r"[A-Za-z]")


def is_placeholder(value):
    """Толины 'Дутуу утгын тохиролцоо': хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'.
    'байхгүй'-н 'ү'-г латин 'v'-ээр бичсэнийг ч мөн тооцно."""
    v = value.strip()
    if v in ("", "-", "0"):
        return True
    return v.lower().replace("v", "ү") == "мэдээлэл байхгүй"


def parse_date(value):
    """YYYY-MM-DD бөгөөд бодит огноо бол date, эс бөгөөс None."""
    if not DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def norm_name(value):
    return " ".join(value.split())


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил — доод мөр.
    U2: нэг staff_id өөр овог/нэртэй хүнд — доод мөр (U1-ээр баригдсан мөрийг давхар тоолохгүй)."""
    found = []
    seen = set()
    first_person = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue
        seen.add(key)
        person = (norm_name(r["lastname"]), norm_name(r["firstname"]))
        sid = r["staff_id"]
        if sid in first_person and first_person[sid][1] != person:
            m, (ln, fn) = first_person[sid]
            found.append((n, f"U2 {sid} мөр {m}-д {ln} {fn}-д олгогдсон"))
        else:
            first_person.setdefault(sid, (n, person))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. C2: заавал биш талбарт орлуулагч утга
    (жинхэнэ утга биш — экспорт дээр null байх ёстой)."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} хоосон/орлуулагч {r[col]!r}"))
        for col in OPTIONAL:
            if is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга {r[col]!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Утга байгаа (орлуулагч биш) үед л формат шалгана.
    V1 staff_id, V2 email формат, V3 нэг нүдэнд олон email, V4 ext_phone, V5 room,
    V6 hire_date формат/огноо, V7 hire_date as-of-оос хойш, V8 updated_at формат/огноо."""
    found = []
    for n, r in rows:
        if not is_placeholder(r["staff_id"]) and not STAFF_ID_RE.match(r["staff_id"]):
            found.append((n, f"V1 staff_id {r['staff_id']!r}"))
        email = r["email"]
        if not is_placeholder(email):
            if len(re.findall(r"[^\s,;]+@", email)) > 1:
                found.append((n, f"V3 нэг нүдэнд олон email {email!r}"))
            elif not EMAIL_RE.match(email):
                found.append((n, f"V2 email формат {email!r}"))
        if not is_placeholder(r["ext_phone"]) and not PHONE_RE.match(r["ext_phone"]):
            found.append((n, f"V4 ext_phone {r['ext_phone']!r}"))
        if not is_placeholder(r["room"]) and not ROOM_RE.match(r["room"]):
            found.append((n, f"V5 room {r['room']!r}"))
        if not is_placeholder(r["hire_date"]):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, f"V6 hire_date формат/огноо {r['hire_date']!r}"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date {r['hire_date']} > as-of {AS_OF}"))
        if not is_placeholder(r["updated_at"]) and parse_date(r["updated_at"]) is None:
            found.append((n, f"V8 updated_at формат/огноо {r['updated_at']!r}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 нэрэнд латин үсэг (эсвэл кирилл бус тэмдэгт), K2 нэрэнд илүү зай,
    K3 job_title хяналттай жагсаалтаас гадуур, K4 education яг Бакалавр/Магистр/Доктор биш."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue
            if LATIN_RE.search(v):
                latin = "".join(sorted(set(LATIN_RE.findall(v))))
                found.append((n, f"K1 {col} латин үсэг '{latin}' {v!r}"))
            elif not NAME_CHARS_RE.match(v.strip().replace(" ", "")):
                found.append((n, f"K1 {col} кирилл бус тэмдэгт {v!r}"))
            if v != v.strip() or "  " in v or " " in v.strip():
                found.append((n, f"K2 {col} илүү зай {v!r}"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтад алга {r['job_title']!r}"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K4 education {r['education']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id units.csv-д алга, A2 unit_name нь лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д алга"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid}: {r['unit_name']!r} ≠ лавлах {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). 2024-09-01 өөрөө хуучирсан биш."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} < {STALE_BEFORE}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[c] for c in qi)] == 1]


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
