"""Report actual modeled premium transport count separately from reference-miss attribution.
No imputed cost for unshipped orders; a smaller freight bill may reflect lower service.
"""
import csv,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',default='main_01/summary.csv');p.add_argument('--out',required=True);p.add_argument('--rates',nargs='+',type=float,default=[75,150,300]);args=p.parse_args()
rows=list(csv.DictReader(open(args.input)));refs={(r['family'],r['load']):r for r in rows if r['arm']=='reference'};out=[]
for r in rows:
    ref=refs[(r['family'],r['load'])];reg=int(r['regular']);exp=int(r['expedited']);base=int(ref['expedited'])
    for rate in args.rates:
        out.append({**r,'premium_rate':rate,'legit_dispatched_by_1400':reg+exp,'all_legitimate_premium_freight':round(exp*rate,2),'reference_premium_freight':round(base*rate,2),'net_premium_vs_reference':round((exp-base)*rate,2),'reference_miss_premium_subset':round(int(r['attributable_expedites'])*rate,2),'reference_miss_unshipped':r['missed_not_expedited']})
with open(args.out,'x') as fp:w=csv.DictWriter(fp,fieldnames=out[0]);w.writeheader();w.writerows(out)
