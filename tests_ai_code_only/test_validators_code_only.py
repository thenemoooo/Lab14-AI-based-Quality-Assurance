"""
Туршилт (Ажил 2): AI-д ЗӨВХӨН кодыг (docstring/спецификацигүй) өгч бичүүлсэн тестүүд.
Claude Opus 5.5, 2026-12-17 — prompts/ajil2.md, Prompt B.
AI кодын АНХНЫ (Starter) зан төлөвийг "үнэн" гэж үзэж бичсэн.
"""
import pytest

from validators import is_valid_email, password_strength


def test_email_without_at_is_false():
    assert is_valid_email("userexample.com") is False


def test_email_ending_with_test_com_is_false():
    assert is_valid_email("user@test.com") is False


def test_normal_email_is_true():
    assert is_valid_email("user@example.com") is True


def test_email_without_dot_in_domain_is_true():
    assert is_valid_email("a@b") is True


def test_email_with_empty_local_part_is_true():
    assert is_valid_email("@x.com") is True


def test_email_with_two_at_is_true():
    assert is_valid_email("a@b@c.com") is True


def test_test_com_check_is_case_sensitive():
    assert is_valid_email("A@TEST.COM") is True


@pytest.mark.parametrize("pw,expected", [
    ("", "weak"), ("abc1234", "weak"),
    ("abcd1234", "strong"), ("abcdefgh", "medium"), ("12345678", "medium"),
])
def test_password_strength_branches(pw, expected):
    assert password_strength(pw) == expected
