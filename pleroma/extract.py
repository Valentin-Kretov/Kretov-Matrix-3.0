"""Extract Python functions from the same training files. No prompt list."""
import ast,io,tokenize,hashlib,json
from pathlib import Path
import torch
from corpus import tokenizer,load
root=Path(torch.__file__).parent
records=[]
encode=tokenizer(load())
for row in Path('results/manifest.txt').read_text().splitlines():
    part,digest,name=row.split(' ',2)
    if part!='0':continue
    data=(root/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    for func in ast.walk(ast.parse(data)):
        if not isinstance(func,ast.FunctionDef):continue
        params=[a.arg for a in func.args.posonlyargs+func.args.args]
        if not 1<=len(params)<=8 or params[0] in ('self','cls'):continue
        body=func.body
        if ast.get_docstring(func) is not None:body=body[1:]
        if not body:continue
        text=ast.unparse(body)
        if len(text)>256:continue
        # Encode lexical references by position. Keep all other BPE symbols.
        ids=[];last=0
        lines=text.splitlines(True)
        for t in tokenize.generate_tokens(io.StringIO(text).readline):
            if t.type!=tokenize.NAME or t.string not in params:continue
            i=sum(map(len,lines[:t.start[0]-1]))+t.start[1]
            ids+=encode(text[last:i].encode())+[8192+params.index(t.string)]
            last=i+len(t.string)
        ids+=encode(text[last:].encode())
        if len(ids)<=64 and any(i>=8192 for i in ids):
            records.append([len(params),ids])
Path('data/functions.json').write_text(json.dumps(records))
print(len(records))
