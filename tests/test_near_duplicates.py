from near_duplicates import score_pair, classify, norm_phone

def test_phone_formats_match():
    assert norm_phone("+27 82 123 4567") == norm_phone("0821234567")

def test_same_person_different_formatting_is_near_duplicate():
    a = {"name": "John Smith", "email": "john@example.com", "phone": "0821234567"}
    b = {"name": "john  SMITH", "email": "JOHN@example.com", "phone": "082 123 4567"}
    assert classify(score_pair(a, b)) == "REDUNDANT_NEAR"

def test_same_name_different_person_is_unique():
    a = {"name": "John Smith", "email": "john@example.com", "phone": "0821234567"}
    b = {"name": "John Smith", "email": "john.smith@other.com", "phone": "0731112222"}
    assert classify(score_pair(a, b)) == "UNIQUE"

def test_missing_phone_does_not_break_scoring():
    a = {"name": "Sipho Dlamini", "email": "s@x.com", "phone": None}
    b = {"name": "Sipho Dlamini", "email": "s@x.com", "phone": "0841112233"}
    assert score_pair(a, b) >= 90