"""Reproducible source archive. Restore the large fixtures before verification."""
from pathlib import Path
import zipfile,hashlib
stem='PLEROMA-27-Omega-v13.1-Release'
def build():
    with zipfile.ZipFile(stem+'.zip','w',zipfile.ZIP_STORED) as archive:
        manifest=Path('SHA256SUMS').read_text()
        for line in manifest.splitlines()+[hashlib.sha256(manifest.encode()).hexdigest()+'  SHA256SUMS']:
            expected,name=line.split('  ',1)
            data=Path(name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=expected:raise ValueError(name)
            item=zipfile.ZipInfo(stem+'/'+name,(2026,1,1,0,0,0))
            item.create_system=3
            item.external_attr=(0o100755 if name.endswith(('.command','.sh')) else 0o100644)<<16
            archive.writestr(item,data)
    with zipfile.ZipFile(stem+'.zip') as z:assert z.testzip() is None
if __name__=='__main__':build()
