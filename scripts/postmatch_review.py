#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐局复盘链路：读取证据 → 运行检查 → 记录结构化发现。

只读工具。输入为 scripts/evaluate.py 生成的单个实验目录（或其下的单场目录），
输出 postmatch/findings.json 与 postmatch/report.md。不修改任何原始日志。

用法：
  python scripts/postmatch_review.py --experiment experiments/20261127_xxxx_label
  python scripts/postmatch_review.py --experiment <exp> --self-check --agent releases/SkateGuard_v3_2_0/player.py
  python scripts/postmatch_review.py --self-check --agent releases/SkateGuard_v3_2_0/player.py

证据约定：
  - 每条发现引用原始文件相对路径与行号；
  - 日志只有仿真时间（t），没有帧号；帧号一律记为“缺失”，不把 t 当帧号；
  - 用户提供或平台报告的描述不进入逐帧证据，只在报告限制中说明。
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import traceback
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]

PHASES = {"push", "commit", "support", "notch", "out", "recommit"}
ACTION_LIMITS = {"maneuver": 9, "direction": 2, "target_select": 10, "launch_select": 1}
CAT_CONFIRMED = "confirmed_problem"
CAT_HYPOTHESIS = "hypothesis"
CAT_MISSING = "missing_evidence"
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


@dataclass
class Finding:
    code: str
    category: str
    severity: str
    title: str
    match: str
    side: str = ""
    aircraft: str = ""
    frame: str = "缺失"
    sim_time: Optional[float] = None
    phase: str = ""
    maneuver: str = ""
    action: str = ""
    evidence: List[str] = field(default_factory=list)
    fact: str = ""
    hypothesis: str = ""
    falsification: str = ""
    check: str = ""
    result: str = ""
    conclusion: str = ""
    finding_id: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


class Findings:
    def __init__(self) -> None:
        self.items: List[Finding] = []
        self._seq = 0

    def add(self, **kwargs) -> Finding:
        self._seq += 1
        f = Finding(**kwargs)
        f.finding_id = f"F{self._seq:03d}"
        self.items.append(f)
        return f

    def grouped(self, category: str) -> List[Finding]:
        return [f for f in self.items if f.category == category]

    def sort(self) -> None:
        self.items.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.match, f.sim_time or 0))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_jsonl(path: Path) -> Tuple[List[Tuple[int, dict]], List[Tuple[int, str]]]:
    rows: List[Tuple[int, dict]] = []
    errors: List[Tuple[int, str]] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return rows, errors
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception as exc:  # noqa: BLE001 - 记录为证据
            errors.append((lineno, f"{type(exc).__name__}: {exc}"))
            continue
        if isinstance(obj, dict):
            rows.append((lineno, obj))
        else:
            errors.append((lineno, f"record is {type(obj).__name__}, not object"))
    return rows, errors


def read_lines(path: Path) -> List[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return []


def validate_action(action: Any) -> List[str]:
    problems: List[str] = []
    if not isinstance(action, dict):
        return [f"action is {type(action).__name__}, not object"]
    if set(action) != set(ACTION_LIMITS):
        problems.append(f"fields are {sorted(action)}, expected {sorted(ACTION_LIMITS)}")
    for key, maximum in ACTION_LIMITS.items():
        if key not in action:
            continue
        value = action[key]
        if type(value) is not int:
            problems.append(f"{key}={value!r} is not int")
        elif not 0 <= value <= maximum:
            problems.append(f"{key}={value} outside 0..{maximum}")
    return problems


def rel(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


# ------------------------------------------------------------------ 证据加载


@dataclass
class Match:
    index: int
    folder: Path
    row: dict
    result: Optional[dict]
    logs: Dict[str, List[Tuple[int, dict]]]
    log_errors: Dict[str, List[Tuple[int, str]]]
    console: List[str]
    mission: List[str]
    agent_side: Optional[str] = None
    opponent_side: Optional[str] = None

    @property
    def name(self) -> str:
        return self.folder.name


def load_match(folder: Path, index: int, row: Optional[dict]) -> Match:
    result = None
    rp = folder / "result.json"
    if rp.exists():
        try:
            result = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            result = {"_parse_error": True}
    logs, log_errors = {}, {}
    for side in ("red", "blue"):
        p = folder / f"{side}.jsonl"
        if p.exists():
            rows, errs = parse_jsonl(p)
            logs[side], log_errors[side] = rows, errs
    row = dict(row or {})
    agent_side = row.get("side") if row.get("side") in ("red", "blue") else None
    opponent_side = ("blue" if agent_side == "red" else "red") if agent_side else None
    return Match(index=index, folder=folder, row=row, result=result,
                 logs=logs, log_errors=log_errors,
                 console=read_lines(folder / "console.log"),
                 mission=read_lines(folder / "mission.log"),
                 agent_side=agent_side, opponent_side=opponent_side)


def load_experiment(path: Path) -> Tuple[List[Match], List[str]]:
    notes: List[str] = []
    rows: List[dict] = []
    mp = path / "matches.json"
    if mp.exists():
        try:
            data = json.loads(mp.read_text(encoding="utf-8"))
            if isinstance(data, list):
                rows = data
        except Exception as exc:
            notes.append(f"matches.json 解析失败：{exc}")
    folders = sorted([p for p in path.iterdir() if p.is_dir() and re.match(r"^\d{3}_", p.name)],
                     key=lambda p: p.name)
    matches = [load_match(p, i, rows[i] if i < len(rows) else None) for i, p in enumerate(folders)]
    if not folders:
        # 允许直接传入单场目录
        if (path / "result.json").exists() or (path / "red.jsonl").exists() or (path / "blue.jsonl").exists():
            matches = [load_match(path, 0, None)]
            notes.append("输入为单场目录，matches.json 不存在；计划局数按 1 计。")
        else:
            notes.append("目录中没有 000_* 形式的对局，也没有 result.json/red.jsonl/blue.jsonl。")
    if rows and len(rows) != len(matches):
        notes.append(f"matches.json 记录 {len(rows)} 条，实际对局目录 {len(matches)} 个，存在不匹配。")
    return matches, notes


# ------------------------------------------------------------------ 单场检查


def check_match(m: Match, f: Findings, exp_root: Path, default_check: str) -> None:
    side = m.agent_side or ("red" if "red" in m.logs else "blue")
    if side not in m.logs:
        f.add(code="PM-OBS-000", category=CAT_MISSING, severity="high",
              title="缺少本机日志", match=m.name, side=side,
              evidence=[f"{m.name}/{side}.jsonl (不存在)"],
              fact="未找到该阵营的逐帧日志。", check=default_check,
              result="文件不存在", conclusion="无法进行该阵营的逐帧检查。")
        return

    records = m.logs[side]
    log_rel = rel(m.folder / f"{side}.jsonl", exp_root)
    if m.log_errors.get(side):
        for lineno, err in m.log_errors[side]:
            f.add(code="PM-TIME-003", category=CAT_MISSING, severity="high",
                  title="日志行不是合法 JSON", match=m.name, side=side,
                  evidence=[f"{log_rel}:{lineno}"], fact=f"解析错误：{err}",
                  check=default_check, result="该行被跳过", conclusion="该行证据不可用，需重新生成。")
    if not records:
        f.add(code="PM-OBS-000", category=CAT_MISSING, severity="high",
              title="本机日志为空", match=m.name, side=side,
              evidence=[f"{log_rel}"], fact="日志文件存在但没有可解析记录。",
              check=default_check, result="0 条记录", conclusion="无法检查。")
        return

    # --- 结果与错误
    if not isinstance(m.result, dict):
        f.add(code="PM-ERR-001", category=CAT_CONFIRMED, severity="high",
              title="缺少 result.json", match=m.name, side=side,
              evidence=[f"{m.name}/result.json (不存在)"], fact="对局结果文件缺失。",
              check=default_check, result="文件不存在", conclusion="该局不能计入有效对局。")
    elif m.result.get("error") or m.result.get("_parse_error"):
        f.add(code="PM-ERR-002", category=CAT_CONFIRMED, severity="high",
              title="对局运行错误", match=m.name, side=side,
              evidence=[f"{m.name}/result.json"], fact=f"error={m.result.get('error')!r}",
              check=default_check, result="worker 报错", conclusion="该局按错误局统计，不计平局。")

    for lineno, line in enumerate(m.console, 1):
        low = line.lower()
        benign_reset = "可能是afsim引擎在重启中" in low
        hard = "traceback" in low or "exception" in low
        if hard:
            f.add(code="PM-ERR-003", category=CAT_CONFIRMED, severity="high",
                  title="console.log 出现异常", match=m.name, side=side,
                  evidence=[f"{m.name}/console.log:{lineno}"], fact=line.strip()[:300],
                  check=default_check, result="异常文本命中", conclusion="需确认该局是否仍有效。")
            break
        if re.search(r"\berror\b", low) or "failed" in low:
            valid_result = isinstance(m.result, dict) and m.result.get("result") in ("red_win", "blue_win", "draw")
            if benign_reset:
                f.add(code="PM-ERR-004", category=CAT_HYPOTHESIS, severity="low",
                      title="reset 阶段出现引擎连接重试", match=m.name, side=side,
                      evidence=[f"{m.name}/console.log:{lineno}"], fact=line.strip()[:300],
                      hypothesis="mission gRPC 在端口刚就绪时尚未可用，bvr_env 在 reset 阶段重试连接。",
                      falsification="若该消息之后对局正常推进并有有效结果，则为启动竞态；若对局报错或首帧缺失，则不是良性重试。",
                      check=default_check,
                      result=("对局仍产生有效结果" if valid_result else "对局未产生有效结果"),
                      conclusion="启动竞态重试，按环境/工具问题记录，不计为策略缺陷。")
            else:
                f.add(code="PM-ERR-005", category=CAT_HYPOTHESIS, severity="medium",
                      title="console.log 出现 error/failed 文本", match=m.name, side=side,
                      evidence=[f"{m.name}/console.log:{lineno}"], fact=line.strip()[:300],
                      hypothesis="运行时错误或外部依赖异常。",
                      falsification="若同局结果有效且无 traceback，则可能是可恢复告警。",
                      check=default_check, result="需人工核对上下文",
                      conclusion="未达到确认问题标准，列为待验证。")
            break
    if not m.console:
        f.add(code="PM-MISS-002", category=CAT_MISSING, severity="medium",
              title="缺少 console.log", match=m.name, side=side,
              evidence=[f"{m.name}/console.log (不存在或为空)"], fact="无法核对进程异常。",
              check=default_check, result="文件缺失", conclusion="运行异常只能依据 result.json 判断。")

    # --- 时间与重复决策
    last_t: Optional[float] = None
    seen_times: Dict[float, set] = {}
    blocks_seen = 0
    for lineno, rec in records:
        t = rec.get("time")
        if not isinstance(t, (int, float)) or isinstance(t, bool):
            f.add(code="PM-OBS-001", category=CAT_MISSING, severity="high",
                  title="记录缺少有效的仿真时间", match=m.name, side=side,
                  evidence=[f"{log_rel}:{lineno}"], fact=f"time={t!r}",
                  check=default_check, result="无法定位时间", conclusion="该记录不能作为时间证据。")
            continue
        t = float(t)
        if last_t is not None and t < last_t:
            f.add(code="PM-TIME-001", category=CAT_CONFIRMED, severity="medium",
                  title="仿真时间倒退", match=m.name, side=side, sim_time=t,
                  evidence=[f"{log_rel}:{lineno}"], fact=f"t={t} 小于上一条 {last_t}",
                  check=default_check, result="时间序列非单调", conclusion="需确认是否新 episode 未 reset 或日志拼接错误。")
        last_t = t
        if t in seen_times:
            blocks_seen += 1
        seen_times.setdefault(t, set()).add(lineno)

    if blocks_seen:
        f.add(code="PM-TIME-002", category=CAT_HYPOTHESIS, severity="low",
              title="同一仿真时间出现多条记录", match=m.name, side=side,
              evidence=[f"{log_rel}（{blocks_seen} 个重复时间块）"],
              fact="同一 t 被记录多次。",
              hypothesis="同一帧被重复 step，或日志被重复写入。",
              falsification="若调用方每帧只调用一次 step 且日志只写一次，则不应出现重复块。",
              check=default_check, result="重复时间块计数见证据",
              conclusion="接口契约要求每帧调用一次；重复调用会重复 tick，不属于必须支持的输入。")

    # --- 动作契约、发射与决策
    decisions_missing = all(not rec.get("decisions") for _, rec in records)
    if decisions_missing:
        f.add(code="PM-MISS-003", category=CAT_MISSING, severity="medium",
              title="日志缺少 decisions 字段", match=m.name, side=side,
              evidence=[log_rel], fact="没有任何决策记录。",
              check=default_check, result="字段缺失", conclusion="无法关联阶段、机动与最终动作。")

    frames_present = any("frame" in rec or "step_index" in rec for _, rec in records)
    if not frames_present:
        f.add(code="PM-MISS-004", category=CAT_MISSING, severity="medium",
              title="日志只有仿真时间，没有帧号", match=m.name, side=side,
              evidence=[log_rel], fact="所有记录只有 time 字段，没有 frame/step_index。",
              check=default_check, result="帧号缺失",
              conclusion="报告中的 frame 一律记为缺失；不得用 time 冒充帧号。")

    targets_present = any("targets" in rec for _, rec in records)
    if not targets_present:
        f.add(code="PM-MISS-005", category=CAT_MISSING, severity="medium",
              title="日志缺少当帧目标列表", match=m.name, side=side,
              evidence=[log_rel], fact="记录中没有 targets/目标名列表。",
              check=default_check, result="无法还原 target_select 映射",
              conclusion="只能校验 target_select 取值域，不能验证索引是否指向正确目标。")

    defending: Dict[str, Tuple[Optional[float], int]] = {}
    last_phase = "push"
    phase_scope_reported = False
    for lineno, rec in records:
        t = rec.get("time")
        t = float(t) if isinstance(t, (int, float)) and not isinstance(t, bool) else None
        raw_frame = rec.get("frame", rec.get("step_index"))
        frame_s = (str(int(raw_frame)) if isinstance(raw_frame, (int, float)) and not isinstance(raw_frame, bool)
                   else "缺失")
        actions = rec.get("actions") or {}
        decisions = rec.get("decisions") or []
        events = rec.get("events") or []
        targets = rec.get("targets") or {}

        # Defense state changes happen inside flight.update before this frame's
        # decisions/actions. Apply them first so a same-frame defense_exit is not
        # mistaken for "launching while defending". The recorded entry also keeps
        # the inbound threat's range, so launches during the early (non-urgent)
        # defense window can be told apart from launches while fleeing.
        for ev in events:
            if not isinstance(ev, dict):
                continue
            kind = ev.get("event")
            jet = ev.get("jet")
            if kind == "defense_enter" and jet:
                threat = ev.get("threat")
                thr_range = None
                if isinstance(threat, dict):
                    try:
                        thr_range = float(threat.get("range_m"))
                    except (TypeError, ValueError):
                        thr_range = None
                defending[jet] = (float(ev["t"]) if isinstance(ev.get("t"), (int, float)) else t,
                                  lineno, thr_range)
            elif kind == "defense_exit" and jet:
                defending.pop(jet, None)

        if not isinstance(actions, dict):
            f.add(code="PM-ACT-003", category=CAT_CONFIRMED, severity="medium",
                  title="actions 字段类型错误", match=m.name, side=side, sim_time=t,
                  evidence=[f"{log_rel}:{lineno}"], fact=f"actions 是 {type(actions).__name__}",
                  check=default_check, result="无法解析动作", conclusion="该帧动作证据不可用。")
            actions = {}

        for pid, action in actions.items():
            problems = validate_action(action)
            if problems:
                f.add(code="PM-ACT-001", category=CAT_CONFIRMED, severity="high",
                      title="动作字段或取值非法", match=m.name, side=side, aircraft=pid,
                      frame=frame_s, sim_time=t,
                      evidence=[f"{log_rel}:{lineno}"], action=json.dumps(action, ensure_ascii=False),
                      fact="；".join(problems), check=default_check,
                      result="契约校验失败", conclusion="该动作可能被平台裁剪或判负，必须修复。")
            if isinstance(action, dict) and action.get("launch_select"):
                if action.get("target_select") == 10:
                    f.add(code="PM-ACT-002", category=CAT_CONFIRMED, severity="high",
                          title="发射请求使用无效目标索引", match=m.name, side=side,
                          aircraft=pid, frame=frame_s, sim_time=t,
                          evidence=[f"{log_rel}:{lineno}"],
                          action=json.dumps(action, ensure_ascii=False),
                          fact="launch_select=1 且 target_select=10（无目标）。",
                          check=default_check, result="非法组合",
                          conclusion="发射必须绑定当帧有效目标索引；该帧可能被平台拒绝。")
                if pid in defending:
                    entry = defending[pid]
                    thr_range = entry[2] if len(entry) > 2 else None
                    urgent = thr_range is not None and thr_range <= 32000.0
                    if urgent:
                        f.add(code="PM-DEF-001", category=CAT_CONFIRMED, severity="high",
                              title="防御状态下仍申请发射", match=m.name, side=side, aircraft=pid,
                              frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                              action=json.dumps(action, ensure_ascii=False),
                              fact=f"该机仍在 defense 保持窗口内(威胁 {thr_range:.0f} m, 已到 urgent 段)却给出 launch_select=1。",
                              check=default_check, result="逃跑段发射, 与防御语义冲突",
                              conclusion="检查防御门控是否被绕过或日志顺序错误。")
                    else:
                        f.add(code="PM-DEF-001", category=CAT_HYPOTHESIS, severity="low",
                              title="防御窗口早期申请发射", match=m.name, side=side, aircraft=pid,
                              frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                              action=json.dumps(action, ensure_ascii=False),
                              fact=(f"defense 窗口内 launch_select=1；威胁距离 "
                                    f"{thr_range:.0f} m" if thr_range is not None
                                    else "defense 窗口内 launch_select=1；威胁距离未知"),
                              check=default_check, result="shoot-through 设计允许防御早期完成齐射",
                              conclusion="若该版本有意移除防御发射门控(shoot_through 系)则为预期行为；否则为门控绕过。")

        # 事件：阶段链与防御
        for ev in events:
            if not isinstance(ev, dict):
                continue
            kind = ev.get("event")
            ev_t = ev.get("t")
            if kind == "phase":
                missing = [k for k in ("frm", "to", "reason") if not ev.get(k)]
                if missing:
                    f.add(code="PM-LOG-001", category=CAT_CONFIRMED, severity="medium",
                          title="阶段事件缺少字段", match=m.name, side=side, frame=frame_s,
                          sim_time=t, phase=str(ev.get("to") or ""),
                          evidence=[f"{log_rel}:{lineno}"],
                          fact=f"缺少 {missing}；事件={json.dumps(ev, ensure_ascii=False)[:200]}",
                          check=default_check, result="字段不完整",
                          conclusion="阶段切换无法完整追溯旧值/新值/原因。")
                if ev.get("to") not in PHASES or ev.get("frm") not in PHASES:
                    f.add(code="PM-LOG-002", category=CAT_CONFIRMED, severity="medium",
                          title="阶段名不在源码枚举中", match=m.name, side=side,
                          frame=frame_s, sim_time=t,
                          evidence=[f"{log_rel}:{lineno}"],
                          fact=f"frm={ev.get('frm')!r} to={ev.get('to')!r}",
                          check=default_check, result="未知阶段", conclusion="需核对阶段枚举与日志来源。")
                if ev.get("frm") and ev.get("frm") != last_phase:
                    f.add(code="PM-LOG-003", category=CAT_CONFIRMED, severity="medium",
                          title="阶段链不连续", match=m.name, side=side, frame=frame_s,
                          sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                          fact=f"事件 frm={ev.get('frm')}，上一条已知阶段={last_phase}",
                          check=default_check, result="链断裂", conclusion="可能存在漏日志或并发更新。")
                if ev.get("to") in PHASES:
                    last_phase = ev["to"]
                if not phase_scope_reported and not any(k in ev for k in ("jets", "jet", "aircraft")):
                    phase_scope_reported = True
                    f.add(code="PM-LOG-004", category=CAT_CONFIRMED, severity="low",
                          title="阶段事件未记录相关飞机", match=m.name, side=side,
                          frame=frame_s, sim_time=t,
                          evidence=[f"{log_rel}:{lineno}"],
                          fact="phase 事件只有 frm/to/reason/out_type，没有 jets/aircraft。",
                          check=default_check, result="作用范围缺失",
                          conclusion="共享阶段无法直接对应到具体飞机；候选修复应补充 jets。")
                if "jets" in ev:
                    jets = ev.get("jets")
                    if not isinstance(jets, list) or not jets:
                        f.add(code="PM-LOG-006", category=CAT_CONFIRMED, severity="low",
                              title="phase.jets 不是非空列表", match=m.name, side=side,
                              frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                              fact=f"jets={jets!r}", check=default_check,
                              result="作用范围非法", conclusion="阶段事件无法可靠对应飞机。")
                    elif isinstance(actions, dict) and set(jets) != set(actions):
                        f.add(code="PM-LOG-006", category=CAT_HYPOTHESIS, severity="low",
                              title="phase.jets 与当帧动作飞机不一致", match=m.name, side=side,
                              frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                              fact=f"jets={sorted(jets)}，actions={sorted(actions)}",
                              hypothesis="阶段更新时的存活集合与动作集合不同步。",
                              falsification="若 jets 包含已损失飞机或缺少有动作的飞机，集合应不同；否则二者应一致。",
                              check=default_check, result="集合差异",
                              conclusion="需核对 phase 事件写入时机；单帧差异不能判定缺陷。")
                if ev.get("frame") is not None and isinstance(raw_frame, (int, float)) \
                        and int(ev["frame"]) != int(raw_frame):
                    f.add(code="PM-LOG-007", category=CAT_CONFIRMED, severity="medium",
                          title="阶段事件 frame 与记录 frame 不一致", match=m.name, side=side,
                          frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                          fact=f"event.frame={ev.get('frame')}，record.frame={int(raw_frame)}",
                          check=default_check, result="帧号错位", conclusion="事件与记录无法按帧对齐。")

        rec_phase = rec.get("phase")
        if isinstance(rec_phase, str):
            if rec_phase not in PHASES:
                f.add(code="PM-LOG-002", category=CAT_CONFIRMED, severity="low",
                      title="记录中的阶段名不在枚举中", match=m.name, side=side,
                      frame=frame_s, sim_time=t, phase=rec_phase,
                      evidence=[f"{log_rel}:{lineno}"],
                      fact=f"phase={rec_phase!r}", check=default_check,
                      result="未知阶段", conclusion="需核对阶段枚举。")
            elif rec_phase != last_phase:
                f.add(code="PM-LOG-003", category=CAT_CONFIRMED, severity="low",
                      title="记录阶段与事件链不一致", match=m.name, side=side,
                      frame=frame_s, sim_time=t, phase=rec_phase,
                      evidence=[f"{log_rel}:{lineno}"],
                      fact=f"记录 phase={rec_phase}，事件链推导={last_phase}",
                      check=default_check, result="不一致", conclusion="阶段日志的消费顺序或写入时机存在问题。")

        # 决策与动作一致性
        by_pid: Dict[str, List[dict]] = {}
        for d in decisions:
            if isinstance(d, dict):
                by_pid.setdefault(str(d.get("pid")), []).append(d)
        for pid, ds in by_pid.items():
            if len(ds) > 1:
                f.add(code="PM-DUP-001", category=CAT_CONFIRMED, severity="medium",
                      title="同一帧同一飞机出现多条决策", match=m.name, side=side,
                      aircraft=pid, frame=frame_s, sim_time=t,
                      evidence=[f"{log_rel}:{lineno}"],
                      fact=f"{len(ds)} 条决策：{[dd.get('node') for dd in ds]}",
                      check=default_check, result="重复 tick 痕迹",
                      conclusion="同一帧每棵树应只 tick 一次；需检查是否重复调用 step。")
            for d in ds:
                if d.get("t") is not None and t is not None and float(d["t"]) != t:
                    f.add(code="PM-LOG-005", category=CAT_CONFIRMED, severity="medium",
                          title="决策时间与记录时间不一致", match=m.name, side=side,
                          aircraft=pid, frame=frame_s, sim_time=t,
                          evidence=[f"{log_rel}:{lineno}"],
                          fact=f"decision.t={d.get('t')}，record.time={t}",
                          check=default_check, result="时间错位", conclusion="决策与动作不能按同一帧关联。")
                if d.get("frame") is not None and isinstance(raw_frame, (int, float)) \
                        and int(d["frame"]) != int(raw_frame):
                    f.add(code="PM-LOG-007", category=CAT_CONFIRMED, severity="medium",
                          title="决策 frame 与记录 frame 不一致", match=m.name, side=side,
                          aircraft=pid, frame=frame_s, sim_time=t,
                          evidence=[f"{log_rel}:{lineno}"],
                          fact=f"decision.frame={d.get('frame')}，record.frame={int(raw_frame)}",
                          check=default_check, result="帧号错位", conclusion="决策与记录无法按帧对齐。")
                if d.get("launch"):
                    action = actions.get(pid) if isinstance(actions, dict) else None
                    if not (isinstance(action, dict) and action.get("launch_select")):
                        f.add(code="PM-ACT-004", category=CAT_CONFIRMED, severity="high",
                              title="决策记录发射但动作未发射", match=m.name, side=side,
                              aircraft=pid, frame=frame_s, sim_time=t,
                              evidence=[f"{log_rel}:{lineno}"],
                              action=json.dumps(action, ensure_ascii=False) if action else "缺失",
                              fact=f"decision launch=True target={d.get('target')!r}",
                              check=default_check, result="决策/动作不一致",
                              conclusion="发射记录与下发动作不一致，统计发射数会失真。")
                    if not d.get("target"):
                        f.add(code="PM-ACT-005", category=CAT_CONFIRMED, severity="medium",
                              title="发射决策没有目标名", match=m.name, side=side,
                              aircraft=pid, frame=frame_s, sim_time=t,
                              evidence=[f"{log_rel}:{lineno}"],
                              fact="launch=True 但 target 为空", check=default_check,
                              result="目标缺失", conclusion="无法建立发射与目标的关联。")
                    if pid in defending:
                        entry = defending[pid]
                        thr_range = entry[2] if len(entry) > 2 else None
                        urgent = thr_range is not None and thr_range <= 32000.0
                        if urgent:
                            f.add(code="PM-DEF-001", category=CAT_CONFIRMED, severity="high",
                                  title="防御状态下仍记录发射", match=m.name, side=side,
                                  aircraft=pid, frame=frame_s, sim_time=t,
                                  evidence=[f"{log_rel}:{lineno}"],
                                  fact=f"决策 launch=True 时该机处于 defense 窗口(威胁 {thr_range:.0f} m, urgent 段)。",
                                  check=default_check, result="逃跑段发射, 与防御语义冲突",
                                  conclusion="需检查 commit/shot_window 的防御门控。")
                        else:
                            f.add(code="PM-DEF-001", category=CAT_HYPOTHESIS, severity="low",
                                  title="防御窗口早期记录发射", match=m.name, side=side,
                                  aircraft=pid, frame=frame_s, sim_time=t,
                                  evidence=[f"{log_rel}:{lineno}"],
                                  fact=(f"决策 launch=True 时该机处于 defense 窗口；威胁距离 "
                                        f"{thr_range:.0f} m" if thr_range is not None
                                        else "决策 launch=True 时该机处于 defense 窗口；威胁距离未知"),
                                  check=default_check, result="shoot-through 设计允许防御早期完成齐射",
                                  conclusion="shoot_through 系版本为预期行为；否则需检查防御门控。")
                    # 目标索引 → 名称映射（仅在日志提供 targets 时）
                    if isinstance(action, dict) and isinstance(targets, dict) and pid in targets:
                        names = targets.get(pid)
                        idx = action.get("target_select")
                        if isinstance(names, list) and isinstance(idx, int) and 0 <= idx < len(names):
                            expected = names[idx]
                            if d.get("target") and d.get("target") != expected:
                                f.add(code="PM-ACT-006", category=CAT_CONFIRMED, severity="high",
                                      title="发射目标索引与决策目标不一致", match=m.name, side=side,
                                      aircraft=pid, frame=frame_s, sim_time=t,
                                      evidence=[f"{rel(m.folder / f'{side}.jsonl', exp_root)}:{lineno}"],
                                      action=json.dumps(action, ensure_ascii=False),
                                      fact=f"target_select={idx} 映射到 {expected!r}，决策目标为 {d.get('target')!r}",
                                      check=default_check, result="索引错位",
                                      conclusion="target_select 必须指向决策中的同一目标；平台可能把导弹发射给错误目标。")

        # 有决策但没有动作
        for pid in by_pid:
            if isinstance(actions, dict) and pid not in actions:
                f.add(code="PM-OBS-002", category=CAT_CONFIRMED, severity="medium",
                      title="飞机有决策但缺少动作", match=m.name, side=side, aircraft=pid,
                      frame=frame_s, sim_time=t, evidence=[f"{log_rel}:{lineno}"],
                      fact="decisions 里出现该机，actions 里没有。",
                      check=default_check, result="动作缺失",
                      conclusion="该帧可能没有把动作下发给平台，或飞机已损失需核实。")

    # 防御未退出（仅检查终局仍在行动的飞机，避免把已损失飞机算作异常）
    last_actions = {}
    if records:
        last_actions = records[-1][1].get("actions") or {}
    active_def = {pid: v for pid, v in defending.items() if isinstance(last_actions, dict) and pid in last_actions}
    if active_def:
        detail = "；".join(f"{pid} 在 t={v[0]}s 进入（{log_rel}:{v[1]}）" for pid, v in sorted(active_def.items()))
        f.add(code="PM-DEF-002", category=CAT_HYPOTHESIS, severity="low",
              title="终局仍处于防御保持", match=m.name, side=side,
              aircraft=",".join(sorted(active_def)),
              evidence=[f"{log_rel}:{v[1]}" for _, v in sorted(active_def.items())],
              fact=f"未配对 defense_exit：{detail}；终局仍有该机动作。",
              hypothesis="防御保持窗口尚未到点，或 defense_exit 未记录。",
              falsification="若终局前仍有针对该机的在飞来弹且窗口被持续续期，则属正常保持；若来弹已消失且超过 defense_hold_s，则是漏记/状态未清理。",
              check=default_check, result="未配对防御事件",
              conclusion="单凭未退出不能判定缺陷；需结合在飞来弹时间线确认。")


# ------------------------------------------------------------------ 实验级检查


def trajectory_fingerprint(m: Match) -> Optional[str]:
    side = m.agent_side or ("red" if "red" in m.logs else "blue")
    rows = m.logs.get(side) or []
    if not rows:
        return None
    h = hashlib.sha256()
    for _, rec in rows:
        payload = {
            "t": rec.get("time"),
            "actions": rec.get("actions"),
            "phase": rec.get("phase"),
            "decisions": [
                {k: d.get(k) for k in ("pid", "maneuver", "direction", "target", "launch", "phase", "node")}
                for d in (rec.get("decisions") or []) if isinstance(d, dict)
            ],
            "phase_events": [e for e in (rec.get("events") or []) if isinstance(e, dict) and e.get("event") == "phase"],
        }
        h.update(json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode())
    return h.hexdigest()


def check_duplicates(matches: List[Match], f: Findings, exp_root: Path, default_check: str) -> Dict[str, List[str]]:
    groups: Dict[str, List[str]] = {}
    for m in matches:
        fp = trajectory_fingerprint(m)
        if fp:
            groups.setdefault(fp, []).append(m.name)
    dupes = {fp: names for fp, names in groups.items() if len(names) > 1}
    for fp, names in dupes.items():
        f.add(code="PM-DUP-002", category=CAT_HYPOTHESIS, severity="info",
              title="重复轨迹：不能作为独立样本", match=", ".join(names),
              evidence=[f"{n}/{('red' if (next((m for m in matches if m.name == n), None) and (next(m for m in matches if m.name == n).agent_side) == 'red') else 'blue')}.jsonl" for n in names],
              fact=f"轨迹指纹 {fp[:16]} 相同，涉及 {len(names)} 场：{names}",
              hypothesis="这些对局由相同的确定性初始条件和相同动作序列产生。",
              falsification="若其中任一场的实际初始观测或动作序列不同，指纹应不同。",
              check=default_check, result="指纹一致",
              conclusion="重复运行只算一条独特轨迹；汇总胜率与指标不得按场次重复加权。")
    return dupes


def summary(matches: List[Match], dupes: Dict[str, List[str]], notes: List[str]) -> dict:
    planned = len(matches)
    actual = len([m for m in matches if m.result is not None])
    valid, errors = 0, 0
    wdl = {"win": 0, "draw": 0, "loss": 0, "unknown": 0}
    rows = []
    for m in matches:
        r = m.result if isinstance(m.result, dict) else {}
        err = bool(r.get("error") or r.get("_parse_error")) or m.result is None
        if err:
            errors += 1
            outcome = "error"
        else:
            valid += 1
            side = m.agent_side
            res = r.get("result")
            if res == "draw":
                outcome = "draw"
            elif res == f"{side}_win":
                outcome = "win"
            elif res in ("red_win", "blue_win"):
                outcome = "loss"
            else:
                outcome = "unknown"
        wdl[outcome] = wdl.get(outcome, 0) + 1
        rows.append({
            "match": m.name,
            "opponent": m.row.get("opponent"),
            "side": m.agent_side,
            "repeat": m.row.get("repeat"),
            "outcome": outcome,
            "red_remaining": r.get("red_remaining"),
            "blue_remaining": r.get("blue_remaining"),
            "sim_time": r.get("sim_time"),
            "replay": r.get("replay"),
        })
    return {
        "planned": planned, "actual": actual, "valid": valid, "errors": errors,
        "win": wdl.get("win", 0), "draw": wdl.get("draw", 0), "loss": wdl.get("loss", 0),
        "unknown": wdl.get("unknown", 0),
        "self_play": sum(1 for m in matches if str(m.row.get("opponent", "")).startswith("self")),
        "duplicate_groups": dupes, "matches": rows,
        "elo": "不可得（本地评估不产生平台 ELO；平台 before/after 需另行导入）",
        "notes": notes,
    }


# ------------------------------------------------------------------ 合约自检


def _fixture(side: str = "red"):
    enemy = "blue" if side == "red" else "red"
    jets = {}
    for i in (1, 2):
        targets = {f"{enemy}_{j}": dict(target_latitude=48.8 + j * 0.03, target_longitude=2.5,
                                        target_altitude=9000, target_heading=270, target_speed=300)
                   for j in (1, 2)}
        jets[f"{side}_{i}"] = dict(entity_type="fighter", is_alive=1,
                                   pos=dict(latitude=48.8 + i * 0.03, longitude=2.0, altitude=9000),
                                   att=dict(heading=90), speed=300,
                                   weapons={"fox3": {"count": 4}}, targets=targets)
    raw = {side: jets, enemy: {}, "time": 100}
    observation = {
        n: dict(agent_flag=side, agent_done=False,
                obs=dict(raw=raw, self=p,
                         targets=[{"name": t, "range_m": 35000} for t in p["targets"]]))
        for n, p in jets.items()
    }
    return raw, observation


def load_agent_module(agent_path: Path):
    spec = importlib.util.spec_from_file_location("_postmatch_agent", agent_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载 agent: {agent_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run_contract_checks(agent_path: Path, f: Findings, check_cmd: str) -> List[dict]:
    checks: List[dict] = []

    def record(name: str, status: str, detail: str):
        checks.append({"check": name, "status": status, "detail": detail})

    module = load_agent_module(agent_path)
    raw, obs = _fixture()
    raw_b, obs_b = _fixture("blue")

    # 1) reset 清理
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        p.step(obs)
        p.flight.defending["red_1"] = (999, {})
        p.flight.retry_after["red_1"] = 1
        p.previous_actions["red_1"] = {"maneuver": 1, "direction": 0, "target_select": 0, "launch_select": 0}
        p.step_index = 7
        p.reset(side="blue", platforms=["blue_1", "blue_2"])
        bad = []
        if getattr(p.flight, "defending", None):
            bad.append(f"defending={p.flight.defending}")
        if getattr(p.flight, "retry_after", None):
            bad.append(f"retry_after={getattr(p.flight, 'retry_after', None)}")
        if getattr(p.flight, "time", 0) is not None:
            bad.append(f"flight.time={p.flight.time}")
        if getattr(p.flight, "step_index", 0) is not None:
            bad.append(f"flight.step_index={p.flight.step_index}")
        if p.step_index != 0:
            bad.append(f"player.step_index={p.step_index}")
        if p.previous_actions:
            bad.append("previous_actions 非空")
        if set(p.boards) != {"blue_1", "blue_2"}:
            bad.append(f"boards={sorted(p.boards)}")
        if bad:
            f.add(code="PM-CON-001", category=CAT_CONFIRMED, severity="high",
                  title="reset 未清理跨局状态", match="self-check", aircraft=", ".join(bad),
                  evidence=[rel(agent_path, ROOT)], fact="；".join(bad),
                  check=check_cmd, result="失败", conclusion="新一局会继承上一局状态。")
            record("reset-isolation", "fail", "；".join(bad))
        else:
            record("reset-isolation", "pass", "defending/retry_after/time/step_index/previous_actions/boards 均清除")
    except Exception as exc:
        f.add(code="PM-CON-001", category=CAT_MISSING, severity="high",
              title="reset 检查无法执行", match="self-check",
              evidence=[rel(agent_path, ROOT)], fact=f"{type(exc).__name__}: {exc}",
              check=check_cmd, result="异常", conclusion="检查未完成，不能判定 reset 正常。")
        record("reset-isolation", "error", str(exc))
        traceback.print_exc()

    # 2) 同帧重复 step
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        a1 = p.step(obs)
        t1 = getattr(p.flight, "time", None)
        d1, e1 = len(getattr(p, "last_decisions", [])), len(getattr(p, "last_events", []))
        a2 = p.step(obs)
        t2 = getattr(p.flight, "time", None)
        d2, e2 = len(getattr(p, "last_decisions", [])), len(getattr(p, "last_events", []))
        if t1 == t2 and (d2 or e2):
            f.add(code="PM-CON-002", category=CAT_HYPOTHESIS, severity="low",
                  title="同一帧重复 step 会重复推进", match="self-check",
                  evidence=[rel(agent_path, ROOT)],
                  fact=f"t={t1} 重复调用：第 2 次产生 {d2} 条决策、{e2} 个事件。",
                  hypothesis="重复调用被当作新的一步，共享态势与行为树再次 tick。",
                  falsification="若接口保证每帧只调用一次 step，这不是线上缺陷；若调用方可能重试，则应幂等。",
                  check=check_cmd, result="重复推进",
                  conclusion="接口文档要求每帧一次；不得由调用方重复调用。是否需要幂等由接口契约决定。")
            record("duplicate-step", "observed", f"t={t1}，第二次 {d2} 决策/{e2} 事件")
        else:
            record("duplicate-step", "pass", "同帧第二次调用无新增决策/事件")
    except Exception as exc:
        record("duplicate-step", "error", f"{type(exc).__name__}: {exc}")

    # 3) 缺失/部分观测
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        a = p.step({"red_1": {"agent_done": False, "obs": {}}})
        problems = validate_action(a.get("red_1")) if "red_1" in a else ["缺少 red_1 动作"]
        p2 = module.Player()
        p2.reset(side="red", platforms=["red_1", "red_2"])
        b = p2.step({"red_1": {"agent_done": False, "obs": {"raw": None}}})
        problems += validate_action(b.get("red_1")) if "red_1" in b else ["缺少 red_1 动作"]
        if problems:
            f.add(code="PM-CON-003", category=CAT_CONFIRMED, severity="high",
                  title="缺失观测时的回退动作非法", match="self-check",
                  evidence=[rel(agent_path, ROOT)], fact="；".join(problems),
                  check=check_cmd, result="失败", conclusion="平台可能在假观测或部分观测下判负。")
            record("missing-observation", "fail", "；".join(problems))
        else:
            record("missing-observation", "pass", "空 obs / raw=None 均返回合法回退动作")
    except Exception as exc:
        f.add(code="PM-CON-003", category=CAT_MISSING, severity="high",
              title="缺失观测检查无法执行", match="self-check",
              evidence=[rel(agent_path, ROOT)], fact=f"{type(exc).__name__}: {exc}",
              check=check_cmd, result="异常", conclusion="检查未完成。")
        record("missing-observation", "error", str(exc))

    # 4) 两机共享态势只更新一次
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        p.step(obs)
        decisions = getattr(p, "last_decisions", [])
        per_pid = {}
        for d in decisions:
            if isinstance(d, dict):
                per_pid[d.get("pid")] = per_pid.get(d.get("pid"), 0) + 1
        phase_events = [e for e in getattr(p, "last_events", []) if isinstance(e, dict) and e.get("event") == "phase"]
        if any(v > 1 for v in per_pid.values()):
            f.add(code="PM-CON-004", category=CAT_CONFIRMED, severity="medium",
                  title="两机同帧产生重复决策", match="self-check",
                  evidence=[rel(agent_path, ROOT)], fact=f"每机决策数={per_pid}",
                  check=check_cmd, result="重复", conclusion="共享态势更新或树 tick 被重复执行。")
            record("shared-update", "fail", f"{per_pid}")
        elif len(phase_events) > 1:
            f.add(code="PM-CON-004", category=CAT_CONFIRMED, severity="medium",
                  title="同帧产生多个阶段事件", match="self-check",
                  evidence=[rel(agent_path, ROOT)], fact=f"phase 事件={len(phase_events)}",
                  check=check_cmd, result="重复", conclusion="共享阶段被重复推进。")
            record("shared-update", "fail", f"phase 事件 {len(phase_events)}")
        else:
            record("shared-update", "pass", f"每机决策数={per_pid}，phase 事件={len(phase_events)}")
    except Exception as exc:
        record("shared-update", "error", f"{type(exc).__name__}: {exc}")

    # 5) 首帧动作合法
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        acts = p.step(obs)
        bad = {pid: validate_action(a) for pid, a in acts.items() if validate_action(a)}
        if set(acts) != {"red_1", "red_2"} or bad:
            f.add(code="PM-CON-005", category=CAT_CONFIRMED, severity="high",
                  title="首帧动作契约失败", match="self-check",
                  evidence=[rel(agent_path, ROOT)], fact=f"动作集合={sorted(acts)} 问题={bad}",
                  check=check_cmd, result="失败", conclusion="基础动作契约不满足。")
            record("action-contract", "fail", str(bad))
        else:
            record("action-contract", "pass", "两机四字段整数与范围均合法")
    except Exception as exc:
        record("action-contract", "error", f"{type(exc).__name__}: {exc}")

    # 6) 可追溯字段（frame / phase.jets）
    try:
        p = module.Player()
        p.reset(side="red", platforms=["red_1", "red_2"])
        p.step(obs)
        decs = getattr(p, "last_decisions", [])
        evs = getattr(p, "last_events", [])
        phases = [e for e in evs if isinstance(e, dict) and e.get("event") == "phase"]
        missing = []
        if decs and any("frame" not in d for d in decs if isinstance(d, dict)):
            missing.append("decision.frame")
        if evs and any("frame" not in e for e in evs if isinstance(e, dict)):
            missing.append("event.frame")
        if phases and all("jets" not in e for e in phases):
            missing.append("phase.jets")
        if missing:
            f.add(code="PM-MISS-006", category=CAT_MISSING, severity="low",
                  title="日志缺少可追溯字段", match="self-check",
                  evidence=[rel(agent_path, ROOT)],
                  fact=f"缺少 {missing}；无法把事件/决策与帧号对齐，也无法限定阶段作用的飞机。",
                  check=check_cmd, result="字段缺失",
                  conclusion="报告只能引用仿真时间；trace 候选应补齐 frame 与 phase.jets。")
            record("trace-fields", "missing", ",".join(missing))
        else:
            record("trace-fields", "pass", "decision/event frame 与 phase.jets 均存在")
    except Exception as exc:
        record("trace-fields", "error", f"{type(exc).__name__}: {exc}")

    return checks


# ------------------------------------------------------------------ 报告


def write_outputs(exp_root: Path, out_dir: Path, f: Findings, summ: dict,
                  checks: List[dict], notes: List[str], agent: Optional[Path],
                  baseline: Optional[dict]) -> Tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    f.sort()
    payload = {
        "generated_at": now_iso(),
        "experiment": str(exp_root),
        "agent": str(agent) if agent else None,
        "baseline": baseline,
        "summary": summ,
        "contract_checks": checks,
        "notes": notes,
        "findings": [x.to_dict() for x in f.items],
    }
    jp = out_dir / "findings.json"
    jp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines: List[str] = []
    lines.append("# 逐局复盘报告")
    lines.append("")
    lines.append(f"- 生成时间：{now_iso()}")
    lines.append(f"- 实验目录：`{exp_root}`")
    if agent:
        lines.append(f"- 被检 Agent：`{agent}`")
    lines.append(f"- 发现：已确认 {len(f.grouped(CAT_CONFIRMED))}，待验证假设 {len(f.grouped(CAT_HYPOTHESIS))}，缺失证据 {len(f.grouped(CAT_MISSING))}")
    lines.append("")
    lines.append("## 汇总")
    lines.append("")
    lines.append("| 指标 | 值 |")
    lines.append("|---|---|")
    for k, label in [("planned", "计划局数"), ("actual", "实际运行局数"), ("valid", "有效局数"),
                     ("errors", "错误局数"), ("win", "胜"), ("draw", "平"), ("loss", "负"),
                     ("self_play", "自对局"), ("unknown", "结果未知")]:
        lines.append(f"| {label} | {summ.get(k)} |")
    lines.append(f"| ELO | {summ.get('elo')} |")
    if summ.get("duplicate_groups"):
        groups = ["、".join(v) for v in summ["duplicate_groups"].values()]
        lines.append(f"| 重复轨迹 | {'；'.join(groups)} |")
    lines.append("")
    if summ.get("matches"):
        lines.append("### 逐场")
        lines.append("")
        lines.append("| 对局 | 对手 | 阵营 | 结果 | 红余 | 蓝余 | 仿真时长 |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in summ["matches"]:
            lines.append(f"| {r['match']} | {r.get('opponent')} | {r.get('side')} | {r['outcome']} | "
                         f"{r.get('red_remaining')} | {r.get('blue_remaining')} | {r.get('sim_time')} |")
        lines.append("")
    if baseline:
        lines.append("## 基线核对")
        lines.append("")
        for k, v in baseline.items():
            lines.append(f"- {k}: {v}")
        lines.append("")
    if checks:
        lines.append("## 合约自检")
        lines.append("")
        lines.append("| 检查 | 状态 | 说明 |")
        lines.append("|---|---|---|")
        for c in checks:
            lines.append(f"| {c['check']} | {c['status']} | {c['detail']} |")
        lines.append("")

    def section(title: str, items: List[Finding]):
        lines.append(f"## {title}")
        lines.append("")
        if not items:
            lines.append("无。")
            lines.append("")
            return
        for x in items:
            loc = f"{x.match}"
            metas = []
            if x.side:
                metas.append(f"阵营 {x.side}")
            if x.aircraft:
                metas.append(f"飞机 {x.aircraft}")
            metas.append(f"帧 {x.frame}")
            if x.sim_time is not None:
                metas.append(f"t={x.sim_time:g}s")
            if x.phase:
                metas.append(f"phase={x.phase}")
            if x.maneuver:
                metas.append(f"maneuver={x.maneuver}")
            lines.append(f"### {x.finding_id} · {x.code} · {x.title}")
            lines.append("")
            lines.append(f"- 分类/严重度：{x.category} / {x.severity}")
            lines.append(f"- 位置：{loc}（{', '.join(metas)}）")
            if x.action:
                lines.append(f"- 最终动作：`{x.action}`")
            lines.append(f"- 证据：{'; '.join(x.evidence) if x.evidence else '无'}")
            lines.append(f"- 观察到的事实：{x.fact}")
            if x.hypothesis:
                lines.append(f"- 假设：{x.hypothesis}")
            if x.falsification:
                lines.append(f"- 可证伪条件：{x.falsification}")
            lines.append(f"- 检查命令：`{x.check}`")
            lines.append(f"- 实际结果：{x.result}")
            lines.append(f"- 结论：{x.conclusion}")
            lines.append("")

    section("已确认问题", f.grouped(CAT_CONFIRMED))
    section("待验证假设", f.grouped(CAT_HYPOTHESIS))
    section("缺失证据", f.grouped(CAT_MISSING))

    if notes:
        lines.append("## 输入说明")
        lines.append("")
        for n in notes:
            lines.append(f"- {n}")
        lines.append("")
    lines.append("## 方法与限制")
    lines.append("")
    lines.append("- 只读 `red.jsonl` / `blue.jsonl` / `result.json` / `console.log` / `mission.log`；未修改原始证据。")
    lines.append("- 帧号缺失时记为“缺失”，仿真时间 t 不当作帧号。")
    lines.append("- 本报告只写实际执行过的检查；未执行项不列为结论。")
    lines.append("- 平台 ELO、对手真实排名与平台对局结果不在本地证据内；若出现在输入说明中，均按“用户提供”处理。")
    lines.append("")

    rp = out_dir / "report.md"
    rp.write_text("\n".join(lines), encoding="utf-8")
    return jp, rp


def baseline_info(zip_path: Optional[Path] = None) -> dict:
    """记录当前仓库与基线 ZIP 的指纹。ZIP 路径不硬编码在源码中：
    优先 --baseline-zip / BVR_BASELINE_ZIP，其次仓库 dist/；不主动读取其他盘。"""
    info = {}
    try:
        import subprocess
        info["git_commit"] = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                            capture_output=True, text=True, check=False).stdout.strip()
        info["git_branch"] = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"],
                                            capture_output=True, text=True, check=False).stdout.strip()
    except Exception as exc:
        info["git_error"] = str(exc)
    src = ROOT / "releases/SkateGuard_v3_2_0"
    if src.exists():
        h = hashlib.sha256()
        for p in sorted(p for p in src.rglob("*") if p.suffix in (".py", ".json") and "__pycache__" not in p.parts):
            h.update(p.relative_to(src).as_posix().encode())
            h.update(p.read_bytes())
        info["repo_source_fingerprint"] = h.hexdigest()
    candidate = zip_path
    if candidate is None:
        env = os.environ.get("BVR_BASELINE_ZIP")
        candidate = Path(env) if env else (ROOT / "dist/SkateGuard_v3_2_0.zip")
    if candidate and Path(candidate).exists():
        info["zip_path"] = str(candidate)
        info["zip_sha256"] = sha256_bytes(Path(candidate).read_bytes())
        info["zip_note"] = "ZIP 仅只读核对；仓库不包含 dist/ 时由 --baseline-zip 或 BVR_BASELINE_ZIP 提供。"
    else:
        info["zip_note"] = "未提供基线 ZIP（--baseline-zip / BVR_BASELINE_ZIP），跳过 ZIP 指纹。"
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description="逐局复盘：证据 → 检查 → 结构化发现")
    ap.add_argument("--experiment", default=None, help="evaluate.py 生成的实验目录或单场目录")
    ap.add_argument("--agent", default=None, help="被测 Agent player.py（用于合约自检）")
    ap.add_argument("--self-check", action="store_true", help="执行 reset/重复 step/缺失观测等合约检查")
    ap.add_argument("--out", default=None, help="输出目录（默认 <experiment>/postmatch）")
    ap.add_argument("--baseline-zip", default=None,
                    help="可选：基线 ZIP 路径（只读核对指纹；默认查仓库 dist/ 或 BVR_BASELINE_ZIP）")
    args = ap.parse_args()

    if not args.experiment and not args.self_check:
        ap.error("至少提供 --experiment 或 --self-check")

    exp_root = Path(args.experiment).resolve() if args.experiment else ROOT
    out_dir = Path(args.out).resolve() if args.out else (exp_root / "postmatch" if args.experiment else ROOT / "postmatch")
    agent = Path(args.agent).resolve() if args.agent else None
    check_cmd = f"python scripts/postmatch_review.py --experiment {exp_root}"
    f = Findings()
    matches: List[Match] = []
    notes: List[str] = []

    if args.experiment:
        matches, notes = load_experiment(exp_root)
        for m in matches:
            check_match(m, f, exp_root, check_cmd)
        dupes = check_duplicates(matches, f, exp_root, check_cmd)
        summ = summary(matches, dupes, notes)
    else:
        summ = {"planned": 0, "actual": 0, "valid": 0, "errors": 0, "win": 0, "draw": 0,
                "loss": 0, "unknown": 0, "self_play": 0, "duplicate_groups": {},
                "matches": [], "elo": "不可得", "notes": notes}

    checks: List[dict] = []
    if args.self_check:
        if not agent or not agent.is_file():
            print("--self-check 需要 --agent 指向 player.py", file=sys.stderr)
            return 2
        checks = run_contract_checks(agent, f, f"python scripts/postmatch_review.py --self-check --agent {agent}")

    jp, rp = write_outputs(exp_root, out_dir, f, summ, checks, notes, agent,
                           baseline_info(Path(args.baseline_zip) if args.baseline_zip else None))
    confirmed = len(f.grouped(CAT_CONFIRMED))
    hypotheses = len(f.grouped(CAT_HYPOTHESIS))
    missing = len(f.grouped(CAT_MISSING))
    print(f"发现：已确认 {confirmed}，待验证假设 {hypotheses}，缺失证据 {missing}")
    print(f"JSON: {jp}")
    print(f"报告: {rp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
