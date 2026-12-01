
#This python filee is used to Validate data(email) trying to enter the database storage e.g Email with spaces
#Email with spaces or Wrong domain
#Email must be like Khaya12@example.co.za
def is_valid_email(email: str) -> bool:
    if not isinstance(email, str):
        return False
    
    email = email.strip()
    #Checks email with spaces
    if not email or " " in email:
        return False
    #reject email with out the "@"
    if email.count("@") != 1:
        return False
    #khaya12@Gmail.co.za = (khaya12) will be local And (example.co.za) is the domain
    local, domain = email.split("@", 1)
    #Rejects an empty part, such as @example.com or person@ needs to be like khaya12@gmail.co.za
    if not local or not domain:
        return False
    #Rejects domain that start with "." or ends with "."
    if domain.startswith(".") or domain.endswith("."):
        return False
    #equire atleast one dot in the email, example.com
    if "." not in domain:
        return False
    
    domain_parts = domain.split(".")
    if any(part == "" for part in domain_parts):
        return False
    if len(domain_parts[-1]) < 2:
        return False

    return True


PLACEHOLDER_NAMES = {"test", "none", "null", "unknown", "unkown", "audf", "xxx", "n/a", "na"}
#This method roughly checks only the format it does not confirm that the email address exist



#**************THiS METhOD CHECKS THE USER_NAME***************#
def is_valid_name(name: str) -> bool:
    if not isinstance(name, str):
        return False

    name = name.strip()
    if len(name) < 2:
        return False

    lower_name = name.lower()
    if lower_name in PLACEHOLDER_NAMES:
        return False
    if lower_name.isdigit():
        return False
    if not any(char.isalpha() for char in name):
        return False

    return True

#is_valid_phone accepts an empty phone (it's optional),
# but rejects numbers that are too short or too long, or that use the same digit repeatedly
def is_valid_phone(phone: str) -> bool:
    if phone is None:
        return True
    if not isinstance(phone, str):
        return False

    phone = phone.strip()
    if not phone:
        return True

    digits = "".join(char for char in phone if char.isdigit())
    if not 7 <= len(digits) <= 15:
        return False
    if len(set(digits)) == 1:
        return False

    return True

#validate runs all three and returns a list of reasons, such as
# ["invalid name", "invalid email"]. An empty list means the record is clean.
def validate(record: dict) -> list:
    problems = []
    if not isinstance(record, dict):
        return ["invalid record"]

    if not is_valid_name(record.get("name", "")):
        problems.append("invalid name")
    if not is_valid_email(record.get("email", "")):
        problems.append("invalid email")
    if not is_valid_phone(record.get("phone", "")):
        problems.append("invalid phone")
    return problems

#Records that fail here get the verdict FALSE_POSITIVE
