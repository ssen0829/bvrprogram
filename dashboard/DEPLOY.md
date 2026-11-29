# BVR ELO 战报 — Cloudflare 部署

纯静态页面，两个文件：

- `index.html`（页面 + 样式 + 图表逻辑，Chart.js 走 cdnjs 固定版本 4.5.1）
- `data.js`（平台对局聚合数据，由 `build_data.py` 生成）

## 部署方式 A：网页拖拽（最简单）

1. 打开 https://dash.cloudflare.com → 左侧「Workers 和 Pages」→「创建」→「Pages」。
2. 选「直接上传」，项目名随意（如 `bvr-elo`）。
3. 把本目录（`dashboard/`）拖进上传区，或选中 `index.html` 和 `data.js` 两个文件上传。
4. 点「部署」，完成后得到 `https://bvr-elo.pages.dev`。

## 部署方式 B：CLI（方便反复更新）

```powershell
npm install -g wrangler
wrangler login
cd E:\bvrprogram-ds\dashboard
wrangler pages deploy . --project-name bvr-elo
```

## 更新数据

1. 保证平台登录有效（过期时运行 `python scripts/platform_sync/platform_sync.py login` 重新登录）。
2. 拉全量对局行：

```powershell
& D:\python312d\python.exe -c "import sys; sys.path.insert(0,'scripts/platform_sync'); import platform_sync as ps, json; c=ps.Client(ps.load_config(), headless=True); c.start(); ps.ensure_auth(c); rows=list(ps.iter_matches(c, ps.load_config())); open('dashboard/raw_matches.json','w',encoding='utf-8').write(json.dumps(rows, ensure_ascii=False)); c.close()"
```

3. 重新生成数据并部署：

```powershell
& ./bvr-mission-20261126/.venv/Scripts/python.exe dashboard/build_data.py
wrangler pages deploy dashboard --project-name bvr-elo
```

数据不经过任何后端；页面不发起平台请求，凭据与浏览器会话不在其中。
