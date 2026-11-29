import csv, sys
sys.path.insert(0, "app")
from near_duplicates import score_pair

rows = list(csv.DictReader(open("data/labeled_pairs.csv", encoding="utf-8")))
scored = []
for r in rows:
    a = {k[:-2]: v for k, v in r.items() if k.endswith("_a")}
    b = {k[:-2]: v for k, v in r.items() if k.endswith("_b")}
    scored.append((score_pair(a, b), r["is_duplicate"] == "1"))

print("thr  prec  recall  FPR   TP FP FN TN")
for t in range(60, 100, 5):
    tp = sum(s >= t and d for s, d in scored)
    fp = sum(s >= t and not d for s, d in scored)
    fn = sum(s < t and d for s, d in scored)
    tn = sum(s < t and not d for s, d in scored)
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    fpr = fp / (fp + tn) if fp + tn else 0
    print(f"{t:>3}  {prec:.2f}  {rec:.2f}    {fpr:.2f}  {tp:>2} {fp:>2} {fn:>2} {tn:>2}")