"""Variable-order lexical predictor over BPE IDs and relative binding slots."""
import json,struct,ast,builtins
from corpus import load
from collections import Counter,defaultdict
from pathlib import Path
from stack import BOS,EOS
def train():
    rows=defaultdict(Counter)
    vocab=load()+[f'arg{i}'.encode() for i in range(8)]
    for n,r in json.loads(Path('data/functions.json').read_text()):
        try: tree=ast.parse(b''.join(vocab[t] for t in r).decode())
        except SyntaxError:continue
        # Give more weight to functions independent of external modules.
        local=all(not isinstance(t,ast.Name) or t.id in vars(builtins) or t.id.startswith('arg') for t in ast.walk(tree))
        p=[BOS+n-1]
        for c in r+[EOS]:
            for k in range(min(5,len(p))+1):
                rows[tuple(p[len(p)-k:])][c]+=1
                rows[(BOS+n-1,)+tuple(p[len(p)-k:])][c]+=16 if local else 1
            p.append(c)
    with open('counts.bin','wb') as f:
        f.write(struct.pack('<I',len(rows)))
        for key,c in rows.items():
            f.write(struct.pack('<BH',len(key),len(c)))
            for t in key:f.write(struct.pack('<H',t))
            for t,v in c.items():f.write(struct.pack('<HI',t,v))
if __name__=='__main__':train()
