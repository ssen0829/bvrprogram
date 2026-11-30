"""Render final-snapshot comparisons; these are not time-series curves."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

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


if __name__=='__main__':main()
