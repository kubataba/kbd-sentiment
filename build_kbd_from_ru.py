#!/usr/bin/env python3
# Kabardian via the Russian pivot: kbd headword -> Russian head gloss (kabrudict.csv, Адыгэ-урыс block)
#   -> kbd-gloss.txt (Russian pivot for embeddings)  and  kbd-sent.txt (valence via ru-sent.txt, centered).
# Only the FIRST ama-dict-text block (kbd->ru dict) is used; <i>/<b> spans (Kabardian examples, sense
# numbers, sub-lemmas) are removed so the core Russian meaning is left — kills the dilution.
import csv, re, statistics, sys
csv.field_size_limit(10**7)
ru_valence = {}
for line in open("SayFableUltra/rudata/ru-sent.txt", encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p)==2:
        try: ru_valence[p[0]] = float(p[1])
        except: pass
# Palochka normalization: the dict writes palochka as Latin I (U+0049 → lowercases to Latin i);
# real Kabardian text uses Cyrillic palochka ӏ (U+04CF). Unify ALL variants → U+04CF so keys match
# whatever the input uses. (Russia has no standard Kabardian keyboard, so sources mix I / l / ӏ / і / |.)
def norm_kbd(w: str) -> str:
    w = w.replace("\t", " ").split()[0].lower() if w.strip() else ""   # guard: no stray tabs in the key
    w = w.strip()
    return (w.replace("i", "ӏ").replace("l", "ӏ")   # Latin i (from I) / l
             .replace("і", "ӏ").replace("|", "ӏ")  # Cyrillic і / pipe
             .replace("Ӏ", "ӏ"))                     # uppercase palochka (if any survived)

FIRST_DIV = re.compile(r"ama-dict-text[^>]*>(.*?)</div>", re.S)
I_OR_B    = re.compile(r"<(i|b)>.*?</\1>", re.S)
TAG       = re.compile(r"<[^>]+>")
WORD      = re.compile(r"[а-яёА-ЯЁ]+")

gloss, valence_raw = {}, {}
tot = 0
with open("morph-src/sources/kaikki/kbd/kabrudict.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        kbd = norm_kbd(row.get("word") or "")
        if not kbd: continue
        tot += 1
        m = FIRST_DIV.search(row.get("translation") or "")
        if not m: continue
        seg = I_OR_B.sub(" ", m.group(1))       # drop Kabardian examples / sense numbers / sub-lemmas
        seg = TAG.sub(" ", seg)
        seg = re.sub(r"\s+", " ", seg).strip(" ;.,")
        if not seg: continue
        gloss[kbd] = seg[:160]
        head = seg.split(";")[0]                 # first sense = tightest sentiment signal
        vals = [ru_valence[w] for w in (x.lower() for x in WORD.findall(head)) if w in ru_valence]
        if not vals:                             # fall back to whole gloss if first sense had none
            vals = [ru_valence[w] for w in (x.lower() for x in WORD.findall(seg)) if w in ru_valence]
        if vals:
            valence_raw[kbd] = statistics.mean(vals)

med = statistics.median(valence_raw.values())
open("rudata_kbd-gloss.tmp","w",encoding="utf-8").write("".join(f"{k}\t{v}\n" for k,v in sorted(gloss.items())))
open("rudata_kbd-sent.tmp","w",encoding="utf-8").write(
    "".join(f"{k}\t{round(v-med,2)}\n" for k,v in sorted(valence_raw.items())))  # center on median
print(f"headwords={tot}  gloss={len(gloss)} ({100*len(gloss)//tot}%)  valenced={len(valence_raw)} ({100*len(valence_raw)//tot}%)  median={med:.2f}", file=sys.stderr)
