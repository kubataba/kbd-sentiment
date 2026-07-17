#!/usr/bin/env python3
# example.py — score the sentiment of a Kabardian sentence using kbd-sent.txt.
#   python3 example.py "хьэр мэкъупӏэм ирожэ"
# Lexicon is lemma-keyed; a crude suffix-strip handles the most common inflections.
import re, sys, os

def norm(w):  # unify palochka variants -> U+04CF, lowercase
    w = w.lower()
    for a in "ilі|": w = w.replace(a, "ӏ")
    return w.replace("Ӏ", "ӏ")

HERE = os.path.dirname(os.path.abspath(__file__))
VAL = {}
for line in open(os.path.join(HERE, "kbd-sent.txt"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 2:
        try: VAL[p[0]] = float(p[1])
        except ValueError: pass

SUF = ["хэмкӏэ","хэм","хэр","хэ","мкӏэ","кӏэ","эри","ри","рэ","эм","эр","ыр","ым","уэ","у","щ","р","м"]

def valence(word):
    w = norm(word)
    if w in VAL: return VAL[w]
    for s in sorted(SUF, key=len, reverse=True):        # crude suffix strip
        if w.endswith(s) and len(w) - len(s) >= 3:
            for e in ("э", "ы", ""):   # prefer the vowel-restored stem (зауэм → зауэ, not зау)
                if w[:-len(s)] + e in VAL: return VAL[w[:-len(s)] + e]
    return None

def main():
    text = " ".join(sys.argv[1:]) or "лъагъуныгъэрэ насыпрэ"
    scores = []
    for tok in re.split(r"[^\w]+", text):
        if not tok: continue
        v = valence(tok)
        print(f"  {tok:20} {v if v is not None else '—'}")
        if v is not None: scores.append(v)
    if scores:
        m = sum(scores) / len(scores)
        mood = "позитив 🙂" if m > 0.15 else "негатив 🙁" if m < -0.15 else "нейтрально 😐"
        print(f"\nсредняя валентность = {m:+.2f}  →  {mood}  ({len(scores)} слов оценено)")
    else:
        print("\nни одно слово не найдено в словаре")

if __name__ == "__main__":
    main()
