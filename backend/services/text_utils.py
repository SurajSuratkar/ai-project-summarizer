import re
from typing import List
from collections import Counter

SENT_SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9])')

def split_sentences(text: str) -> List[str]:
    return [s.strip() for s in SENT_SPLIT.split(text) if s.strip()]

def keyword_candidates(text: str, top_n=10) -> List[str]:
    words = re.findall(r"[A-Za-z][A-Za-z\-]{2,}", text.lower())
    stop = set("""the a an of and or to in for from with without within on onto into over under at by via than vs
        we they it this that these those is are was were be have has had do does did can could should would may might
        using use method methods approach approaches paper study result results dataset datasets model models
        conclusion conclusions introduction related work""".split())
    tokens = [w for w in words if w not in stop and len(w) <= 30]
    common = Counter(tokens).most_common(top_n)
    return [w for w,_ in common]
