import hashlib

#fingerprint.py: turns an email into an ID code
#
def normalize_email(email: str) -> str:
    #if email isn't text return empty
    if not isinstance(email, str):
        return ""

    email = email.strip().lower()
    if not email or "@" not in email:
        return email

    local, domain = email.rsplit("@", 1)
    local = local.split("+", 1)[0]
    if domain in ("gmail.com", "googlemail.com"):
        local = local.replace(".", "")
        domain = "gmail.com"
    return f"{local}@{domain}"

#This applies Gmail-specific rules only to Gmail domains.
# It doesn’t verify whether the address is valid or exists.

#******************************************************************************************
#runs that cleaned email through SHA-256 and returns a 64-character code.
#  The same inbox always gives the same code, and a different inbox gives a different one.
def make_fingerprint(email: str) -> str:
    clean = normalize_email(email)
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()

