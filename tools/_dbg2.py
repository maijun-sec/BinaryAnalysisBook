# -*- coding: utf-8 -*-
import io, re, py_compile, tempfile, traceback
TICK = chr(96); F3 = TICK * 3
BLOCK_RE = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)([a-zA-Z0-9_+-]*)\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch24-SROP与高级技巧.md"
raw = io.open(p, encoding="utf-8").read()
i = 0
for m in BLOCK_RE.finditer(raw):
    lang = m.group(1).lower(); code = m.group(2)
    if lang in ("python", "py"):
        i += 1
        tmp = os.path.join(tempfile.gettempdir(), "_chk.py") if False else tempfile.mktemp(suffix=".py")
        io.open(tmp, "w", encoding="utf-8", newline="\n").write(code)
        try:
            py_compile.compile(tmp, doraise=True, cfile=tmp + "c")
            print("block %d OK" % i)
        except Exception as e:
            print("block %d FAIL:" % i)
            print(code)
            print("---- error ----")
            traceback.print_exc()
