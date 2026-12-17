"""
AI-аар үүсгэсэн тестүүд (Claude Opus 5.5, 2026-12-17) — prompts/ajil2.md.
Оролт: validators.py БҮТНЭЭРЭЭ (спецификаци docstring + код).
Дүрэм: код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бичсэн —
унасан тест нь олдвор.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
# Спец 1: '@' тэмдэгт яг НЭГ байх ёстой.
def test_email_r1_single_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_r1_no_at_is_invalid():
    assert is_valid_email("user.example.com") is False


def test_email_r1_two_at_is_invalid():
    assert is_valid_email("a@b@example.com") is False


def test_email_r1_double_at_adjacent_is_invalid():
    assert is_valid_email("a@@example.com") is False


# Спец 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой.
def test_email_r2_domain_without_dot_is_invalid():
    assert is_valid_email("user@localhost") is False


def test_email_r2_dot_only_in_local_part_is_invalid():
    assert is_valid_email("first.last@examplecom") is False


def test_email_r2_minimal_domain_b_co_is_valid():
    assert is_valid_email("a@b.co") is True


def test_email_r2_dot_right_after_at_is_valid_by_literal_spec():
    # СПЕЦ ТОДОРХОЙГҮЙ (README, Ажил 2): спец 2 нь зөвхөн "'@'-ийн дараа дор хаяж нэг '.'"
    # гэнэ. ".com"-д '.' бий → үгчилсэн уншлагаар True. AI "цэгийн өмнө нэр байх ёстой"
    # гэж толинд байхгүй дүрэм нэмж False гэж бичсэнийг засав (тестийг устгаагүй).
    assert is_valid_email("a@.com") is True


# Спец 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
def test_email_r3_empty_local_part_is_invalid():
    assert is_valid_email("@example.com") is False


def test_email_r3_one_char_local_part_is_valid():
    assert is_valid_email("a@example.com") is True


# Спец 4: test.com домэйныг хүлээж авахгүй.
def test_email_r4_test_com_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_email_r4_test_com_uppercase_is_rejected():
    # домэйн нэр том/жижиг үсэг ялгадаггүй
    assert is_valid_email("A@TEST.COM") is False


def test_email_r4_domain_merely_containing_test_is_valid():
    assert is_valid_email("user@mytest.com") is True


def test_email_empty_string_is_invalid():
    assert is_valid_email("") is False


# ------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a1", "abcd123"])  # 0, 2, 7 тэмдэгт
def test_pw_weak_when_shorter_than_8(pw):
    assert password_strength(pw) == "weak"


def test_pw_boundary_7_chars_with_digit_and_letter_is_weak():
    assert password_strength("abc1234") == "weak"


def test_pw_boundary_8_chars_with_digit_and_letter_is_strong():
    assert password_strength("abcd1234") == "strong"


def test_pw_8_letters_no_digit_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_pw_8_digits_no_letter_is_medium():
    assert password_strength("12345678") == "medium"


def test_pw_8_symbols_no_digit_no_letter_is_medium():
    assert password_strength("!!!!!!!!") == "medium"


def test_pw_long_with_digit_and_letter_is_strong():
    assert password_strength("correcthorse42battery") == "strong"
