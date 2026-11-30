"""Fetch public research abstracts; no downloaded code is executed."""
from datetime import datetime,timezone
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]


def main():
    url='https://export.arxiv.org/api/query?id_list=2304.09669,2111.03059,2403.17533&max_results=3'
    raw=urllib.request.urlopen(url,timeout=25).read()
    ns={'a':'http://www.w3.org/2005/Atom'}
    entries=[]
    for e in ET.fromstring(raw).findall('a:entry',ns):
        entries.append({k:' '.join((e.findtext('a:'+k,default='',namespaces=ns)).split())for k in('id','title','summary','published')})
    data=dict(retrieved_at=datetime.now(timezone.utc).isoformat(),source=url,scope='Public abstracts only, not full-paper replication.',entries=entries)
    (ROOT/'validation/bvr320_research.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 本轮联网研究与适用范围','',f"检索时间UTC：{data['retrieved_at']}。仅阅读公开摘要，没有声称复现论文结果。",'']
    for e in entries:lines.extend([f"- [{e['title']}]({e['id'].replace('http:','https:')})",'  '+e['summary']])
    lines+=['','## 本项目采用的验证思路','',
        '- Autonomous Agent论文摘要提出奖励指标和自对弈；本轮采用多对手、红蓝评测和保留历史版本，未声称已经训练深度强化学习。',
        '- Engagement Decision Support摘要说明使用仿真数据评估交战质量；本轮从实际平台轨迹提出发射时序与目标几何假设，做独立消融。该论文的DCA任务指标不是本比赛胜负指标。',
        '- BVR Gym摘要明确指出装备小变化可能改变战果；因此不移植JSBSim策略到AFSIM，不把论文当作本地射程参数的证明。',
        '- 当前提交仍是标准库行为树策略。4090训练需要大量可控仿真样本、动作/状态训练管线和跨对手验证，不能用换LLM模型名代替战术效果。',
        '- 未下载并执行第三方代码；平台只读，不创建对局、不上传、不修改调度。']
    (ROOT/'reports/BVR320_RESEARCH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(entries=[e['title']for e in entries]),ensure_ascii=False))


if __name__=='__main__':main()
