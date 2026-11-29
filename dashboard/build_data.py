#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从平台全量对局行生成仪表盘数据 data.js。

输入: dashboard/raw_matches.json（platform_sync 缓存的 /api/matches/ 全量行）
输出: dashboard/data.js（window.BVR_DATA = {...}）
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAM_ORDER = ["第一组", "第二组", "第三组", "第四组", "第五组", "第六组", "第七组", "其他", "官方"]


def outcome_of(row: dict, player: str) -> str:
    if row.get("red_player_name") == player and row.get("blue_player_name") == player:
        return "self"
    side = "red" if row.get("red_player_name") == player else "blue"
    if row.get("result") == "draw":
        return "draw"
    return "win" if row.get("result") == f"{side}_win" else "loss"


def main() -> int:
    rows = json.loads((ROOT / "raw_matches.json").read_text(encoding="utf-8"))
    print(f"raw rows: {len(rows)}")

    # 行字段: id created_at red/blue_player_name red/blue_team_name result
    # red/blue_remaining red/blue_elo_before red/blue_elo_after evaluation_id outcome
    players: dict[str, dict] = {}
    team_of: dict[str, str] = {}

    def get_player(name: str, team: str) -> dict:
        p = players.setdefault(name, {
            "name": name, "team": team or "其他",
            "matches": 0, "win": 0, "draw": 0, "loss": 0, "self": 0,
            "elo_delta": 0.0, "latest_elo": None, "first_elo": None,
            "latest_time": "", "trend": [],  # [t_ms, elo_after]
        })
        if team:
            team_of[name] = team
        return p

    for row in rows:
        for side in ("red", "blue"):
            name = row.get(f"{side}_player_name")
            if not name:
                continue
            team = row.get(f"{side}_team_name") or "其他"
            p = get_player(name, team)
            p["matches"] += 1
            o = outcome_of(row, name)
            if o == "self":
                p["self"] += 1
            else:
                p[o] += 1
                before = row.get(f"{side}_elo_before")
                after = row.get(f"{side}_elo_after")
                if isinstance(before, (int, float)) and isinstance(after, (int, float)):
                    p["elo_delta"] += after - before
                    if p["latest_elo"] is None or p["latest_time"] <= (row.get("created_at") or ""):
                        p["latest_elo"] = after
                        p["latest_time"] = row.get("created_at") or ""
                    if p["first_elo"] is None or p["first_elo"] == 1500.0:
                        p["first_elo"] = before if p["first_elo"] in (None, 1500.0) and before != 1500.0 else p["first_elo"]
                    p["trend"].append([row.get("created_at") or "", after])

    # trend: sort by time, keep elo_after
    for p in players.values():
        p["trend"].sort(key=lambda x: x[0])
        p["trend"] = [x[1] for x in p["trend"]]
        p["external"] = p["win"] + p["draw"] + p["loss"]
        p["winrate"] = round(100 * p["win"] / p["external"], 1) if p["external"] else None
        p["elo_delta"] = round(p["elo_delta"], 2)

    # 队伍聚合
    teams: dict[str, dict] = {}
    for name, p in players.items():
        t = team_of.get(name, p["team"])
        g = teams.setdefault(t, {"team": t, "players": 0, "matches": 0, "win": 0, "draw": 0,
                                 "loss": 0, "elo_delta": 0.0, "latest_elo": None, "top_player": None})
        g["players"] += 1
        g["matches"] += p["external"]
        g["win"] += p["win"]
        g["draw"] += p["draw"]
        g["loss"] += p["loss"]
        g["elo_delta"] += p["elo_delta"]
        if p["latest_elo"] is not None and (g["latest_elo"] is None or p["latest_elo"] > g["latest_elo"]):
            g["latest_elo"] = p["latest_elo"]
            g["top_player"] = name
    for g in teams.values():
        ext = g["win"] + g["draw"] + g["loss"]
        g["winrate"] = round(100 * g["win"] / ext, 1) if ext else None
        g["elo_delta"] = round(g["elo_delta"], 2)

    # 排行榜: 按最新 ELO 排序, 取外战>=5 的玩家
    ranked = sorted(
        (p for p in players.values() if p["external"] >= 5 and p["latest_elo"] is not None),
        key=lambda p: p["latest_elo"], reverse=True)
    leaderboard = [{
        "rank": i + 1, "name": p["name"], "team": p["team"], "elo": p["latest_elo"],
        "matches": p["external"], "win": p["win"], "draw": p["draw"], "loss": p["loss"],
        "winrate": p["winrate"], "delta": p["elo_delta"], "first_elo": p["first_elo"],
    } for i, p in enumerate(ranked)]

    # 第二组
    our_team = "第二组"
    our_players = sorted(
        (p for p in players.values() if team_of.get(p["name"]) == our_team),
        key=lambda p: (p["latest_elo"] if p["latest_elo"] is not None else 0), reverse=True)
    our = {
        "players": [{
            "name": p["name"], "matches": p["external"], "win": p["win"], "draw": p["draw"],
            "loss": p["loss"], "winrate": p["winrate"], "latest_elo": p["latest_elo"],
            "first_elo": p["first_elo"], "delta": p["elo_delta"],
            "trend": p["trend"], "trend_times": [], "latest_time": p["latest_time"],
        } for p in our_players],
    }
    # 每名玩家的趋势时间轴(用其所有行的时间; 聚合后与排名数据共享时间线)
    # 简化: 记录每名玩家各场时间 -> trend_times
    player_times: dict[str, list] = defaultdict(list)
    for row in rows:
        for side in ("red", "blue"):
            name = row.get(f"{side}_player_name")
            if name and team_of.get(name) == our_team and row.get("created_at"):
                player_times[name].append(row.get("created_at"))
    for p in our["players"]:
        p["trend_times"] = sorted(player_times.get(p["name"], []))[: len(p["trend"])]

    # 第二组 vs 对手队伍: 每名我方玩家 × 对手队伍战绩
    h2h: dict[str, dict[str, dict]] = defaultdict(lambda: defaultdict(lambda: {"w": 0, "d": 0, "l": 0}))
    for row in rows:
        for side in ("red", "blue"):
            name = row.get(f"{side}_player_name")
            if not name or team_of.get(name) != our_team:
                continue
            oside = "blue" if side == "red" else "red"
            opp_team = row.get(f"{oside}_team_name") or "其他"
            opp_name = row.get(f"{oside}_player_name")
            if opp_name and team_of.get(opp_name) == our_team:
                continue  # 队内自战不计入对外
            o = outcome_of(row, name)
            if o == "self":
                continue
            h2h[name][opp_team][{"win": "w", "draw": "d", "loss": "l"}[o]] += 1
    h2h_out = {}
    for name, opps in h2h.items():
        h2h_out[name] = {}
        for t in sorted(opps, key=lambda x: (TEAM_ORDER.index(x) if x in TEAM_ORDER else 99, x)):
            v = opps[t]
            n = v["w"] + v["d"] + v["l"]
            h2h_out[name][t] = {"w": v["w"], "d": v["d"], "l": v["l"], "n": n,
                                "wr": round(100 * v["w"] / n, 1) if n else None}
    # 对手队伍顺序(出现过且按 TEAM_ORDER)
    all_opp_teams = set()
    for v in h2h.values():
        all_opp_teams.update(v.keys())
    opp_order = sorted(all_opp_teams, key=lambda x: (TEAM_ORDER.index(x) if x in TEAM_ORDER else 99, x))

    # 队伍榜
    team_board = sorted(
        (g for g in teams.values() if g["win"] + g["draw"] + g["loss"] >= 5),
        key=lambda g: g["latest_elo"] if g["latest_elo"] is not None else 0, reverse=True)
    team_board_out = [{
        "team": g["team"], "top_player": g["top_player"], "top_elo": g["latest_elo"],
        "players": g["players"], "matches": g["win"] + g["draw"] + g["loss"],
        "win": g["win"], "draw": g["draw"], "loss": g["loss"],
        "winrate": g["winrate"], "delta": g["elo_delta"],
    } for g in team_board]

    # 总场次与最新时间
    latest_time = max((row.get("created_at") or "") for row in rows)
    data = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "https://race.we-taos.com /api/matches/ (只读)",
        "latest_match_time": latest_time,
        "total_matches": len(rows),
        "leaderboard": leaderboard,
        "team_board": team_board_out,
        "our_team": our_team,
        "our": our,
        "h2h": h2h_out,
        "opp_teams": opp_order,
        "team_order": TEAM_ORDER,
    }
    out = ROOT / "data.js"
    out.write_text("window.BVR_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                   encoding="utf-8")
    print(f"players {len(players)}, teams {len(teams)}, leaderboard {len(leaderboard)},"
          f" our players {len(our['players'])}")
    print(f"data.js {out.stat().st_size} bytes")
    print("top10:")
    for x in leaderboard[:10]:
        print(f"  {x['rank']:2d}. {x['name']:24s} {x['team']} elo={x['elo']} "
              f"{x['win']}W{x['draw']}D{x['loss']}L wr={x['winrate']}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
