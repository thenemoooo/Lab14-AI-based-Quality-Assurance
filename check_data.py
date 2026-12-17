#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv [хүлээгдэж_буй_мөрийн_тоо=20]

Шалгалтууд:
  D1  багана: толгой мөр name,email,age,country,role
  D2  мөрийн тоо = хүлээгдэж буй (20)
  D3  хоосон талбар (зөвхөн зайтай утгыг ч хоосонд тооцно)
  D4  и-мэйлийн формат: локал@домэйн.tld, нэг '@', зайгүй
  D5  и-мэйлийн давхардал (том/жижиг үсэг ялгахгүй)
  D6  насны муж: бүхэл тоо, 0 < age < 120
  D7  PII эрсдэл: и-мэйлийн домэйн RFC 2606-ийн зохиомол домэйн биш
      (example.com/.org/.net, *.example, *.test) — бодит хаяг болж магадгүй

Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-ын адил).
Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
SAFE_DOMAINS = {"example.com", "example.org", "example.net"}
SAFE_SUFFIXES = (".example", ".test", ".invalid")


def is_safe_domain(domain):
    domain = domain.lower()
    return (domain in SAFE_DOMAINS
            or any(domain.endswith("." + d) for d in SAFE_DOMAINS)
            or domain.endswith(SAFE_SUFFIXES))


def check(path, expected=20):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        rows = list(enumerate(reader, start=2))

    if header != COLUMNS:
        problems.append(f"Толгой мөр: {header} — хүлээгдэж буй {COLUMNS} (D1)")

    if len(rows) != expected:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэж буй {expected} (D2)")

    emails = defaultdict(list)
    for n, r in rows:
        for col in COLUMNS:
            if (r.get(col) or "").strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон (D3)")

        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={email!r} — формат буруу (D4)")
            else:
                emails[email.lower()].append(n)
                domain = email.split("@")[1]
                if not is_safe_domain(domain):
                    problems.append(f"Мөр {n}: email={email} — бодит домэйн '{domain}', PII эрсдэл (D7)")

        age = (r.get("age") or "").strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш (D6)")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур (D6)")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан (D5)")

    print(f"Файл: {path}")
    print(f"Мөрийн тоо: {len(rows)} (хүлээгдэж буй {expected})")
    for p in problems:
        print(f"  {p}")
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй — цэвэр.")
    return problems


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэж_буй_мөрийн_тоо]")
    exp = int(sys.argv[2]) if len(sys.argv) == 3 else 20
    sys.exit(1 if check(sys.argv[1], exp) else 0)
