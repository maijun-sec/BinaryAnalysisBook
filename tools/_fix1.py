import re, io
p = r"D:\workspace\binary_analysis\tools\gen_p1.py"
s = io.open(p, encoding="utf-8").read()
s2 = re.sub(r'("([a-z0-9]+)", )"\2", ', r'\1', s)
io.open(p, "w", encoding="utf-8", newline="\n").write(s2)
print("rows fixed:", len(re.findall(r'\["[a-z0-9]+", "[a-z0-9]+d?"', s2)))
