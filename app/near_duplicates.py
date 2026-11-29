import re
from rapidfuzz import fuzz

NEAR_THRESHOLD = 90    # >= this: REDUNDANT_NEAR (rejected)
REVIEW_THRESHOLD = 75  # >= this and < NEAR: quarantined for human review

WEIGHTS = {"name": 0.5, "email": 0.3, "phone": 0.2}


def norm_name(s):
    s = re.sub(r"[^a-z\s]", " ", (s or "").lower())
    return " ".join(s.split())


def norm_email(s):
    return (s or "").strip().lower()


def norm_phone(s):
    # last 9 digits, so 0821234567 and +27 82 123 4567 compare equal
    return re.sub(r"\D", "", s or "")[-9:]


def _email_score(a, b):
    if not a or not b:
        return None
    if a == b:
        return 100.0
    la, _, da = a.partition("@")
    lb, _, db = b.partition("@")
    factor = 0.8 if da == db else 0.4
    return fuzz.ratio(la, lb) * factor


def _phone_score(a, b):
    if not a or not b:
        return None
    return 100.0 if a == b else 0.0


def score_pair(a: dict, b: dict) -> float:
    """Weighted similarity 0-100. Fields missing on either side are skipped
    and the remaining weights are renormalized."""
    parts = {
        "name": fuzz.token_sort_ratio(norm_name(a.get("name")), norm_name(b.get("name"))),
        "email": _email_score(norm_email(a.get("email")), norm_email(b.get("email"))),
        "phone": _phone_score(norm_phone(a.get("phone")), norm_phone(b.get("phone"))),
    }
    used = {k: v for k, v in parts.items() if v is not None}
    total = sum(WEIGHTS[k] for k in used)
    return round(sum(WEIGHTS[k] * v for k, v in used.items()) / total, 1)


def classify(score: float) -> str:
    if score >= NEAR_THRESHOLD:
        return "REDUNDANT_NEAR"
    if score >= REVIEW_THRESHOLD:
        return "REVIEW"
    return "UNIQUE"


def find_closest(conn, name, email, phone):
    """Return (id, score) of the best match among blocked candidates,
    or (None, 0.0). Blocking avoids comparing against every row."""
    new = {"name": name, "email": email, "phone": phone}
    em = norm_email(email)
    domain = em.partition("@")[2]
    initial = norm_name(name)[:1]
    cur = conn.cursor()
    cur.execute(
        r"""SELECT id, name, email, phone FROM Customers
            WHERE lower(email) = %s
               OR (%s <> '' AND right(regexp_replace(coalesce(phone,''), '\D', '', 'g'), 9) = %s)
               OR (split_part(lower(email), '@', 2) = %s
                   AND lower(left(name, 1)) = %s)""",
        (em, norm_phone(phone), norm_phone(phone), domain, initial),
    )
    best_id, best = None, 0.0
    for rid, n, e, p in cur.fetchall():
        s = score_pair(new, {"name": n, "email": e, "phone": p})
        if s > best:
            best_id, best = rid, s
    return best_id, best
