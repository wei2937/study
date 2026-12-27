---
name: bilibili-course-inspector
description: >-
  Inspect Bilibili (bilibili.com / BV ID) Gaokao course videos, multi-part playlists,
  and UGC seasons without third-party dependencies. Extracts exact episode lists,
  durations, chapters (view_points), subtitle tracks, pinned/hot study-note comments,
  and knowledge-filtered danmaku timelines so the coach can verify exact concept/example
  coverage before assigning videos or pruning question-type episodes.
---

# Bilibili Course Inspector (B站网课全貌与时间轴深潜技能)

Use this skill whenever you need to:
- Inspect what a specific Bilibili course episode (`BV...` or `?p=N`) actually teaches minute-by-minute before assigning, pruning, or matching it with test papers / workbooks;
- Compare adjacent episodes in a playlist (`pages`) or collection (`ugc_season`) to decide whether a "题型技巧课" is must-watch, "以题带课" (watch only if stuck on exercises), or safe to skip;
- Extract student "课代表笔记 / 例题时间轴" from top comments and high-density knowledge keywords from timestamped danmaku.

## Design Principles
- **Zero C-Drive / External Dependency Bloat**: Uses native Windows PowerShell (`.NET HttpWebRequest` with automatic Deflate/GZip UTF-8 decompression) — works out-of-the-box on both laptop and desktop without Python or `yt-dlp`.
- **Cookie-Safe**: Never stores or commits user cookies. Public endpoints (`web-interface/view`, `player/v2`, `v2/reply`, `comment.bilibili.com/{cid}.xml`) run unauthenticated; if `env:BILI_SESSDATA` is set locally in session, `player/v2` also surfaces `ai-zh` AI subtitle URLs.

## Usage

Run [inspect_bili.ps1](./scripts/inspect_bili.ps1) via `run_command`:

### 1. Deep-inspect a single episode (or specific `?p=N` part)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\Gaokao2027\.agents\skills\bilibili-course-inspector\scripts\inspect_bili.ps1" -Bvid "BV14U4y1m7vd"
```
For a multi-part video (`?p=81`):
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\Gaokao2027\.agents\skills\bilibili-course-inspector\scripts\inspect_bili.ps1" -Bvid "BV147411K7xu" -Page 81
```

### 2. List episodes around a range in a playlist or UGC season
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\Gaokao2027\.agents\skills\bilibili-course-inspector\scripts\inspect_bili.ps1" -Bvid "BV1eZ4y1h7wi" -ListEpisodes -StartEp 1 -EndEp 15
```

## Interpreting Output for Gaokao Planning
1. **Check `[Chapters]` & `[Hot Comments]` first**: Many Gaokao courses have student-compiled timestamps (e.g. `14:56 / 21:50 例题汇总` or key formulas) in the top 5 comments.
2. **Read `[Knowledge Danmaku Timeline]`**: Spam (`111`, `打卡`, `doge`) is pre-filtered out; remaining entries show the exact formulas, mnemonics (e.g., `两同夹异，两大夹小`), and difficulty spikes (`计算算不出`, `整体法`) at each 5-minute bucket.
3. **Apply the 3-Tier Video Triage Rule**:
   - **主干概念/高频必考模型课（且短小精悍 ≤20m）** → 纳入必看清单；
   - **长耗时二级题型课（40m+）** → 标记为「以题带课」（先刷教辅，连卡 2 题再 1.5x 回看对应时间段）；
   - **超纲压轴/竞赛二级结论课** → 坚决跳过（对照 `D:\Gaokao2027\fujian_exam_roi.md`）。
