from difflib import SequenceMatcher

def similarity(a: str, b: str) -> float:
  a = a.strip().lower()
  b = b.strip().lower()
  return SequenceMatcher(None, a, b).ratio()

if __name__ == "__main__":
  print(similarity("Thandi Mokoena", "Thandy Mokoena"))
  print(similarity("John smith","Khayalihle Ncama"))
  print(similarity("John Smith","john Smyth"))