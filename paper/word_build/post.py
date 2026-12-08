import docx, copy
from docx.shared import Pt, Inches, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

d = docx.Document('raw.docx')
STY = {st.name: st for st in d.styles}
def S(n): return STY[n]
TNR = 'Times New Roman'
def font(style, size, bold=None, italic=None, caps=None, align=None, before=None, after=None):
    st = S(style)
    f = st.font; f.name = TNR; f.size = Pt(size); f.color.rgb = None
    rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for k in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(k), TNR)
    for k in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if caps is not None: f.small_caps = caps
    pf = st.paragraph_format
    if align is not None: pf.alignment = align
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)
J, C = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER
font('Normal', 10, align=J, before=0, after=0)
for s in ('Body Text', 'First Paragraph'):
    font(s, 10, align=J, before=0, after=4)
    S(s).paragraph_format.first_line_indent = Inches(0.14)
font('Title', 24, bold=False, align=C, before=0, after=8)
font('Author', 11, align=C, before=0, after=12)
font('Abstract Title', 9, bold=True, italic=True, align=J, before=0, after=0)
font('Abstract', 9, bold=True, align=J, before=0, after=4)
font('Heading 1', 10, bold=False, caps=True, align=C, before=8, after=4)
font('Heading 2', 10, bold=False, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3)
for s in ('Table Caption', 'Image Caption'):
    font(s, 8, align=C, before=2, after=6)
font('Captioned Figure', 10, align=C, before=4, after=0)
font('Bibliography', 8, align=J, before=0, after=2)
for s in ('Heading 1','Heading 2'):
    S(s).paragraph_format.keep_with_next = True
    S(s).paragraph_format.first_line_indent = 0

roman = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
h1 = 0; h2 = 0
paras = d.paragraphs
for p in paras:
    if p.style.name == 'Heading 1':
        t = p.text
        if t.startswith('Use of AI'):
            continue
        for r in p.runs[1:]: r.text = ''
        p.runs[0].text = f'{roman[h1]}. {t}'; h1 += 1; h2 = 0
    elif p.style.name == 'Heading 2':
        t = p.text
        for r in p.runs[1:]: r.text = ''
        p.runs[0].text = f'{chr(65+h2)}. {t}'; h2 += 1
    elif p.style.name == 'Abstract Title':
        for r in p.runs[1:]: r.text = ''
        p.runs[0].text = 'Abstract: '
# merge abstract title into abstract paragraph
for i, p in enumerate(paras):
    if p.style.name == 'Abstract Title':
        nxt = paras[i+1]
        r = nxt.runs[0]
        new = copy.deepcopy(p.runs[0]._r)
        r._r.addprevious(new)
        sp = copy.deepcopy(p.runs[0]._r); 
        p._p.getparent().remove(p._p)
        break
# keywords paragraph: 9pt bold, ends single-column section
kw = [p for p in d.paragraphs if p.text.startswith('Index Terms')][0]
kw.style = S('Abstract')
# References heading before first bibliography paragraph
bib = [p for p in d.paragraphs if p.style.name == 'Bibliography']
h = bib[0].insert_paragraph_before('References', style=S('Heading 1'))
# images: fit column width
for sh in d.inline_shapes:
    ratio = sh.height / sh.width
    sh.width = Inches(3.45); sh.height = int(Inches(3.45) * ratio)
# tables: 8pt text, centered
for t in d.tables:
    t.alignment = 1
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.first_line_indent = 0
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs: r.font.size = Pt(8); r.font.name = TNR
                p.paragraph_format.keep_with_next = True
# code style
try:
    vc = S('Verbatim Char'); vc.font.name = 'Courier New'; vc.font.size = Pt(9)
    rf = vc.element.get_or_add_rPr().find(qn('w:rFonts'))
    for k in ('w:ascii','w:hAnsi','w:cs'): rf.set(qn(k), 'Courier New')
except KeyError: pass
# tables: fit one column (3.45 in = 4968 twips)
for t in d.tables:
    ncol = len(t.columns); W = 4968
    tblPr = t._tbl.tblPr
    tw = tblPr.find(qn('w:tblW'))
    if tw is None: tw = OxmlElement('w:tblW'); tblPr.append(tw)
    tw.set(qn('w:w'), str(W)); tw.set(qn('w:type'), 'dxa')
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed')
    anchor = tblPr.find(qn('w:tblCellMar'))
    if anchor is None: anchor = tblPr.find(qn('w:tblLook'))
    if anchor is not None: anchor.addprevious(lay)
    else: tblPr.append(lay)
    widths = [W // ncol] * ncol
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths): gc.set(qn('w:w'), str(w))
    for row in t.rows:
        for c, w in zip(row.cells, widths): c.width = Twips(w)
# page setup + sections
def cols(sectPr, n):
    c = sectPr.find(qn('w:cols'))
    if c is None: c = OxmlElement('w:cols'); sectPr.append(c)
    c.set(qn('w:num'), str(n)); c.set(qn('w:space'), '360')
body_sect = d.sections[-1]
body_sect.page_width = Inches(8.5); body_sect.page_height = Inches(11)
body_sect.top_margin = Inches(0.75); body_sect.bottom_margin = Inches(1)
body_sect.left_margin = Inches(0.625); body_sect.right_margin = Inches(0.625)
body_sect.header_distance = Inches(0.5); body_sect.footer_distance = Inches(0.5); body_sect.gutter = 0
first = copy.deepcopy(body_sect._sectPr)
cols(first, 1)
cols(body_sect._sectPr, 2)
t = body_sect._sectPr.find(qn('w:type'))
if t is None:
    t = OxmlElement('w:type'); body_sect._sectPr.insert(0, t)
t.set(qn('w:val'), 'continuous')
pPr = kw._p.get_or_add_pPr(); pPr.append(first)
d.save('paper_draft.docx')
