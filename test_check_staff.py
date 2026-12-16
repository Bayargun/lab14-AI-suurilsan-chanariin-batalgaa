"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).
 
Ажиллуулах:  pytest -v
"""
from check_staff import (check_accuracy, check_completeness, check_consistency, check_timeliness,
                         check_uniqueness, check_validity, is_placeholder, k_anonymity)
 
UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}
 
 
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
 
 
def codes(found):
    return [why.split()[0] for _, why in found]
 
 
# ------------------------------------------------------------------ Uniqueness
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]
 
 
def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []
 
 
def test_u2_same_id_other_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    found = check_uniqueness(rows)
    assert [(n, c) for (n, _), c in zip(found, codes(found))] == [(3, "U2")]
 
 
def test_u2_same_id_same_person_other_fields_is_not_u2():
    # same person (same id + name) with another phone is not "ID given to another person"
    rows = rows_of(row(), row(ext_phone="9999"))
    assert check_uniqueness(rows) == []
 
 
# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_email_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == ["C1"]
 
 
def test_c2_placeholder_in_optional_field_including_misspelled():
    rows = rows_of(row(room="мэдээлэл байхгүй"), row(room="мэдээлэл байхгvй"),  # latin 'v'
                   row(ext_phone="0"), row(room="-"), row(room=" "))
    assert [n for n, _ in check_completeness(rows)] == [2, 3, 4, 5, 6]
 
 
def test_completeness_clean_row_and_truly_empty_optional_field_are_not_flagged():
    rows = rows_of(row(), row(room="", ext_phone=""))
    assert check_completeness(rows) == []
 
 
def test_placeholder_helper():
    assert is_placeholder("  ") and is_placeholder("Мэдээлэл  байхгүй")
    assert not is_placeholder("304") and not is_placeholder("Бат")
 
 
# ------------------------------------------------------------------ Validity
def test_v1_v2_email_problems_are_found():
    rows = rows_of(row(email="a.b@example"), row(email="a@@example.edu"), row(email="a.bexample.edu"),
                   row(email="a@example.edu."), row(email="a@example.edu; b@example.edu"))
    assert codes(check_validity(rows)) == ["V1", "V1", "V1", "V1", "V2"]
 
 
def test_v3_v4_dates_are_found():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="15.03.2019"),
                   row(hire_date="2026-13-01"), row(hire_date="2026-09-02"))
    assert codes(check_validity(rows)) == ["V3", "V3", "V3", "V4"]
 
 
def test_validity_clean_and_boundaries_are_not_flagged():
    # hire_date == as-of is allowed ("as-of-оос хойш байж болохгүй"), room with a Cyrillic letter is valid
    rows = rows_of(row(), row(hire_date="2026-09-01", room="321а", ext_phone="0001"))
    assert check_validity(rows) == []
 
 
def test_validity_skips_placeholders_no_double_count():
    # empty email is Completeness (C1), not Validity
    rows = rows_of(row(email="", room="-", ext_phone="0"))
    assert check_validity(rows) == []
 
 
# ------------------------------------------------------------------ Consistency
def test_k1_latin_homoglyph_in_name_is_found():
    rows = rows_of(row(firstname="Tэмүүлэн"), row(lastname="Эpдэнэ"))  # latin T, latin p
    assert codes(check_consistency(rows)) == ["K1", "K1"]
 
 
def test_k2_k3_spaces_and_education_list():
    rows = rows_of(row(firstname=" Болд"), row(lastname="Бат  "), row(education="магистр"),
                   row(education="MSc"), row(education="Магистр "))
    assert codes(check_consistency(rows)) == ["K2", "K2", "K3", "K3", "K3"]
 
 
def test_consistency_clean_and_hyphenated_name_are_not_flagged():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", education="Доктор", job_title="Дэд профессор"))
    assert check_consistency(rows) == []
 
 
# ------------------------------------------------------------------ Accuracy
def test_a1_a2_reference_mismatch_is_found():
    rows = rows_of(row(unit_id="U99"), row(unit_id="U02", unit_name="Компьютерийн ухааны тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == ["A1", "A2"]
 
 
def test_accuracy_matching_unit_is_not_flagged():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []
 
 
# ------------------------------------------------------------------ Timeliness
def test_t1_updated_before_2024_09_01_is_stale():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-06"))
    assert [n for n, _ in check_timeliness(rows)] == [2, 3]
 
 
def test_t1_boundary_2024_09_01_is_not_stale():
    rows = rows_of(row(updated_at="2024-09-01"), row())
    assert check_timeliness(rows) == []
 
 
# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_returns_unique_combinations_only():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]
