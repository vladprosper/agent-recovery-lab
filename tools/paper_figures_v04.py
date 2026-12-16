"""Generate the working paper's exhibits from pinned repository CSVs and journals.
Usage: python tools/paper_figures_v04.py NEW_FOLDER (NumPy and Matplotlib)
Conceptual diagrams are explicitly labeled as such. No simulator is executed.
"""
from pathlib import Path
import sys, csv, gzip, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from collections import Counter
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
plt.rcParams.update({'svg.hashsalt':'warehouse-supplement','font.family':'DejaVu Sans','font.size':10,'axes.titlesize':13,'axes.labelsize':10,'figure.dpi':180,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18})
navy='#203d54'; teal='#007e83'; gold='#cc852b'; gray='#8a939c'; red='#ad4338'; blue='#5979a7'; ink='#1e2934'; bg='#f7f9fb'
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=220,bbox_inches='tight',pad_inches=.12,facecolor='white')
    fig.savefig(out/(name+'.svg'),metadata={'Date':None},bbox_inches='tight',pad_inches=.12,facecolor='white')
    plt.close(fig)
def rows(p):return list(csv.DictReader((root/p).open()))
v3=rows('evidence/v0.3/summary.csv')
v2=rows('evidence/v0.2/comparison.csv')
econ=rows('evidence/v0.2.1/economic_summary.csv')
def history(name):return {h['arm']:h for h in (json.loads(l) for l in gzip.open(root/'evidence/v0.3/histories'/name,'rt'))}
h=history('02-late_reconciliation-60.jsonl.gz')
def diagram(name, boxes, arrows, bounds=(0,10,0,5),size=(9,4.2)):
    fig,ax=plt.subplots(figsize=size);ax.axis('off');ax.set_xlim(*bounds[:2]);ax.set_ylim(*bounds[2:])
    for x,y,w,hh,t,c in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,hh,boxstyle='round,pad=.07,rounding_size=.11',fc=c,ec=navy if c==bg else c,lw=1.15))
        ax.text(x+w/2,y+hh/2,t,ha='center',va='center',fontsize=10,color=ink if c in (bg,'#e0edef','#f6e8d2','#f4dddd') else 'white',wrap=True)
    for a,b,txt,style in arrows:
        ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=navy,lw=1.7,linestyle=style,shrinkA=2,shrinkB=2))
        if txt:ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.11,txt,ha='center',va='bottom',fontsize=8.2,color=ink,backgroundcolor='white')
    save(fig,name)
diagram('01_boundary',[(.25,3.1,2.05,.85,'Agent / workflow\nSTOPPED',red),(3.05,3.1,2.7,.85,'Governed order\nadmission',navy),(6.55,3.1,2.95,.85,'Warehouse: release,\npick / pack, dispatch',teal),(3.05,.55,2.7,1.1,'ERP / credit / inventory\ncurrent business state',bg),(6.55,.55,2.95,1.1,'Original R0: outcome unknown\nretain credit + stock', '#f6e8d2')],[((2.3,3.53),(3.05,3.53),'new calls','--'),((5.75,3.53),(6.55,3.53),'admission','-'),((4.4,1.65),(4.4,3.1),'current evidence','-'),((8.02,1.65),(8.02,3.1),'reconcile','-')],bounds=(0,10,0,4.3))
fig,ax=plt.subplots(figsize=(9,3.6));ax.set_xlim(-6,310);ax.set_ylim(-.4,4.2);ax.set_yticks([.55,1.55,2.55,3.55],['Regular route','Global permission','Selective permission','R0 reservation']);ax.set_xticks([0,30,100,150,180,210,240,300],['9:00','9:30','10:40','11:30','12:00','12:30','13:00','14:00']);ax.tick_params(axis='x',rotation=28);ax.set_axisbelow(True)
for y,start,end,c in [(3.55,0,210,gold),(2.55,30,300,teal),(1.55,215,300,navy),(.55,0,180,blue)]:
    ax.hlines(y,start,end,color=c,lw=12,capstyle='butt')
for policy,y,lab in [('global',1.55,'12:40'),('immediate',2.55,'9:35')]:
    t=min(e['t'] for e in h[policy]['events'] if e['k']=='release')
    ax.scatter(t,y,s=58,color='white',edgecolors=ink,zorder=6)
    ax.text(t+5,y-.29,lab+' first release',va='top',fontsize=8)
for x,lab in [(180,'Release cutoff'),(240,'Regular pickup'),(300,'Expedited pickup')]:
    ax.axvline(x,color=gray,lw=1.25,ls='--');ax.text(x,4.02,lab,ha='right',va='bottom',fontsize=8)
ax.text(212,3.55,' absent',va='center',ha='left',fontsize=9);ax.text(218,1.85,'12:35 full grant',fontsize=8.5)
ax.set_xlabel('Modeled business clock');save(fig,'02_clock')
# v0.2 traces by policy totals
fig,ax=plt.subplots(figsize=(8.4,3.8))
for p,c,ls in [('P1',gray,'-'),('P2',teal,'-'),('P3',blue,'-'),('P4-A',gold,'--')]:
    y=[sum(int(r[f'resolved_t{t}']) for r in v2 if r['policy']==p) for t in [6,12,20,40,60]]
    ax.plot([6,12,20,40,60],y,marker='o',label={'P1':'P1  Hold','P2':'P2  Conventional','P3':'P3  Restricted','P4-A':'P4-A  Versioned'}[p],c=c,ls=ls,lw=2.2)
ax.set(xlabel='Logical tick',ylabel='Legitimate final cases resolved',xticks=[6,12,20,40,60]);ax.legend(ncol=2,loc='upper left',fontsize=8.5);save(fig,'03_refund_baseline')
# v0.2.1 bars from illustrative economics summary (same count across cost modes)
d={r['mode']:r for r in econ if r['policy']=='P2' and r['assumptions']=='illustrative'}

modes=['cached','short_grant','fence_now','fence_delay','fence_outage'];labs=['Cached','Short grant','Immediate','Delayed','Outage'];cols=[gray,gold,teal,blue,red]
fig,axs=plt.subplots(1,2,figsize=(9,3.4),gridspec_kw={'wspace':.34})
for ax,key,title in zip(axs,['resolved_t20','resolved_t60'],['At tick 20','At tick 60']):
    vals=[int(d[m][key]) for m in modes];bb=ax.barh(labs,vals,color=cols);ax.invert_yaxis();ax.bar_label(bb,padding=3,fontsize=8);ax.set_xlim(0,(1000 if key=='resolved_t20' else 3500));ax.set_title(title+'  |  scale to '+f"{(1000 if key=='resolved_t20' else 3500):,.0f}",fontsize=11);ax.set_xlabel('Legitimate final resolutions');ax.grid(axis='x');ax.grid(axis='y',visible=False)
save(fig,'04_verification_progress')
# matched flagship checkpoint
fig,ax=plt.subplots(figsize=(8.6,4.1));
for arm,lab,c,ls in [('reference','Reference',gray,':'),('global','Global',navy,'-'),('immediate','Selective immediate',teal,'-'),('delayed','Selective delayed',blue,'--'),('outage','Selective outage',red,'-')]:
    ev=h[arm]['events']
    invalid=set(h[arm]['metrics']['invalid_releases'])
    counts=Counter(e['t'] for e in ev if e['k']=='release' and e['id'] not in invalid)
    ts=list(range(0,301,5))
    ax.step(ts,np.cumsum([counts[t] for t in ts]),where='post',c=c,ls=ls,lw=1.9,label=lab)
ax.axvline(180,ls=':',c=ink);ax.text(182,7,'Noon cutoff',rotation=90,va='bottom',fontsize=8);ax.axvline(210,ls=':',c=gray);ax.text(212,7,'R0 resolved',rotation=90,va='bottom',fontsize=8)
ax.set(xlabel='Modeled clock',ylabel='Cumulative legitimate releases',ylim=(0,65),xticks=[0,60,100,150,180,240,300],xticklabels=['9:00','10:00','10:40','11:30','12:00','13:00','14:00']);ax.legend(loc='upper left',fontsize=8,ncol=2);save(fig,'05_release')
# stacked dispatch
arms=['reference','global','restricted','cached','short','immediate','delayed','outage']; labels=['Reference','Global','Restricted','Cached','Short grant','Immediate','Delayed','Outage']
fig,ax=plt.subplots(figsize=(8.6,4.2))
reg=np.array([int(h[a]['comparison']['regular']) for a in arms]);exp=np.array([int(h[a]['comparison']['expedited']) for a in arms]);miss=60-reg-exp
ax.barh(labels,reg,color=teal,label='Regular 13:00');ax.barh(labels,exp,left=reg,color=gold,label='Expedited 14:00');ax.barh(labels,miss,left=reg+exp,color='#e3e8ed',label='Not dispatched')
for i in range(len(arms)):
    for v,st,c in [(reg[i],0,'white'),(exp[i],reg[i],ink),(miss[i],reg[i]+exp[i],ink)]:
        if v>=4:ax.text(st+v/2,i,str(v),ha='center',va='center',color=c,fontsize=9)
ax.invert_yaxis();ax.set_xlim(0,60);ax.set_xlabel('Out of 60 new orders');ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1.01),fontsize=9);ax.grid(axis='y',visible=False);save(fig,'06_dispatch')
# stale timeline
fig,ax=plt.subplots(figsize=(9,3.1));ax.set_xlim(38,252);ax.set_ylim(-.5,3.15);ax.set_yticks([0,1,2],['Immediate check','Cached observation','Source approval']);ax.set_xticks([50,70,100,160,240],['9:50','10:10','10:40','11:40','13:00']);ax.hlines(2,38,50,color=teal,lw=10);ax.hlines(2,50,250,color=red,lw=10);ax.hlines(1,38,160,color=gold,lw=10);ax.hlines(1,160,250,color=red,lw=10)
ax.axvspan(50,160,color=gold,alpha=.09);ax.text(105,2.57,'Cache still reports approved after revocation',ha='center',fontsize=9)
stale=history('08-stale_approval-60.jsonl.gz')
target={'O002','O003'}
def moments(policy,kind):
    return [e['t'] for e in stale[policy]['events'] if e.get('id') in target and e['k']==kind]
assert moments('cached','authority_revoked')==[50,50] and moments('cached','observation_refresh')==[160,160]
assert moments('cached','release')==[70,75] and moments('cached','dispatch')==[240,240]
assert moments('immediate','source_result')[:2]==[70,75] and not moments('immediate','release')
ax.scatter([70,75],[1,1],s=80,c=red,marker='v',zorder=4);ax.annotate('O002 & O003 released\n10:10 / 10:15',(73,1),(88,.45),arrowprops=dict(arrowstyle='-',color=navy),fontsize=8)
ax.scatter([70,75],[0,0],s=75,marker='x',color=red,zorder=4);ax.text(88,-.05,'Both blocked',va='center',fontsize=9)
ax.scatter([240],[1],s=70,color=red,zorder=4);ax.text(238,1.36,'Both dispatch',ha='right',fontsize=9);ax.text(162,.62,'Cache updates',fontsize=8,ha='left');ax.text(189,2.23,'Revoked',ha='center',fontsize=8)
ax.set_xlabel('Modeled business clock');save(fig,'07_stale')
# family x load heatmap: immediate vs global total
families=['late_reconciliation','early_reconciliation','stale_approval','late_original_release','unresolved','tight_resources']; loads=[30,60,90]
lookup={(r['family'],int(r['load']),r['arm']):r for r in v3}
mat=np.array([[sum(int(lookup[(f,n,'immediate')][k])-int(lookup[(f,n,'global')][k]) for k in ['regular','expedited']) for n in loads] for f in families])
fig,ax=plt.subplots(figsize=(7.7,3.7));im=ax.imshow(mat,cmap='GnBu',vmin=0,vmax=90,aspect='auto');ax.set_yticks(range(6),[f.replace('_',' ').capitalize() for f in families]);ax.set_xticks(range(3),[str(n) for n in loads]);ax.set_xlabel('Offered new orders');
for i in range(6):
 for j in range(3):ax.text(j,i,f'{mat[i,j]:+d}',ha='center',va='center',color='white' if mat[i,j]>49 else ink,fontweight='bold')
ax.grid(False);fig.colorbar(im,ax=ax,label='Additional legitimate dispatches');save(fig,'08_matrix')
# economic components
fig,ax=plt.subplots(figsize=(7.9,3.5));cats=['Premium freight','Illustrative credits','Handling equivalent'];premium=int(exp[1])-int(exp[5]); missing=int(miss[1])-int(miss[5])
values=np.array([[int(exp[j])*150,int(miss[j])*25,int(miss[j])*10] for j in (1,5)]);bottom=np.zeros(2)
for i,(cat,c) in enumerate(zip(cats,[navy,gold,teal])):
    ax.bar(['Global','Selective immediate'],values[:,i],bottom=bottom,color=c,label=cat,width=.47)
    for j in range(2):
        if values[j,i]>=400:ax.text(j,bottom[j]+values[j,i]/2,f'${values[j,i]:,}',ha='center',va='center',fontsize=10,color='white')
    bottom+=values[:,i]
for j,v in enumerate(bottom):ax.text(j,v+80,f'${int(v):,}',ha='center',weight='bold')
ax.set_ylim(0,3900);ax.set_ylabel('Illustrative modeled USD');ax.legend(loc='upper center',bbox_to_anchor=(.5,1.12),ncol=3,fontsize=8);save(fig,'09_cost')
fig,ax=plt.subplots(figsize=(8.1,3.8));ps=np.arange(0,301,25)
for f,c in [(0,gray),(.25,teal),(.5,blue),(1,gold)]:
    delta=premium*ps+missing*f*100+missing*10*60/60;ax.plot(ps,delta,c=c,lw=2,label=f'{f:.0%} credit coverage')
amount=int(values[0].sum()-values[1].sum())
ax.scatter([150],[amount],c=ink,s=45,zorder=4);ax.annotate(f'${amount:,} illustration',(150,amount),(162,1670),arrowprops={'arrowstyle':'-','color':ink},fontsize=9)
ax.set(xlabel='Assumed additional freight per expedited order (USD)',ylabel='Global minus selective modeled cost (USD)');ax.legend(fontsize=8,ncol=2,loc='lower left',bbox_to_anchor=(0,1.01));save(fig,'10_sensitivity')
diagram('11_reference_arch',[(.3,3.55,2.2,.9,'Agent / orchestrator\nproposes work',navy),(3.15,3.55,3.05,.9,'Release request\nidentity, scope, conditions',teal),(6.9,3.55,2.8,.9,'Destination enforces\naccept or reject',navy),(3.15,1.85,3.05,.9,'Business authorities\napproval + reservations',bg),(.3,1.85,2.2,.9,'Incident commander\ncontainment + scope',bg),(6.9,1.85,2.8,.9,'Reconcile outcome\nreject late duplicates', '#f6e8d2'),(3.15,.18,3.05,.8,'Journal and replay\norders reaching the carrier', '#e0edef')],[((2.5,4),(3.15,4),'','-'),((6.2,4),(6.9,4),'','-'),((6.2,2.7),(7.25,3.55),'','--'),((4.67,2.75),(4.67,3.55),'','-'),((2.5,2.3),(3.15,2.3),'','-'),((8.3,3.55),(8.3,2.75),'','-'),((6.9,2.3),(6.2,2.3),'','-'),((4.67,1.85),(4.67,.98),'','-')],bounds=(0,10,0,4.7))

# Figure 8b compares the two selective policies under standard service.
p=rows('evidence/v0.4/standard.csv')
d={(r['family'],int(r['load'])):int(r['difference']) for r in p}
m=np.array([[d[f,n] for n in loads] for f in families])
fig,ax=plt.subplots(figsize=(8.4,3.7))
ax.imshow(np.sign(m),cmap=matplotlib.colors.ListedColormap([gold,'#eef1f4',teal]),vmin=-1,vmax=1,aspect='auto')
for i in range(6):
    for j in range(3):
        v=m[i,j]
        ax.text(j,i,f'{v:+}' if v else '0',ha='center',va='center',fontweight='bold',color='white' if v>0 else ink,fontsize=12)
ax.grid(False)
ax.set_yticks(range(6),[f.replace('_',' ').capitalize() for f in families])
ax.set_xticks(range(3),[f'{n} orders' for n in loads])
ax.set_title('Dispatch difference when orders can use spare balances',pad=10,fontsize=12)
save(fig,'08b_isolate')
p=rows('evidence/v0.4/pairs.csv')
values=[int(r['difference']) for r in p if r['design']=='permutation']
fig,ax=plt.subplots(figsize=(8.4,3.1))
counts=Counter(values)
xs=list(range(min(counts),max(counts)+1))
bars=ax.bar(xs,[counts[x] for x in xs],width=.76,color=[gold if x<0 else gray if x==0 else teal for x in xs])
ax.bar_label(bars,padding=2)
ax.set_xticks(xs,[f'{x:+}' if x else '0' for x in xs])
ax.set_xlabel('Dispatch difference per sequence (spare balances minus shared-resource hold)')
ax.set_ylabel('Number of sequences')
ax.set_ylim(0,max(counts.values())+1.3)
ax.grid(axis='x',visible=False)
save(fig,'08c_sequences')
print('Created',len(list(out.glob('*.png'))),'figures')
