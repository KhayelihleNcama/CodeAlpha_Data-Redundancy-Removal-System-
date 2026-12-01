from difflib import SequenceMatcher
from db import get_connection
#near_duplicates.py: the typo catcher

#This handles cases the exact check misses, like Thandy vs Thandi

#similarity scores two pieces of text from
#0.0 (nothing alike) to 1.0 (identical), using Python's built-in difflib
def similarity(a: str, b: str) -> float:
  a = a.strip().lower()
  b = b.strip().lower()
  return SequenceMatcher(None, a, b).ratio()
#find_closest compares the new record's name and email against
# every stored record, and returns the closest match with its score.
def find_closet(conn,name:str,email:str):
  best_id,best_score = None,0.0
  with conn.cursor() as cur:
    cur.execute("SELECT id,name,email FROM Customers")
    for row_id, row_name, row_email in cur.fetchall():
      score = (similarity(name,row_name or "") + similarity(email,row_email or "") / 2)
      best_id,best_score = row_id, score
  return best_id, round(best_score,2)


if __name__ == "__main__":
  
  conn = get_connection()
  print(find_closet(conn,"Thandy Mokoena", "thandi.mokena@gmail.com"))
  print(find_closet(conn,"Brian Cooper","brian@xyz.org"))
  conn.close()
