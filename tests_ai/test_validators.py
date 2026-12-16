"""AI-ийн бичсэн тестүүд (Claude Opus 5.5, Anthropic) — validators.py, Ажил 2.
 
Prompt: Лекц 14-ийн загвар — файлыг БҮТНЭЭР (docstring-спецификаци + код) өгч:
"Энэ модульд pytest тестүүд бич. Спецификаци нь docstring-д. Код спецификациас
зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич. Зааг утга, сөрөг кейс, parametrize ашигла."
"""
import pytest
 
from validators import is_valid_email, password_strength
 
 
# ---------------- is_valid_email: spec rule 1..4 ----------------
 
@pytest.mark.parametrize("email", [
    "bold@example.com",
    "a@b.co",
    "first.last@mail.example.mn",
    "user+tag@domain.org",
])
def test_email_valid_examples(email):
    assert is_valid_email(email) is True
 
 
@pytest.mark.parametrize("email", [
    "boldexample.com",        # rule 1: no '@'
    "bold@@example.com",      # rule 1: two '@'
    "a@b@c.com",              # rule 1: two '@'
])
def test_email_requires_exactly_one_at(email):
    assert is_valid_email(email) is False
 
 
@pytest.mark.parametrize("email", [
    "bold@example",           # rule 2: no '.' after '@'
    "bold@localhost",
])
def test_email_requires_dot_after_at(email):
    assert is_valid_email(email) is False
 
 
def test_email_dot_only_before_at_is_not_enough():
    # rule 2: the '.' must be AFTER the '@'
    assert is_valid_email("first.last@localhost") is False
 
 
def test_email_requires_nonempty_local_part():
    # rule 3
    assert is_valid_email("@example.com") is False
 
 
def test_email_rejects_test_com_domain():
    # rule 4
    assert is_valid_email("bold@test.com") is False
 
 
def test_email_test_com_is_case_insensitive():
    # rule 4: domain names are case-insensitive
    assert is_valid_email("BOLD@TEST.COM") is False
 
 
def test_email_other_domain_containing_test_is_accepted():
    # rule 4 bans only test.com, not e.g. mytest.com
    assert is_valid_email("bold@mytest.com") is True
 
 
def test_email_empty_domain_label():
    # "a@.com": there IS a '.' after '@', but the domain name before it is empty.
    # SPEC UNCLEAR: rule 2 only requires a '.' after '@'. Decision (README, Ажил 2):
    # follow the spec literally and do not invent a rule -> valid.
    assert is_valid_email("a@.com") is True
 
 
def test_email_empty_string():
    assert is_valid_email("") is False
 
 
# ---------------- password_strength ----------------
 
@pytest.mark.parametrize("pw", ["", "a", "abc1234", "1234567"])
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"
 
 
@pytest.mark.parametrize("pw", ["abcdefgh", "12345678", "!!!!!!!!", "abcdefg!"])
def test_password_8_plus_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"
 
 
@pytest.mark.parametrize("pw", ["abcdefg1", "1234567a", "Passw0rd!", "a1" * 10])
def test_password_8_plus_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"
 
 
def test_password_boundary_exactly_8_chars():
    assert password_strength("abcd1234") == "strong"
    assert password_strength("abc1234") == "weak"
