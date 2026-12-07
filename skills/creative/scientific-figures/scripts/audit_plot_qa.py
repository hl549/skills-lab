#!/usr/bin/env python3
"""Heuristic layout/glyph audit, not a visual or scientific certificate.
Exit 0: checked subset has no candidates; 1: candidates; 2: incomplete.
"""
import argparse, json, math, runpy, warnings
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.text import Text
from matplotlib.axes import Axes
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ft2font import FT2Font

def glyph_coverage(text):
    value=text.get_text()
    if text.get_usetex() or '$' in value:
        return {'status':'incomplete','reason':'mathtext/TeX requires rendered inspection'}
    props=text.get_fontproperties(); paths=[]; errors=[]
    if props.get_file(): paths.append(props.get_file())
    else:
        for family in props.get_family():
            candidate=props.copy(); candidate.set_family([family])
            try: paths.append(font_manager.findfont(candidate,fallback_to_default=False))
            except Exception as exc: errors.append(type(exc).__name__+': '+family)
    if not paths: return {'status':'incomplete','reason':'no resolvable declared font','errors':errors}
    try:
        chars=set().union(*(set(FT2Font(path).get_charmap()) for path in paths))
        missing=sorted({ord(c) for c in value if not c.isspace() and ord(c) not in chars})
    except Exception as exc:
        return {'status':'incomplete','reason':type(exc).__name__}
    return {'status':'incomplete' if errors else 'candidate' if missing else 'checked','missing':[f'U+{n:04X}' for n in missing],'font_files':paths,'errors':errors}

def segments(artist):
    # iter_segments honors path codes and separates MOVETO boundaries.
    path=artist.get_path().transformed(artist.get_transform()); previous=None
    for vertices,code in path.iter_segments(curves=False,simplify=False):
        point=tuple(vertices[-2:])
        if code==1: previous=point; continue
        if code==79: previous=None; continue
        if previous and all(math.isfinite(v) for v in (*previous,*point)): yield previous,point
        previous=point

def crosses(a,b,box):
    # Liang-Barsky clipping in display coordinates, including vertical lines.
    dx,dy=b[0]-a[0],b[1]-a[1];lo,hi=0.,1.
    for p,q in ((-dx,a[0]-box.x0),(dx,box.x1-a[0]),(-dy,a[1]-box.y0),(dy,box.y1-a[1])):
        if p==0:
            if q<0:return False
        elif p<0: lo=max(lo,q/p)
        else: hi=min(hi,q/p)
    return lo<=hi

def audit_figure(fig, overlap_area=6):
    incomplete=[]; findings=[]
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter('always');fig.canvas.draw()
    for w in seen:
        if 'Glyph' in str(w.message): findings.append({'kind':'render-glyph-warning','message':str(w.message)})
    renderer=fig.canvas.get_renderer();texts=[]
    all_axes=fig.findobj(match=Axes)
    for obj in fig.findobj(match=Text):
        if not obj.get_visible() or not obj.get_text().strip(): continue
        try:
            box=obj.get_window_extent(renderer)
            if not all(math.isfinite(v) for v in box.extents): raise ValueError('non-finite bounds')
        except Exception as exc: incomplete.append({'text':obj.get_text(),'reason':str(exc)});continue
        label=obj.get_text();texts.append((obj,box))
        glyphs=glyph_coverage(obj)
        if glyphs['status']=='incomplete': incomplete.append({'text':label,'glyphs':glyphs})
        elif glyphs['status']=='candidate': findings.append({'kind':'missing-glyph-candidate','text':label,'glyphs':glyphs})
        if box.x0<fig.bbox.x0 or box.y0<fig.bbox.y0 or box.x1>fig.bbox.x1 or box.y1>fig.bbox.y1:
            findings.append({'kind':'canvas-boundary','text':label})
    for i,(one,a) in enumerate(texts):
        for two,b in texts[i+1:]:
            area=max(0,min(a.x1,b.x1)-max(a.x0,b.x0))*max(0,min(a.y1,b.y1)-max(a.y0,b.y0))
            if area>overlap_area:findings.append({'kind':'text-overlap-candidate','texts':[one.get_text(),two.get_text()],'area_px2':round(area,2)})
    paths=0
    for obj in fig.findobj(lambda x:isinstance(x,(Line2D,Patch))):
        if not obj.get_visible() or obj is fig.patch or any(obj is ax.patch for ax in all_axes): continue
        try:
            parts=list(segments(obj));paths+=1
            for text,box in texts:
                if any(crosses(a,b,box) for a,b in parts):findings.append({'kind':'path-text-candidate','artist':type(obj).__name__,'text':text.get_text(),'zorders':[obj.get_zorder(),text.get_zorder()]})
        except Exception as exc: incomplete.append({'artist':type(obj).__name__,'reason':str(exc)})
    return {'status':'incomplete' if incomplete else 'needs-review' if findings else 'checked-subset-clear','coverage':{'axes':len(all_axes),'visible_text_artists':len(texts),'line_patch_paths':paths,'visual':'not-performed','limitations':['collections/images','clipping/occlusion semantics','font shaping/fallback behavior']},'findings':findings,'incomplete':incomplete}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('script');ap.add_argument('--out');ap.add_argument('--font',help='deprecated: actual artist fonts are always used');args=ap.parse_args()
    plt.close('all'); namespace=runpy.run_path(args.script,run_name='__main__')
    figures=[plt.figure(n) for n in plt.get_fignums()]
    # Include explicitly exported figures even if the draw script closed them.
    from matplotlib.figure import Figure
    for value in namespace.values():
        if isinstance(value,Figure) and all(value is not f for f in figures): figures.append(value)
    reports=[audit_figure(fig) for fig in figures]
    result={'status':'incomplete' if not reports or any(r['status']=='incomplete' for r in reports) else 'needs-review' if any(r['findings'] for r in reports) else 'checked-subset-clear','figures':reports}
    output=json.dumps(result,ensure_ascii=False,indent=2);print(output)
    if args.out:
        from pathlib import Path
        Path(args.out).write_text(output+'\n',encoding='utf-8')
        assert json.loads(Path(args.out).read_text())==result
    return 2 if result['status']=='incomplete' else 1 if result['status']=='needs-review' else 0
if __name__=='__main__':raise SystemExit(main())
