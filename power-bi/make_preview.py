"""Draw a static report mock-up with verified data; requires pandas and matplotlib."""
from pathlib import Path
from matplotlib import pyplot as plt
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent
data=pd.read_csv(ROOT/'data/TeamGames.csv')
d=data[data.GapCategory!='Not comparable'].copy()
order=['Fewer days','Same days','More days']
dark='#17332C'; teal='#0F766E'; amber='#D97706'; blue='#52759D'; grey='#64748B'
fig=plt.figure(figsize=(15,8.44),facecolor='#F3F6F4')
fig.text(.045,.942,'MATCH GAPS  /  PREMIER LEAGUE 2023–24',size=12,weight='bold',color=teal)
fig.text(.045,.898,'Does more time between league games help?',size=25,weight='bold',color=dark)
fig.text(.955,.945,'POWER BI REPORT PREVIEW',ha='right',size=9,weight='bold',color=grey)
fig.text(.045,.852,'Club: All     |     Venue: All     |     Month: All',size=11,color=grey)
fig.text(.955,.852,'Comparison excludes 20 team-games without a prior date',size=10,ha='right',color=grey)
for i,(label,val) in enumerate([
    ('Comparable team-games',f'{len(d):,}'),
    ('Points per game',f'{d.Points.mean():.2f}'),
    ('Win rate',f'{d.Won.mean():.1%}'),
    ('Average fixture gap',f'{d.DaysSinceLeagueGame.mean():.1f} days')]):
    ax=fig.add_axes([.045+i*.232,.714,.215,.108],facecolor='white')
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(.055,.68,label,transform=ax.transAxes,fontsize=10,color=grey)
    ax.text(.055,.19,val,transform=ax.transAxes,fontsize=24,fontweight='bold',color=dark)
def panel(rect,title):
    ax=fig.add_axes(rect,facecolor='white')
    ax.set_title(title,loc='left',fontsize=13,fontweight='bold',color=dark,pad=12)
    ax.tick_params(axis='both',labelsize=10,colors=dark,length=0)
    ax.spines[['top','right','left','bottom']].set_visible(False)
    ax.set_axisbelow(True)
    return ax
ax=panel([.065,.37,.405,.28],'Points per game by opponent gap')
x=np.arange(3)
for idx,(venue,color) in enumerate([('Home',teal),('Away',amber)]):
    vals=d[d.Venue==venue].groupby('GapCategory').Points.mean().reindex(order)
    bars=ax.bar(x+(idx-.5)*.32,vals,.29,color=color,label=venue)
    ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=10,color=dark)
ax.set_xticks(x,order); ax.set_ylim(0,2.4); ax.set_yticks([0,1,2]);ax.grid(axis='y',alpha=.14)
ax.legend(loc='upper right',frameon=False,ncol=2,fontsize=9)
ax=panel([.585,.37,.36,.28],'Six clubs with most points (comparable games)')
teams=d.groupby('Team').Points.sum().nlargest(6).index.tolist()[::-1]
short={'Manchester City FC':'Man City','Arsenal FC':'Arsenal','Liverpool FC':'Liverpool','Aston Villa FC':'Aston Villa','Tottenham Hotspur FC':'Tottenham','Chelsea FC':'Chelsea'}
y=np.arange(len(teams))
for idx,(cat,color) in enumerate(zip(order,[teal,blue,amber])):
    vals=d[d.GapCategory==cat].groupby('Team').Points.mean().reindex(teams)
    ax.barh(y+(idx-1)*.22,vals,.20,color=color,label=cat)
ax.set_yticks(y,[short.get(t,t.removesuffix(' FC')) for t in teams]);ax.set_xlim(0,3);ax.grid(axis='x',alpha=.14)
ax.legend(loc='lower center',bbox_to_anchor=(.5,-.24),frameon=False,ncol=3,fontsize=8)
ax=fig.add_axes([.045,.075,.91,.225]);ax.axis('off')
ax.text(0,1.03,'Sample sizes and results',fontsize=13,fontweight='bold',color=dark)
headers=['Compared with opponent','Home games','Home PPG','Home win %','Away games','Away PPG','Away win %']
table=[]
for cat in order:
    rec=[cat]
    for v in ['Home','Away']:
        g=d[(d.GapCategory==cat)&(d.Venue==v)]
        rec += [str(len(g)),f'{g.Points.mean():.2f}',f'{g.Won.mean():.1%}']
    table.append(rec)
table=ax.table(cellText=table,colLabels=headers,cellLoc='center',bbox=[0,.04,1,.75],colWidths=[.25,.125,.125,.125,.125,.125,.125])
table.auto_set_font_size(False); table.set_fontsize(10)
for (ri,ci),cell in table.get_celld().items():
    cell.set_facecolor(dark if ri==0 else ('#FFFFFF' if ri%2 else '#E7EFEA'))
    cell.set_edgecolor('#F3F6F4');cell.set_text_props(color='white' if ri==0 else dark,weight='bold' if ri==0 else 'normal')
fig.text(.045,.032,'Source: OpenFootball CC0  •  Calendar days between league games, not total rest.  •  Descriptive results only, not causation.',fontsize=9,color=grey)
fig.savefig(ROOT/'report-preview.png',dpi=150,facecolor=fig.get_facecolor())
