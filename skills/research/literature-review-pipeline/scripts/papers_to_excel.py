#!/usr/bin/env python3
"""Export a filtered-papers JSON (filter_papers.py output) to an Excel .xlsx
in the standard 'Articles' sheet layout: No. / Title / Journal / Year / Web Link(DOI).

Usage:
  python3 papers_to_excel.py --filtered electro_filtered.json \
      --out articles.xlsx [--title "Sheet name"] [--top N]
Requires openpyxl (use .venv/bin/python in the paper-digest dir, or `uv venv`).
"""
import argparse, json
from records import load_pool, norm_doi
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill


HDR_FILL = PatternFill("solid", fgColor="1F4E79")
WRAP = Alignment(wrap_text=True, vertical="top")


def year_of(p):
    d = p.get("date") or ""
    if isinstance(d, str) and d[:4].isdigit():
        return d[:4]
    return p.get("year") or "-"


def link_of(p):
    doi = norm_doi(p.get("doi"))
    if doi:
        return f"https://doi.org/{doi}"
    return p.get("url") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filtered", required=True, help="filter_papers.py output json (has 'kept')")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="Articles")
    ap.add_argument("--top", type=int, default=0, help="only top-N by score (0 = all kept)")
    args = ap.parse_args()

    data = json.load(open(args.filtered))
    papers = load_pool(args.filtered)
    papers = sorted(papers, key=lambda p: (-(p.get("score") or 0), p.get("date") or ""))
    if args.top > 0:
        papers = papers[:args.top]

    wb = Workbook()
    ws = wb.active
    ws.title = args.title
    headers = ["No.", "Title", "Journal", "Year", "Web Link (DOI)"]
    ws.append(headers)
    for c in ws[1]:
        c.fill = HDR_FILL
        c.font = Font(bold=True, color="FFFFFF")

    for i, p in enumerate(papers, 1):
        ws.append([i, p.get("title", ""), p.get("journal", ""), year_of(p), link_of(p)])
        ws.cell(row=i + 1, column=2).alignment = WRAP
        ws.cell(row=i + 1, column=5).alignment = WRAP
        if link_of(p): ws.cell(row=i+1,column=5).hyperlink=link_of(p)

    for col, w in zip("ABCDE", [6, 70, 34, 8, 44]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"

    evidence=wb.create_sheet("Evidence")
    evidence.append(["Record ID","DOI","Evidence base","Coverage","Claims","Abstract source"])
    from records import record_key
    for paper in papers:
        evidence.append([record_key(paper),norm_doi(paper.get("doi")),paper.get("evidence_base") or ("abstract-only" if paper.get("abstract") else "metadata-only"),json.dumps(paper.get("coverage",{}),ensure_ascii=False),json.dumps(paper.get("claims",[]),ensure_ascii=False),paper.get("abstract_source","")])
    wb.save(args.out)
    from openpyxl import load_workbook
    check=load_workbook(args.out)
    assert check[args.title].max_row == len(papers)+1
    assert [c.value for c in check[args.title][1]] == headers
    for row,paper in enumerate(papers,2):
        assert check[args.title].cell(row,2).value == paper.get("title","")
        link=link_of(paper)
        if link: assert check[args.title].cell(row,5).hyperlink.target == link
    assert check["Evidence"].max_row == len(papers)+1
    print(f"SAVED {args.out} rows={len(papers)}")


if __name__ == "__main__":
    main()
