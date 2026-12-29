"""Reassemble versioned test resources without any external downloads."""
import gzip, hashlib, pathlib, os
P=pathlib.Path
def restore(name,prefix,digest):
    target=P(name)
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Local changes detected in {name}')
        return
    parts=sorted(P('chunks').glob(prefix+'.*'))
    data=b''.join(part.read_bytes() for part in parts)
    if prefix.endswith('.gz'):data=gzip.decompress(data)
    if hashlib.sha256(data).hexdigest()!=digest:raise ValueError(name)
    tmp=target.with_suffix('.restore')
    tmp.write_bytes(data)
    os.replace(tmp,target)
restore('data/long.ids','long.gz','1e6b4acbafd3ebca563c17543c52b7c25e5894be193c71ee23874d6070ac5f98')
restore('llama.pt','llama.pt','eecef98c78714ec4b26a1d97a60a3c7beec8b17dc51122bda220b216c0f613a0')
restore('rwkv.pt','rwkv.pt','4a0b9493d6ec6e10639bd8f19614c392709dd5b9c855543edae10ef15dee428a')
