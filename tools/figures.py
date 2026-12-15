"""Generate paper-review figures from frozen fulfillment CSV; no external libraries."""
import argparse, csv, html
from pathlib import Path
from inspect_results import rows
def text(x,y,s,sz=16,weight="normal",color="#263238",anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" font-family="Arial,sans-serif">{html.escape(str(s))}</text>'
def rect(x,y,w,h,color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'
def fig(out,name,e,height):
    (out/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">'+rect(0,0,900,height,"#fff")+"".join(e)+"</svg>\n")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True,type=Path);a=p.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=False)
    r={x["arm"]:x for x in rows("late_reconciliation",60)}
    colors=("#277965","#d49a43","#b9bfc6")
    e=[text(38,42,"Fulfillment by the 2 p.m. modeled deadline",25,"bold"),text(38,70,"Matched late-reconciliation fixture: 60 new orders; not actual delivery",15)]
    for i,arm in enumerate(("global","immediate")):
        d=r[arm];reg,exp=int(d["regular"]),int(d["expedited"]);vs=[reg,exp,60-reg-exp]; y=130+i*100
        e += [text(38,y-14,"Global suspension" if i==0 else "Selective recovery / current check",18,"bold"),text(860,y-14,f"{reg+exp}/60 dispatched",18,"bold",anchor="end")]
        x=38
        for n,c in zip(vs,colors):
            w=820*n/60
            if n: e += [rect(x,y,w,44,c),text(x+w/2,y+27,n,17,"bold","#fff" if c==colors[0] else "#20252a","middle")]
            x+=w
    for i,(label,c) in enumerate(zip(("Regular","Expedited","Unshipped"),colors)):
        e += [rect(38+220*i,320,14,14,c),text(58+220*i,332,label,15)]
    e += [text(38,360,"Zero detected unauthorized shipments in both matched histories.",14)]
    fig(out,"fulfillment-outcomes.svg",e,385)
    e=[text(38,42,"Illustrative recovery costs",25,"bold"),text(38,70,"Assumed $150 premium, 25% of misses × $100, 10 min/miss × $60/hour",15)]
    cs=("#d49a43","#87709b","#557d93")
    for i,arm in enumerate(("global","immediate")):
        d=r[arm];n=int(d["expedited"]);un=60-int(d["regular"])-n; costs=(n*150,un*.25*100,un*10/60*60);total=sum(costs);y=130+i*100
        e += [text(38,y-14,"Global suspension" if i==0 else "Selective / current check",18,"bold"),text(860,y-14,f"${total:,.0f}",18,"bold",anchor="end")]
        x=38
        for val,c in zip(costs,cs):
            w=820*val/3480;e += [rect(x,y,w,44,c)]
            if w>=54:e += [text(x+w/2,y+27,f"${val:,.0f}",15,"bold","#fff","middle")]
            x+=w
    for i,(label,c) in enumerate(zip(("Premium freight","Service credits","Staff handling"),cs)):
        e += [rect(38+250*i,320,14,14,c),text(58+250*i,332,label,15)]
    e += [text(38,360,"Conditional post-processing only; not observed savings or net ROI.",14)]
    fig(out,"economic-comparison.svg",e,385)
    # Parametric sensitivity; direct arithmetic, not a new simulation.
    with (out/"economic-sensitivity-derived.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["premium_dollars","coverage_fraction","credit_dollars","handling_minutes","loaded_hourly","modeled_difference"])
        for p in (75,150,300):
            for c in (0,.25,.5):
                for m in (0,10,20):w.writerow([p,c,100,m,60,3*p+44*c*100+44*m/60*60])
if __name__=="__main__":main()
