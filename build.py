"""Compile and verify a bank of balanced go/no-go race cards for offline use."""
from itertools import combinations
from pathlib import Path
import json
import random

ROOT=Path(__file__).resolve().parent
def make_cards():
    cards=[]
    for traps in combinations(range(12),3):
        randomizer=random.Random(sum(1<<x for x in traps))
        waits=[680,790,900,1010,1120,1230,1340,1450,1560,1670,1780,1890]
        randomizer.shuffle(waits)
        cards.append([[delay,int(k not in traps)] for k,delay in enumerate(waits)])
    return cards

def verify(cards):
    assert len(cards)==220
    for column in zip(*cards):
        assert sum(go for delay,go in column)==165
    assert len({tuple(t for _,t in row) for row in cards})==len(cards)
    for row in cards:
        assert len(row)==12 and sum(t for _,t in row)==9
        assert sum(delay+1100 for delay,_ in row)==28620

if __name__=="__main__":
    bank=make_cards()
    verify(bank)
    (ROOT/"cards.js").write_text("const CARDS="+json.dumps(bank,separators=(",",":"))+";\n", encoding="utf-8")
    print(len(bank),"balanced race cards verified")
