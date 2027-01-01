# -*- coding: utf-8 -*-
"""按行区间替换 pdf_finalize.py 的书签生成逻辑。"""
import io
p = r"D:\workspace\binary_analysis\tools\pdf_finalize.py"
lines = io.open(p, encoding="utf-8").read().split("\n")

start = None
end = None
for i, l in enumerate(lines):
    if l.strip() == "idx = 0":
        start = i
    if start is not None and "out.add_metadata" in l:
        end = i
        break
if start is None or end is None:
    raise SystemExit("region not found: %s %s" % (start, end))

new_block = '''    flat = []
    for part in parts:
        for ch in part["chapters"]:
            flat.append((part, ch))
    cid_of = {}
    part_first = {}
    for i, (part, ch) in enumerate(flat, 1):
        cid = "ch%02d" % i
        cid_of[(part["title"], ch["title"])] = cid
        p0 = starts.get(cid)
        if p0 and part["title"] not in part_first:
            part_first[part["title"]] = p0 - 1
    for part in parts:
        parent = out.add_outline_item(
            title=part["title"], page_number=part_first.get(part["title"], 0))
        for ch in part["chapters"]:
            cid = cid_of[(part["title"], ch["title"])]
            m = re.match(r"^第\\s*(\\d+)\\s*章\\s*(.+)$", ch["title"])
            title = ch["title"]
            if m:
                title = "第 %s 章 %s" % (m.group(1), m.group(2))
            page_no = starts.get(cid)
            if page_no:
                out.add_outline_item(title=title, page_number=page_no - 1, parent=parent)
'''.split("\n")

out = lines[:start] + new_block + lines[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("replaced lines %d..%d" % (start, end))
