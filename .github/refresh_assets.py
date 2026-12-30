"""Refresh release packaging while preserving the four tested native builds."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import zipfile

tag = "v13.1.0"
repo = "Valentin-Kretov/Kretov-Matrix-3.0"
old = {
    "PLEROMA-27-Omega-v13.1-Release.zip": "ca762beefdc7329c0c01a8dc5925e007377ab1abc5f95d2ff478ba05aab81382",
    "PLEROMA-linux-arm64.zip": "8cd7905774772a71f1e5f0b4107a55727560e8f18ddeebd90e393bb9069a5895",
    "PLEROMA-linux-x64.zip": "576ad28a12bf6090fc1c6a3212acc4acf9e2632afa55d4537c0cb04a3019272f",
    "PLEROMA-macos-arm64.zip": "38b15cacf781dc879c092c3a633633ee8ad9766639b01284d9b9f0a8a12615e0",
    "PLEROMA-windows-wsl2.zip": "e6b1667c7baa01d9ddd85e964637301ed71a4a38c96c42762e5881b587c47005"
}
root = Path("pleroma")
out = Path("packages")
out.mkdir(exist_ok=True)
source = "PLEROMA-27-Omega-v13.1-Release.zip"

def check(condition, message):
    if not condition:
        raise RuntimeError(message)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def gh(*args):
    return subprocess.check_output(["gh",*args],text=True)

def api(path,*args):
    return json.loads(gh("api", "repos/"+repo+"/releases/"+path,*args) or "null")

def release():
    return api("tags/"+tag)

def assets():
    return {a["name"]:a for a in release()["assets"]}

def rename(asset, name):
    return api("assets/"+str(asset["id"]),"-X","PATCH","-f","name="+name)

def verify_digest(asset, digest):
    check(asset["state"]=="uploaded" and asset["digest"]=="sha256:"+digest, asset["name"])

def repack(name):
    before = Path("previous")/name
    check(sha(before)==old[name],name)
    extra = ["index.html","README.md","sw.js","QA.md","REPORT.md","requirements.txt",
             "START_LINUX_MAC.sh","server.cpp","lexical.hpp","assets/banner.svg","assets/logo.svg"]
    with zipfile.ZipFile(before) as z, zipfile.ZipFile(out/name,"w",zipfile.ZIP_DEFLATED) as result:
        for item in z.infolist():
            if item.filename not in extra:
                result.writestr(item,z.read(item))
        for filename in extra:
            item = zipfile.ZipInfo(filename,(2026,1,1,0,0,0))
            item.external_attr = (0o100755 if filename.endswith(".sh") else 0o100644)<<16
            result.writestr(item,(root/filename).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(before) as z, zipfile.ZipFile(out/name) as result:
        binaries = [p for p in z.namelist() if (p.startswith("bin/") and not p.endswith("/")) or p.endswith(".exe")]
        check(binaries and result.testzip() is None,name)
        for p in binaries+["model.p13"]:
            check(result.read(p)==z.read(p),p)
            print(name,p,hashlib.sha256(result.read(p)).hexdigest())

def main():
    release_info = release()
    check(release_info["tag_name"]==tag,tag)
    original = assets()
    for name,digest in old.items():
        verify_digest(original[name],digest)
    (root/source).replace(out/source)
    check(sha(out/source)=="1b7cf70e5d8849176ddf1d068d8f12c4221c69670cf64926c5c337a022a8b696","source mismatch")
    for name in old:
        if name!=source:
            repack(name)
    hashes={n:sha(out/n) for n in old}
    checksum="SHA256SUMS.txt"
    check(checksum not in original,checksum)
    (out/checksum).write_text("".join(h+"  "+n+"\n" for n,h in hashes.items()))
    hashes[checksum]=sha(out/checksum)
    suffix = "."+os.environ["GITHUB_RUN_ID"]+"-"+os.environ["GITHUB_RUN_ATTEMPT"]
    stage = Path("stage")
    stage.mkdir()
    for n in hashes:
        (out/n).rename(stage/(n+suffix))
    notes = """PLEROMA-27 Ω v13.1 · C++20

[Демо](https://valentin-kretov.github.io/Kretov-Matrix-3.0/pleroma/docs/) · [Тесты](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/pleroma/QA.md)

| Платформа | Запуск после распаковки |
|---|---|
| [macOS Apple Silicon](DL/PLEROMA-macos-arm64.zip) | START_MAC.command · Homebrew и json-c |
| [Windows x64](DL/PLEROMA-windows-wsl2.zip) | START_WINDOWS.bat · WSL2 Ubuntu |
| [Linux x64 v3](DL/PLEROMA-linux-x64.zip) | bash START_LINUX_MAC.sh |
| [Linux ARM64](DL/PLEROMA-linux-arm64.zip) | bash START_LINUX_MAC.sh |
| [Исходники, тесты, Android и Intel Mac](DL/PLEROMA-27-Omega-v13.1-Release.zip) | START_ANDROID_TERMUX.sh или START_LINUX_MAC.sh |

[Контрольные суммы SHA-256](DL/SHA256SUMS.txt) · [Ревизия упаковки](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/commit/REV)

Обновление упаковки v13.1.0 включает исправления исходников для Apple Clang и ссылок в интерфейсе. Исполняемые файлы сохранены. Тег остался на исходной ревизии. Для сборки используйте обновлённый архив из таблицы.
""".replace("DL/","https://github.com/"+repo+"/releases/download/"+tag+"/").replace("REV",os.environ["GITHUB_SHA"])
    moved=[]
    promoted=[]
    try:
        gh("release","upload",tag,*map(str,stage.iterdir()),"--repo",repo)
        pending=assets()
        for n,h in hashes.items():
            verify_digest(pending[n+suffix],h)
        for n in hashes:
            if n in old:
                check(pending[n]["id"]==original[n]["id"],n)
                rename(original[n],n+".backup"+suffix)
                moved.append(n)
            rename(pending[n+suffix],n)
            promoted.append(n)
        current=assets()
        for n,h in hashes.items():
            verify_digest(current[n],h)
        api(str(release_info["id"]),"-X","PATCH","-f","body="+notes)
    except Exception:
        for n in reversed(promoted):
            rename(pending[n+suffix],n+suffix)
        for n in reversed(moved):
            rename(original[n],n)
        raise
    for n in moved:
        api("assets/"+str(original[n]["id"]),"-X","DELETE")
    print(hashes)

if __name__=="__main__":
    main()
