"""Render final-snapshot comparisons, a cover and recorded per-match Elo."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

ROOT=Path(__file__).resolve().parents[1]


def main():
    data=json.loads((ROOT/'data/results.json').read_text(encoding='utf-8'))
    ids=[53,91,132,159,162,167,172,190,218,225,240,245,255]
    by_id={r['player_id']:r for r in data['records']};rows=[by_id[i]for i in ids]
    labels=[r['version'].replace('CR','').replace('_REVENGE',' R')for r in rows]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,(ax,bx)=plt.subplots(2,1,figsize=(13,7.8),gridspec_kw={'height_ratios':[1.6,1]},layout='constrained')
    fig.patch.set_facecolor('#f7f9fc')
    x=np.arange(len(rows));w=.34
    ax.bar(x-w/2,[r['online_elo']for r in rows],w,color='#92a7bf',label='Online cumulative Elo')
    ax.bar(x+w/2,[r['simulation_elo']for r in rows],w,color=['#e5a12b'if r['player_id']==225 else '#246b90'for r in rows],label='Unified simulation Elo')
    ax.set_ylim(1200,2000);ax.set_xticks(x,labels);ax.set_ylabel('Elo');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    ax.set_title('CR8.7 | #5 / 153 in the final unified simulation',loc='left',fontweight='bold',fontsize=18,pad=20)
    ax.legend(loc='upper left',frameon=False,ncol=2)
    n=ids.index(225);ax.annotate('1703.46',xy=(n+w/2,1703.46),xytext=(n+w/2,1770),ha='center',fontweight='bold',color='#986413',arrowprops={'arrowstyle':'-','color':'#986413'})
    chosen=[by_id[i]for i in (162,172,225)];y=np.arange(3)
    bx.barh(y-.18,[r['red_score_rate']*100 for r in chosen],.32,color='#c45d60',label='Red score rate')
    bx.barh(y+.18,[r['blue_score_rate']*100 for r in chosen],.32,color='#246b90',label='Blue score rate')
    for j,r in enumerate(chosen):
        for offset,key in ((-.18,'red_score_rate'),(.18,'blue_score_rate')):
            v=r[key]*100;bx.text(v+.7,j+offset,f'{v:.1f}%',va='center',fontsize=10)
    bx.set_yticks(y,[r['version']for r in chosen]);bx.invert_yaxis();bx.set_xlim(0,85);bx.set_xlabel('Score rate (%) | win = 1, draw = 0.5');bx.legend(loc='lower right',frameon=False);bx.grid(axis='x',alpha=.15);bx.set_axisbelow(True)
    fig.supxlabel('Final snapshot: 2026-11-30 10:00 CST | 2,048 simulation rounds | not a longitudinal Elo history',fontsize=9,color='#59677a')
    out=ROOT/'docs/assets';out.mkdir(exist_ok=True,parents=True)
    fig.savefig(out/'results.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)


COLORS={'CR8.1':'#287ca5','CR8.4':'#7064b4','CR8.7':'#d69a29'}


def render_cover():
    rows={r['version']:r for r in json.loads((ROOT/'data/results.json').read_text(encoding='utf-8'))['records']}
    fig=plt.figure(figsize=(14,4.6),facecolor='#101c2d')
    ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
    ax.text(.045,.88,'BVR AIR COMBAT AGENT',color='white',size=25,weight='bold')
    ax.text(.047,.78,'CR8.7  /  CR8.4  /  CR8.1',color='#a9bdd4',size=14)
    cards=[('CR8.7','UNIFIED SIMULATION BEST'),('CR8.4','ONLINE LEADERBOARD BEST'),('CR8.1','BALANCED REFERENCE')]
    for i,(name,label) in enumerate(cards):
        r=rows[name];x=.045+i*.32;c=COLORS[name]
        ax.add_patch(FancyBboxPatch((x,.14),.278,.53,boxstyle='round,pad=0.012,rounding_size=0.018',facecolor='#1c2c42',edgecolor='#30445f'))
        label_color={'CR8.7':'#e5b353','CR8.4':'#b6aceb','CR8.1':'#68bbdf'}[name]
        ax.text(x+.016,.585,label,color=label_color,size=9,weight='bold')
        ax.text(x+.016,.475,name,color='white',size=26,weight='bold')
        ax.text(x+.016,.35,f"Online  #{r['online_rank']}   |   Elo {r['online_elo']:.2f}",color='#c4d2e4',size=11)
        ax.text(x+.016,.245,f"Simulation  #{r['simulation_rank']}   |   Elo {r['simulation_elo']:.2f}",color='#c4d2e4',size=11)
    ax.text(.047,.055,'UESTC BVR CHALLENGE 2026  |  TEAM 2  |  Two scoring contexts, one documented project',color='#839bb8',size=9)
    fig.savefig(ROOT/'docs/assets/cover.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)


def render_history():
    data=json.loads((ROOT/'data/elo_history.json').read_text(encoding='utf-8'))
    fig,ax=plt.subplots(figsize=(13,5.6),layout='constrained');fig.patch.set_facecolor('#f7f9fc')
    ax.set_facecolor('#f7f9fc')
    ax.set_title('Recorded online Elo | CR8.1, CR8.4 and CR8.7',loc='left',fontsize=19,weight='bold',pad=18)
    for s in data['series']:
        x=[0]+[r['game']for r in s['matches']];y=[s['initial_elo']]+[r['elo_after']for r in s['matches']]
        c=COLORS[s['version']]
        ax.plot(x,y,color=c,linewidth=2.4,label=f"{s['version']}  ({s['record_count']} games)")
        ax.scatter(x[-1],y[-1],s=40,color=c,zorder=5)
        offset=20 if s['version']=='CR8.4'else -26 if s['version']=='CR8.1'else 12
        ax.annotate(f"{s['version']}  {y[-1]:.2f}",(x[-1],y[-1]),xytext=(10,offset),textcoords='offset points',color=c,weight='bold',fontsize=11)
    ax.axhline(1500,color='#9aabba',linestyle='--',linewidth=.8)
    ax.set_xlim(-3,180);ax.set_xlabel('Scored external match index for each Player (different schedules)',labelpad=10)
    ax.set_ylabel('Platform-recorded Elo');ax.grid(alpha=.15);ax.legend(loc='upper left',frameon=False)
    fig.supxlabel('No smoothing or interpolated games. Self-play excluded; platform fault flags retained in the data.',fontsize=9,color='#59677a')
    fig.savefig(ROOT/'docs/assets/elo_history.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)


if __name__=='__main__':
    main();render_cover();render_history()
