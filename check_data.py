import csv
import re
import sys

path = sys.argv[1]

with open(path, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print(f"Мөрийн тоо: {len(rows)}")

problems = 0
seen_emails = {}

for n, row in enumerate(rows, start=2):

    # TODO 1 — Хоосон талбар шалгах
    for field, value in row.items():
        if value is None or value.strip() == "":
            print(f"Мөр {n}: {field} хоосон")
            problems += 1

    # TODO 2 — Нас шалгах
    try:
        age = int(row["age"])

        if not (0 < age < 120):
            print(f"Мөр {n}: age={age} — мужаас гадуур")
            problems += 1

    except (ValueError, TypeError):
        print(f"Мөр {n}: age тоо биш")
        problems += 1

    # TODO 3 — Email формат шалгах
    email = row["email"].strip() if row["email"] else ""

    if email and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is None:
        print(f"Мөр {n}: email формат буруу ({email})")
        problems += 1

    # TODO 4 — Email давхардал шалгах
    if email:
        if email in seen_emails:
            print(f"Мөр {seen_emails[email]}, {n}: {email} давхардсан")
            problems += 1
        else:
            seen_emails[email] = n

print(f"Нийт асуудал: {problems}")