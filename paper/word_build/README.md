# Word version of the paper

`../paper_draft.docx` is generated from `../main.tex`:

1. `paper_pandoc.tex` is `main.tex` with the IEEE author block and inline math simplified for pandoc.
2. `pandoc paper_pandoc.tex -o raw.docx --citeproc --bibliography=refs_pandoc.bib --csl=ieee.csl --resource-path=..:../../results` (ieee.csl from github.com/citation-style-language/styles).
3. `python3 post.py` applies IEEE-like formatting (Times New Roman 10 pt, two columns, Roman section numbers) and writes `paper_draft.docx`.

If the Word file is edited by hand, it becomes the main copy; main.tex is not updated from it.
