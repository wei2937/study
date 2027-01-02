# -*- coding: utf-8 -*-
"""
2027 福建高考 60 天夯基计划 · 双轨进度仪表盘 SVG 自动生成器
每次晚间打卡更新 SUBJECTS 数据后运行：python scripts/update_dashboard.py
即可重新生成 assets/progress_dashboard.svg（GitHub 原生高清渲染，零外链依赖）。
"""
import os

META = {
    "day": 16,
    "total_days": 60,
    "date": "2027-01-02 (周六)",
    "to_zhijian": 18,
    "to_hanjia": 27,
    "to_gaokao": 156,
}

# (名称, 目标分, 原规划%, 实际%, 状态说明, 预计追平时间)
SUBJECTS = [
    ("数学", "105–110 / 150", 54, 51, "模块1-3全清，P82剩半集；今明借100讲直扑数列！", "今明微闭环追平"),
    ("物理", "68–72 / 100",   22, 16, "第1/3/5/7集已完，周日蓄水第8集+晚自习闪回★题", "约 3 天双核追平"),
    ("化学", "赋分 78+ (卷68+)", 28, 19, "书与卷在校，周日晚自习必测C1-b纯氧还7题+周一P26", "下周双核追回"),
    ("生物", "赋分 82+ (卷75+)", 27, 18, "带回100讲！今明红笔圈清单微闭环吃下P15/P16/P19", "本周末主攻追回"),
    ("语文", "95–100 / 150",  22, 14, "🎉《劝学》3句已动笔破冰！今晚8m秒默《师说》3句", "每日8m稳步追"),
    ("英语", "85–95 / 150",   25, 24, "🏆墨墨15连胜！今晚清复习冲16连，返校开刷E1-1真题", "今晚清词即同步🏆"),
]

def esc(s: str) -> str:
    return (s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
             .replace('"', "&quot;"))

def build_svg() -> str:
    W = 920
    row_h = 84
    header_h = 112
    footer_h = 44
    H = header_h + len(SUBJECTS) * row_h + footer_h

    avg_plan = round(sum(s[2] for s in SUBJECTS) / len(SUBJECTS), 1)
    avg_actual = round(sum(s[3] for s in SUBJECTS) / len(SUBJECTS), 1)
    avg_diff = round(avg_actual - avg_plan, 1)

    bar_x = 196
    bar_w = 408

    parts = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="2027福建高考六科双轨进度仪表盘">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#162033"/>
      <stop offset="100%" stop-color="#1a253a"/>
    </linearGradient>
    <linearGradient id="planGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#818cf8"/>
    </linearGradient>
    <linearGradient id="okGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10b981"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
    <linearGradient id="warnGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f59e0b"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>
    <linearGradient id="lagGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ef4444"/>
      <stop offset="100%" stop-color="#fb7185"/>
    </linearGradient>
    <style>
      text {{ font-family: "Microsoft YaHei", "PingFang SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
      .h-title {{ font-size: 19px; font-weight: 700; fill: #f8fafc; }}
      .h-sub {{ font-size: 12px; fill: #94a3b8; }}
      .pill-txt {{ font-size: 11.5px; font-weight: 600; }}
      .subj-name {{ font-size: 15px; font-weight: 700; fill: #f1f5f9; }}
      .subj-goal {{ font-size: 11px; fill: #94a3b8; }}
      .track-lbl {{ font-size: 11px; fill: #94a3b8; font-weight: 600; }}
      .pct-plan {{ font-size: 11.5px; fill: #7dd3fc; font-weight: 700; }}
      .pct-act {{ font-size: 11.5px; fill: #f8fafc; font-weight: 700; }}
      .desc {{ font-size: 11px; fill: #cbd5e1; }}
      .eta-lbl {{ font-size: 10.5px; fill: #94a3b8; }}
      .eta-val {{ font-size: 12px; font-weight: 700; fill: #fde68a; }}
      .eta-ok {{ font-size: 12px; font-weight: 700; fill: #6ee7b7; }}
      .legend {{ font-size: 11px; fill: #94a3b8; }}
    </style>
  </defs>

  <!-- Outer Frame -->
  <rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="url(#bg)" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Header -->
  <text x="26" y="36" class="h-title">2027 福建高考 · 六科一轮主干双轨进度看板</text>
  <text x="26" y="57" class="h-sub">更新：{esc(META["date"])} · Day {META["day"]} / {META["total_days"]} · 全科均值：原规划 {avg_plan}% vs 实际 {avg_actual}%（总偏差 {avg_diff:+.1f}%）</text>

  <!-- Top Right Countdown Pills -->
  <rect x="572" y="18" width="102" height="28" rx="14" fill="#1e293b" stroke="#334155"/>
  <text x="623" y="36" text-anchor="middle" class="pill-txt" fill="#fca5a5">质检 {META["to_zhijian"]} 天</text>

  <rect x="684" y="18" width="102" height="28" rx="14" fill="#1e293b" stroke="#334155"/>
  <text x="735" y="36" text-anchor="middle" class="pill-txt" fill="#93c5fd">寒假 {META["to_hanjia"]} 天</text>

  <rect x="796" y="18" width="102" height="28" rx="14" fill="#1e293b" stroke="#334155"/>
  <text x="847" y="36" text-anchor="middle" class="pill-txt" fill="#86efac">高考 {META["to_gaokao"]} 天</text>

  <!-- Legend Bar -->
  <rect x="26" y="72" width="868" height="28" rx="8" fill="#0f172a" stroke="#1e293b"/>
  <rect x="42" y="82" width="18" height="8" rx="4" fill="url(#planGrad)"/>
  <text x="66" y="90" class="legend">上轨：原规划应达进度</text>

  <rect x="206" y="82" width="18" height="8" rx="4" fill="url(#okGrad)"/>
  <text x="230" y="90" class="legend">下轨(绿)：同步/超前</text>

  <rect x="358" y="82" width="18" height="8" rx="4" fill="url(#warnGrad)"/>
  <text x="382" y="90" class="legend">下轨(橙)：微落后 (≤5%)</text>

  <rect x="530" y="82" width="18" height="8" rx="4" fill="url(#lagGrad)"/>
  <text x="554" y="90" class="legend">下轨(红)：明显落后 (&gt;5% 需优先追赶)</text>

  <line x1="782" y1="79" x2="782" y2="93" stroke="#38bdf8" stroke-width="2" stroke-dasharray="2,2"/>
  <text x="790" y="90" class="legend">规划基准线</text>
''')

    for idx, (name, goal, plan, actual, desc, eta) in enumerate(SUBJECTS):
        y = header_h + idx * row_h
        diff = actual - plan
        if diff >= 0:
            act_grad = "url(#okGrad)"
            badge_bg = "#064e3b"
            badge_stroke = "#10b981"
            badge_fill = "#6ee7b7"
            badge_txt = f"同步 +{diff}%" if diff > 0 else "同步 ±0%"
            eta_cls = "eta-ok"
        elif diff >= -5:
            act_grad = "url(#warnGrad)"
            badge_bg = "#451a03"
            badge_stroke = "#f59e0b"
            badge_fill = "#fcd34d"
            badge_txt = f"落后 {diff}%"
            eta_cls = "eta-val"
        else:
            act_grad = "url(#lagGrad)"
            badge_bg = "#450a0a"
            badge_stroke = "#ef4444"
            badge_fill = "#fca5a5"
            badge_txt = f"落后 {diff}%"
            eta_cls = "eta-val"

        plan_px = max(6, round(bar_w * plan / 100))
        act_px = max(6, round(bar_w * actual / 100))
        marker_x = bar_x + plan_px

        parts.append(f'''
  <!-- Row {idx + 1}: {esc(name)} -->
  <rect x="26" y="{y}" width="868" height="74" rx="11" fill="url(#cardBg)" stroke="#24324a" stroke-width="1"/>

  <!-- Left Subject Info -->
  <text x="42" y="{y + 28}" class="subj-name">{esc(name)}</text>
  <text x="42" y="{y + 48}" class="subj-goal">目标：{esc(goal)}</text>

  <!-- Track Labels -->
  <text x="156" y="{y + 24}" class="track-lbl">原规划</text>
  <text x="156" y="{y + 44}" class="track-lbl">实际做</text>

  <!-- Track 1: Planned -->
  <rect x="{bar_x}" y="{y + 15}" width="{bar_w}" height="10" rx="5" fill="#0f172a"/>
  <rect x="{bar_x}" y="{y + 15}" width="{plan_px}" height="10" rx="5" fill="url(#planGrad)" opacity="0.88"/>
  <text x="{bar_x + bar_w + 10}" y="{y + 24}" class="pct-plan">{plan}%</text>

  <!-- Track 2: Actual -->
  <rect x="{bar_x}" y="{y + 35}" width="{bar_w}" height="12" rx="6" fill="#0f172a"/>
  <rect x="{bar_x}" y="{y + 35}" width="{act_px}" height="12" rx="6" fill="{act_grad}"/>
  <text x="{bar_x + bar_w + 10}" y="{y + 45}" class="pct-act">{actual}%</text>

  <!-- Vertical Baseline Marker showing exact gap -->
  <line x1="{marker_x}" y1="{y + 13}" x2="{marker_x}" y2="{y + 50}" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="2.5,2" opacity="0.85"/>

  <!-- Bottom Status Note -->
  <text x="156" y="{y + 64}" class="desc">{esc(desc)}</text>

  <!-- Right Column: Diff Badge & Catch-up ETA -->
  <rect x="656" y="{y + 13}" width="86" height="24" rx="12" fill="{badge_bg}" stroke="{badge_stroke}" stroke-width="1"/>
  <text x="699" y="{y + 29}" text-anchor="middle" class="pill-txt" fill="{badge_fill}">{esc(badge_txt)}</text>

  <text x="756" y="{y + 23}" class="eta-lbl">预计追平</text>
  <text x="756" y="{y + 42}" class="{eta_cls}">{esc(eta)}</text>
''')

    fy = header_h + len(SUBJECTS) * row_h + 26
    parts.append(f'''
  <!-- Footer -->
  <text x="26" y="{fy}" class="h-sub">2027 福建新高考（物理类）一轮进度追踪 · 目标 520–535</text>
</svg>
''')
    return "".join(parts)

if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "assets")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "progress_dashboard.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(build_svg())
    print("Generated:", out_path)
