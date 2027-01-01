# -*- coding: utf-8 -*-
"""Generate tests/fixtures/mixed_document.docx — a FICTIONAL office-style
document: Bijoy-font runs, an already-Unicode run, an English run, a table,
and a header. No real names/documents.  python tests/make_fixture.py"""
import os, zipfile
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
def run(text, font=None, bold=False):
    rpr = ""
    if font or bold:
        rpr = "<w:rPr>%s%s</w:rPr>" % (
            '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (font, font, font) if font else "",
            "<w:b/>" if bold else "")
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, text)
def para(*runs): return "<w:p>%s</w:p>" % "".join(runs)
BIJOY, UNI, ENG = "SutonnyMJ", "Noto Sans Bengali", "Calibri"
body = "".join([
    para(run("welqt Avmvgx †cÖiY cÖm‡½|", BIJOY, bold=True)),          # বিষয়ঃ আসামী প্রেরণ প্রসঙ্গে।
    para(run("Avwg evsjvq Mvb MvB| ", BIJOY),                          # আমি বাংলায় গান গাই।
         run("এই অংশ আগেই ইউনিকোড। ", UNI),
         run("File No. 123/2027", ENG)),
    "<w:tbl><w:tr><w:tc>%s</w:tc><w:tc>%s</w:tc></w:tr></w:tbl>" % (
        para(run("cywjk", BIJOY)), para(run("Police Station", ENG))),  # পুলিশ | Police Station
])
document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  '<w:document xmlns:w="%s" xmlns:r="%s"><w:body>%s'
  '<w:sectPr><w:headerReference w:type="default" r:id="rId1"/></w:sectPr>'
  '</w:body></w:document>') % (W, R, body)
header = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  '<w:hdr xmlns:w="%s">%s</w:hdr>') % (W, para(run("evsjv‡`k cywjk", BIJOY)))  # বাংলাদেশ পুলিশ
rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
  '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
  '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/></Relationships>')
types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
  '<Default Extension="xml" ContentType="application/xml"/>'
  '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
  '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/></Types>')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "mixed_document.docx")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types); z.writestr("_rels/.rels", rels)
    z.writestr("word/document.xml", document); z.writestr("word/_rels/document.xml.rels", doc_rels)
    z.writestr("word/header1.xml", header)
print("wrote", out)
