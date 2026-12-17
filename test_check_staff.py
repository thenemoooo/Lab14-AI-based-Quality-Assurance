"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import check_uniqueness


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# TODO: U2 болон бусад 5 хэмжүүрийн тестүүд


# ------------------------------------------------------------------ Uniqueness (U2)
from check_staff import (check_completeness, check_validity, check_consistency,
                         check_accuracy, check_timeliness, k_anonymity, is_placeholder)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def codes(found):
    return [(n, why.split()[0]) for n, why in found]


def test_u2_same_id_different_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Сүх", firstname="Оюун", email="oyun.s@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_other_fields_differ_is_not_u2():
    # Ижил хүн (овог, нэр ижил) — өөр нэгжид шилжсэн ч staff_id-ийн зөрчил биш
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_uniqueness(rows) == []


def test_u1_exact_duplicate_is_not_counted_again_as_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_email_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


@pytest.mark.parametrize("value", ["", " ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c2_placeholders_in_optional_room_are_found(value):
    # 'байхгvй' — 'ү'-ийн оронд латин 'v' (толинд анхааруулсан)
    assert codes(check_completeness(rows_of(row(room=value)))) == [(2, "C2")]


def test_c_clean_row_has_no_completeness_violation():
    assert check_completeness(rows_of(row())) == []


def test_placeholder_does_not_treat_real_values_as_missing():
    assert not is_placeholder("304") and not is_placeholder("1000") and not is_placeholder("Бат")


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email", ["a.b@example", "a.b@example.edu.", "a@@example.edu", "a.bexample.edu"])
def test_v2_bad_email_format_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V2")]


@pytest.mark.parametrize("email", ["a@example.edu; b@example.edu", "a@example.edu,b@example.edu",
                                   "a@example.edu b@example.edu"])
def test_v3_two_emails_in_one_cell_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V3")]


@pytest.mark.parametrize("value", ["2019/03/15", "15.03.2019", "2026-13-01", "2025-02-30"])
def test_v6_bad_hire_date_is_found(value):
    assert codes(check_validity(rows_of(row(hire_date=value)))) == [(2, "V6")]


def test_v7_hire_date_after_as_of_is_found():
    assert codes(check_validity(rows_of(row(hire_date="2026-09-02")))) == [(2, "V7")]


def test_v7_hire_date_equal_to_as_of_is_valid():
    # зааг: "as-of огнооноос ХОЙШ байж болохгүй" — яг 2026-09-01 зөвшөөрөгдөнө
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


@pytest.mark.parametrize("phone,room", [("123", "304"), ("12345", "304"), ("1234", "30"), ("1234", "304a")])
def test_v4_v5_phone_and_room_format(phone, room):
    # room '304a' — латин 'a' (кирилл 'а' биш)
    assert len(check_validity(rows_of(row(ext_phone=phone, room=room)))) == 1


def test_v_clean_row_and_cyrillic_room_letter_are_valid():
    assert check_validity(rows_of(row(), row(room="321а"))) == []


def test_v_placeholder_is_not_double_counted_as_invalid():
    # орлуулагч нь Completeness-д л тоологдоно, Validity-д биш
    assert check_validity(rows_of(row(ext_phone="0", room="-", email=""))) == []


# ------------------------------------------------------------------ Consistency
def test_k1_latin_letter_in_name_is_found():
    # 'Tэмүүлэн' — эхний үсэг латин 'T'; 'Жaргал' — латин 'a'
    found = codes(check_consistency(rows_of(row(firstname="Tэмүүлэн"), row(lastname="Жaргал"))))
    assert found == [(2, "K1"), (3, "K1")]


def test_k2_extra_spaces_in_name_are_found():
    found = codes(check_consistency(rows_of(row(lastname=" Сүх"), row(firstname="Бат "),
                                            row(lastname="Номин  "))))
    assert found == [(2, "K2"), (3, "K2"), (4, "K2")]


@pytest.mark.parametrize("edu", ["MSc", "Master", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"])
def test_k4_education_outside_list_is_found(edu):
    assert codes(check_consistency(rows_of(row(education=edu)))) == [(2, "K4")]


def test_k3_job_title_outside_list_is_found():
    assert codes(check_consistency(rows_of(row(job_title="Лаборант")))) == [(2, "K3")]


def test_k_clean_names_with_hyphen_and_all_list_values_pass():
    rows = rows_of(row(), row(lastname="Мөнх-Эрдэнэ", job_title="Ахлах мэргэжилтэн", education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_id="U02", unit_name="Компьютерийн ухааны тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a_matching_unit_is_clean():
    assert check_accuracy(rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим")), UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_updated_before_2024_09_01_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t1_updated_exactly_2024_09_01_is_not_stale():
    # зааг: "< 2024-09-01" — яг 2024-09-01 хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t1_clean_recent_row_is_not_stale():
    assert check_timeliness(rows_of(row())) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination_is_reported():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_shared_combinations_report_nothing():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []
