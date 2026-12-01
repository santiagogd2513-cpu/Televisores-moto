import sys, zipfile, struct, io
from pathlib import PurePosixPath

def libraries(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
            if n.startswith("lib/") and n.endswith(".so"):
                b=z.read(n)
                yield PurePosixPath(n).name, n, b[:4]==b"\x7fELF" and b[4:6]==b"\x02\x01" and struct.unpack_from("<H",b,18)[0]==183

with zipfile.ZipFile(sys.argv[1]) as original:
    expected={name for p in original.namelist() if p.endswith(".apk") for name,_,_ in libraries(original.read(p))}
with open(sys.argv[2],"rb") as f:
    actual=list(libraries(f.read()))
valid={name for name,path,ok in actual if ok and path.startswith("lib/arm64-v8a/")}
missing=expected-valid
invalid=[path for _,path,ok in actual if path.startswith("lib/arm64-v8a/") and not ok]
print("Missing ARM64:", sorted(missing))
print("Invalid ELF:", invalid)
sys.exit(bool(missing or invalid or not expected))
