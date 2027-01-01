# -*- coding: utf-8 -*-
"""探查 PDF 体积构成（诊断用）：对象数 / 流字节 / 对象流 / 嵌入字体。"""
import os, sys, zlib
from pypdf import PdfReader
from pypdf.generic import IndirectObject, DecodedStreamObject

def walk_fonts(font_dict, out):
    fo = font_dict.get_object()
    df = fo.get("/DescendantFonts")
    kids = []
    if df:
        for d in df:
            kids.append(d.get_object())
    ff = fo.get("/FontFile") or fo.get("/FontFile2") or fo.get("/FontFile3")
    if ff is None:
        for k in kids:
            ff = k.get("/FontFile") or k.get("/FontFile2") or k.get("/FontFile3")
            if ff is not None:
                break
    if ff is not None:
        out.append(len(ff.get_object().get_data()))
    for k in kids:
        dff = k.get("/FontFile") or k.get("/FontFile2") or k.get("/FontFile3")
        if dff is not None and ff is None:
            out.append(len(dff.get_object().get_data()))

def probe(path):
    r = PdfReader(path)
    n_obj = 0
    stream_bytes = 0
    objstm = 0
    fonts = []
    for page in r.pages:
        res = page.get("/Resources")
        if res is None:
            continue
        fdict = res.get_object().get("/Font")
        if fdict is None:
            continue
        for k, v in fdict.get_object().items():
            walk_fonts(v, fonts)
    # 遍历所有间接对象
    try:
        for i in range(1, r.trailer["/Size"].get_object() + 1):
            try:
                obj = r.get_object(__import__("pypdf").generic.IndirectObject(i, 0, r))
            except Exception:
                continue
            n_obj += 1
            if isinstance(obj, DecodedStreamObject):
                try:
                    raw = obj.get_data()
                except Exception:
                    raw = b""
                stream_bytes += len(raw)
                if obj.get("/Type") == "/ObjStm":
                    objstm += 1
    except Exception as e:
        print("  (xref walk failed: %s)" % e)
    print(path)
    print("  pages            : %d" % len(r.pages))
    print("  indirect objects : %d" % n_obj)
    print("  ObjStm streams   : %d" % objstm)
    print("  stream bytes     : %.2f MB (uncompressed)" % (stream_bytes / 1048576.0))
    print("  embedded font MB : %.2f MB (per-page refs summed)" % (sum(fonts) / 1048576.0))
    print("  file size        : %.2f MB" % (os.path.getsize(path) / 1048576.0))

if __name__ == "__main__":
    for p in sys.argv[1:]:
        probe(p)
