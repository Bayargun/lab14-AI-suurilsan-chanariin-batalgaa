"""AI-ийн бичсэн тестүүд (Claude Opus 5.5) — ЗӨВХӨН КОД өгсөн туршилт (docstring-гүй).
 
Prompt: "Энэ Python модульд pytest тестүүд бич: зааг утга, сөрөг кейс, parametrize ашигла."
+ validators.py-ийн ЗӨВХӨН хоёр функцийн код (спецификацийн docstring-гүй).
"""
import pytest
 
from validators import is_valid_email, password_strength
 
 
@pytest.mark.parametrize("email, expected", [
    ("bold@example.com", True),
    ("boldexample.com", False),        # no '@'
    ("bold@test.com", False),          # test.com rejected
    ("bold@mytest.com", True),
    ("@example.com", True),            # code only checks '@' presence
    ("bold@@example.com", True),
    ("bold@example", True),
    ("", False),
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) is expected
 
 
@pytest.mark.parametrize("pw, expected", [
    ("abc1234", "weak"),
    ("abcd1234", "strong"),
    ("abcdefgh", "medium"),
    ("12345678", "medium"),
    ("", "weak"),
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
