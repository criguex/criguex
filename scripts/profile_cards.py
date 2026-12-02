#!/usr/bin/env python3
"""Tarjetas animadas del perfil de criguex (WAR Paradigm), en SVG vectorial.

Genera assets/cards/<tarjeta>-<ancho>-<tema>.svg para cuatro tarjetas (overview, activity,
focus, oss), dos anchos (wide 1000 px, compact 480 px para celular) y dos temas (dark, light).
Solo stdlib. Token: GITHUB_TOKEN o `gh auth token`. Datos editables en data/focus.json.
"""
import json, os, subprocess, urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

USER = os.environ.get("REPORT_USER", "criguex")
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "cards"
FOCUS_DATA = ROOT / "data" / "focus.json"

SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#071B2B", panel="#0D2638", hi="#FFFFFF", hi_op=".045", line="#214456", text="#F4F7F5",
                 muted="#8FA6B0", soft="#ABC0C8", accent="#55DFBD", accent2="#5FD4E6", warn="#FB8176",
                 gold="#F2C46D", grid=".055", chip="#163A50", on_accent="#071B2B",
                 langs=["#55DFBD", "#5FD4E6", "#F2C46D", "#FB8176", "#ABC0C8", "#3E6E86"]),
    "light": dict(bg="#F4F7F5", panel="#FFFFFF", hi="#55DFBD", hi_op=".05", line="#D5E1E4", text="#071B2B",
                  muted="#5B7280", soft="#3E5563", accent="#0E9F7E", accent2="#0B85A3", warn="#D9544A",
                  gold="#B7841F", grid=".07", chip="#E6F2EF", on_accent="#FFFFFF",
                  langs=["#0E9F7E", "#0B85A3", "#B7841F", "#D9544A", "#7C93A0", "#214456"]),
}
WIDTHS = {"wide": 1000, "compact": 480}
LANGS = ("en", "es")
MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
TEXT = {
    "en": {
        "overview": "WAR PARADIGM · OVERVIEW", "activity": "WAR PARADIGM · ACTIVITY", "focus": "WAR PARADIGM · FOCUS",
        "oss": "WAR PARADIGM · OPEN SOURCE", "synced": "synced {d}", "synced_gh": "synced {d} · GitHub Actions",
        "contrib": "contributions · 12m", "contrib_sub": "every push, PR and review",
        "commits": "commits · 12m", "commits_sub": "public and private",
        "prs": "pull requests · 12m", "prs_sub": "opened", "repos": "public repos", "stars": "{n} stars",
        "streak": "current streak", "streak_sub": "best {n} days", "peak": "weekly peak",
        "peak_sub": "contributions, last 26 weeks", "since": "on GitHub since",
        "since_sub": "{y} years, {m} months · respect the elders",
        "gate": "activity gate · last push {d}", "gate_tail": " · test the tester, not just the code",
        "never": "never", "runs": "runs per week", "peak_n": "peak {n}", "ago": "26 weeks ago",
        "this_week": "this week", "langs": "languages · code in public repos", "other": "Other",
        "lane_test": "testing · what I automate", "lane_sci": "science · what I verify",
        "lane_learn": "learning · what I study", "weeks": "{d}/{t} weeks submitted · {m} merged",
        "next": "NEXT",
        "a_overview": "GitHub overview for {u}: on GitHub since {s}, {c} contributions in the last 12 months",
        "a_activity": "Weekly contributions for the last 26 weeks and languages in public repos of {u}",
        "a_focus": "Focus map for {u}: testing topics, science projects and courses",
        "a_oss": "Free and open-source work by {u}, with the license of each repository",
        "open": "open repo →", "a_item": "{r}: {l}. License {lic}. Opens the repository.",
    },
    "es": {
        "overview": "WAR PARADIGM · RESUMEN", "activity": "WAR PARADIGM · ACTIVIDAD", "focus": "WAR PARADIGM · FOCO",
        "oss": "WAR PARADIGM · CÓDIGO ABIERTO", "synced": "actualizado {d}",
        "synced_gh": "actualizado {d} · GitHub Actions",
        "contrib": "contribuciones · 12m", "contrib_sub": "cada push, PR y revisión",
        "commits": "commits · 12m", "commits_sub": "públicos y privados",
        "prs": "pull requests · 12m", "prs_sub": "abiertos", "repos": "repos públicos", "stars": "{n} estrellas",
        "streak": "racha actual", "streak_sub": "mejor: {n} días", "peak": "pico semanal",
        "peak_sub": "últimas 26 semanas", "since": "en GitHub desde",
        "since_sub": "{y} años y {m} meses · respeten a los viejos",
        "gate": "puerta de actividad · último push {d}", "gate_tail": " · prueba al que prueba, no solo el código",
        "never": "nunca", "runs": "corridas por semana", "peak_n": "pico {n}", "ago": "hace 26 semanas",
        "this_week": "esta semana", "langs": "lenguajes · código en repos públicos", "other": "Otros",
        "lane_test": "pruebas · lo que automatizo", "lane_sci": "ciencia · lo que verifico",
        "lane_learn": "aprendizaje · lo que estudio", "weeks": "{d}/{t} semanas entregadas · {m} aceptadas",
        "next": "PRÓXIMO",
        "a_overview": "Resumen de GitHub de {u}: en GitHub desde {s}, {c} contribuciones en los últimos 12 meses",
        "a_activity": "Contribuciones por semana de las últimas 26 semanas y lenguajes en los repos públicos de {u}",
        "a_focus": "Mapa de foco de {u}: temas de pruebas, proyectos científicos y cursos",
        "a_oss": "Trabajo gratis y de código abierto de {u}, con la licencia de cada repositorio",
        "open": "abrir repo →", "a_item": "{r}: {l}. Licencia {lic}. Abre el repositorio.",
    },
}


def mon(d, lang, day=False):
    """Fecha corta: 'Apr 2020' / 'abr 2020', o 'Dec 05' / '05 dic' con día."""
    if lang == "es":
        return f"{d.day:02d} {MONTHS_ES[d.month - 1]}" if day else f"{MONTHS_ES[d.month - 1]} {d.year}"
    return f"{d:%b %d}" if day else f"{d:%b %Y}"


def loc(item, key, lang):
    return item.get(f"{key}_{lang}", item[key])
MARKUP = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "TeX"}
TESTING_TOPICS = {"qa-automation", "test-automation", "playwright", "mutation-testing", "llm-evaluation",
                  "api-testing", "contract-testing", "e2e-testing", "sdet", "accessibility", "flaky-tests",
                  "test-impact-analysis", "ai-testing", "semantic-testing", "page-object-model", "bdd",
                  "karate", "selenium", "cucumber", "promptfoo", "deepeval", "software-testing"}

STYLE = """
.r{opacity:0;animation:rise .7s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.bar{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes grow{to{transform:scaleY(1)}}
.fill{transform-box:fill-box;transform-origin:0 50%;transform:scaleX(0);animation:fillx 1.2s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes fillx{to{transform:scaleX(1)}}
.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.caret{animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.num{font-variant-numeric:tabular-nums}
@media (prefers-reduced-motion:reduce){.r,.bar,.fill{animation:none;opacity:1;transform:none}.pulse,.caret{animation:none}}
"""


# ---------------------------------------------------------------- datos

def token():
    t = os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def graphql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]


USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        name
        pushedAt
        stargazerCount
        licenseInfo { spdxId }
        repositoryTopics(first: 20) { nodes { topic { name } } }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}"""


def course_progress(spec):
    """Semanas entregadas = PRs de USER cuyo título empieza con el prefijo, en el repo del curso."""
    q = f'repo:{spec["repo"]} author:{USER} is:pr in:title "{spec["title_prefix"]}"'
    data = graphql("""query($q: String!) { search(query: $q, type: ISSUE, first: 50) {
        nodes { ... on PullRequest { title state } } } }""", {"q": q})
    prs = [n for n in data["search"]["nodes"] if n and n["title"].startswith(spec["title_prefix"])]
    weeks = {n["title"][len(spec["title_prefix"]):].split()[0] for n in prs}
    return len(weeks), sum(1 for n in prs if n["state"] == "MERGED")


def collect():
    u = graphql(USER_QUERY, {"login": USER})["user"]
    cc = u["contributionsCollection"]
    weeks_raw = cc["contributionCalendar"]["weeks"]
    counts = {date.fromisoformat(d["date"]): d["contributionCount"] for w in weeks_raw for d in w["contributionDays"]}
    today = datetime.now(timezone.utc).date()

    day = today if counts.get(today, 0) else today - timedelta(days=1)
    streak = 0
    while counts.get(day, 0) > 0:
        streak += 1
        day -= timedelta(days=1)
    longest = run = 0
    for d in sorted(counts):
        run = run + 1 if counts[d] else 0
        longest = max(longest, run)

    repos = u["repositories"]["nodes"]
    sizes, topics = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] not in MARKUP:
                sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
        for n in r["repositoryTopics"]["nodes"]:
            if n["topic"]["name"] in TESTING_TOPICS:
                topics[n["topic"]["name"]] = topics.get(n["topic"]["name"], 0) + 1
    total = sum(sizes.values()) or 1
    langs = [(n, s / total) for n, s in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]]
    rest = 1 - sum(p for _, p in langs)
    if rest > 0.005:
        langs.append(("Other", rest))

    focus = json.loads(FOCUS_DATA.read_text())
    for c in focus["learning"]:
        if "progress" in c:
            c["done_weeks"], c["merged"] = course_progress(c["progress"])

    since = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")).date()
    months = (today.year - since.year) * 12 + today.month - since.month - (today.day < since.day)
    return {
        "today": today, "since": since, "age_y": months // 12, "age_m": months % 12,
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "streak": streak, "longest": longest,
        "weeks": [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks_raw][-26:],
        "last_active": max((d for d, c in counts.items() if c), default=None),
        "langs": langs,
        "topics": sorted(topics.items(), key=lambda kv: (-kv[1], kv[0]))[:10],
        "repo_by_name": {r["name"]: r for r in repos},
        "focus": focus,
    }


# ---------------------------------------------------------------- dibujo

class Card:
    def __init__(self, width, theme, label, lang="en"):
        self.W, self.th, self.label, self.o, self.delay = width, THEMES[theme], label, [], 0
        self.lang, self.T = lang, TEXT[lang]
        self.pad = 36 if width >= 700 else 20

    def step(self, ms=70):
        self.delay += ms
        return self.delay

    def text(self, x, y, s, size, color, family=SANS, weight=400, anchor="start", spacing=None, cls="", op=None):
        c = self.th[color] if color in self.th else color
        extra = f' letter-spacing="{spacing}"' if spacing is not None else ""
        extra += f' class="{cls}"' if cls else ""
        extra += f' opacity="{op}"' if op else ""
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
                      f'font-weight="{weight}" fill="{c}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>')

    def panel(self, x, y, w, h, r=16):
        th = self.th
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{th["panel"]}" '
                      f'stroke="{th["line"]}" stroke-opacity=".9"/>')
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="url(#hl)"/>')

    def group(self, delay=None):
        d = self.step() if delay is None else delay
        self.o.append(f'<g class="r" style="animation-delay:{d}ms">')

    def end(self):
        self.o.append("</g>")

    def header(self, eyebrow, command, synced):
        p, th = self.pad, self.th
        self.group(0)
        self.text(p, 44, eyebrow, 12, "muted", MONO, 500, spacing=3)
        if self.W >= 700:
            self.text(self.W - p, 44, synced, 12, "muted", MONO, anchor="end")
        self.text(p, 74, f"$ {command}", 17 if self.W >= 700 else 15, "accent", MONO, 500)
        cx = p + (0.602 * (17 if self.W >= 700 else 15)) * (len(command) + 2) + 10
        self.o.append(f'<rect x="{cx:.1f}" y="{60 if self.W >= 700 else 62}" width="9" height="17" rx="1.5" '
                      f'fill="{th["accent"]}" class="caret"/>')
        self.end()
        return 96

    def svg(self, height):
        th = self.th
        head = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{height}" '
                f'viewBox="0 0 {self.W} {height}" role="img" aria-label="{escape(self.label)}">',
                f"<style>{STYLE}</style>",
                "<defs>",
                f'<pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" '
                f'fill="none" stroke="{th["accent"]}" stroke-opacity="{th["grid"]}"/></pattern>',
                f'<linearGradient id="hl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{th["hi"]}" '
                f'stop-opacity="{th["hi_op"]}"/><stop offset=".6" stop-color="{th["hi"]}" stop-opacity="0"/></linearGradient>',
                "</defs>",
                f'<rect width="{self.W}" height="{height}" rx="22" fill="{th["bg"]}"/>',
                f'<rect width="{self.W}" height="{height}" rx="22" fill="url(#g)"/>',
                f'<rect x=".5" y=".5" width="{self.W - 1}" height="{height - 1}" rx="21.5" fill="none" '
                f'stroke="{th["line"]}" stroke-opacity=".7"/>']
        return "\n".join(head + self.o + ["</svg>"]) + "\n"


def stat(c, x, y, w, h, label, value, sub, big=False):
    c.group()
    c.panel(x, y, w, h)
    c.text(x + 18, y + 28, label, 12, "muted", MONO, 500)
    c.text(x + 18, y + (h * 0.6 if big else 70), value, 46 if big else 32, "text", SANS, 700, cls="num",
           spacing=-1 if big else -0.5)
    c.text(x + 18, y + h - 16, sub, 12, "soft", SANS, 500)
    c.end()


def overview(m, width, theme, lang):
    T = TEXT[lang]
    c = Card(width, theme, T["a_overview"].format(u=USER, s=mon(m["since"], lang), c=m["contributions"]), lang)
    p, W, wide = c.pad, width, width >= 700
    y = c.header(T["overview"], f"war report --user {USER}", T["synced_gh"].format(d=m["today"]))
    stats = [(T["contrib"], f"{m['contributions']:,}", T["contrib_sub"]),
             (T["commits"], f"{m['commits']:,}", T["commits_sub"]),
             (T["prs"], f"{m['prs']}", T["prs_sub"]),
             (T["repos"], f"{m['repos']}", T["stars"].format(n=m["stars"])),
             (T["streak"], f"{m['streak']}d", T["streak_sub"].format(n=m["longest"])),
             (T["peak"], f"{max(m['weeks'])}", T["peak_sub"])]
    hero = (T["since"], mon(m["since"], lang), T["since_sub"].format(y=m["age_y"], m=m["age_m"]))
    gap = 12
    if wide:
        hw, hh = 300, 2 * 104 + gap
        stat(c, p, y, hw, hh, *hero, big=True)
        cw = (W - 2 * p - hw - gap - 2 * gap) / 3
        for i, s in enumerate(stats):
            stat(c, p + hw + gap + (i % 3) * (cw + gap), y + (i // 3) * (104 + gap), cw, 104, *s)
        y += hh + 18
    else:
        stat(c, p, y, W - 2 * p, 150, *hero, big=True)
        y += 150 + gap
        cw = (W - 2 * p - gap) / 2
        for i, s in enumerate(stats):
            stat(c, p + (i % 2) * (cw + gap), y + (i // 2) * (104 + gap), cw, 104, *s)
        y += 3 * (104 + gap) + 6

    recent = m["last_active"] and (m["today"] - m["last_active"]).days <= 7
    color, word = ("accent", "PASS") if recent else ("warn", "WARN")
    last = mon(m["last_active"], lang, day=True) if m["last_active"] else T["never"]
    c.group()
    c.panel(p, y, W - 2 * p, 44, 12)
    c.o.append(f'<rect x="{p + 12}" y="{y + 12}" width="60" height="20" rx="6" fill="{c.th[color]}"/>')
    c.text(p + 42, y + 27, word, 12, "on_accent", MONO, 700, "middle")
    c.o.append(f'<circle cx="{p + 90}" cy="{y + 22}" r="4" fill="{c.th[color]}" class="pulse"/>')
    msg = T["gate"].format(d=last) + (T["gate_tail"] if wide else "")
    c.text(p + 104, y + 27, msg, 13, "soft", MONO)
    c.end()
    return c.svg(int(y + 44 + p * 0.8))


def activity(m, width, theme, lang):
    T = TEXT[lang]
    c = Card(width, theme, T["a_activity"].format(u=USER), lang)
    p, W, wide = c.pad, width, width >= 700
    y = c.header(T["activity"], "war activity --weeks 26", T["synced"].format(d=m["today"]))
    gap = 12
    pw = (W - 2 * p - gap) / 2 if wide else W - 2 * p
    ph = 170

    # barras semanales
    c.group()
    c.panel(p, y, pw, ph)
    c.text(p + 18, y + 28, T["runs"], 12, "muted", MONO, 500)
    peak = max(m["weeks"]) or 1
    c.text(p + pw - 18, y + 28, T["peak_n"].format(n=peak), 12, "soft", MONO, anchor="end")
    n, bx, bh = len(m["weeks"]), p + 18, ph - 70
    bw = (pw - 36) / n
    for i, v in enumerate(m["weeks"]):
        h = 3 if v == 0 else max(6, bh * v / peak)
        col = c.th["line"] if v == 0 else c.th["accent"]
        c.o.append(f'<rect x="{bx + i * bw:.1f}" y="{y + ph - 22 - h:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" '
                   f'rx="2.5" fill="{col}" class="bar" style="animation-delay:{300 + i * 25}ms"/>')
    c.text(p + 18, y + ph - 6, T["ago"], 10, "muted", MONO)
    c.text(p + pw - 18, y + ph - 6, T["this_week"], 10, "muted", MONO, anchor="end")
    c.end()

    # lenguajes
    lx, ly = (p + pw + gap, y) if wide else (p, y + ph + gap)
    c.group()
    c.panel(lx, ly, pw, ph)
    c.text(lx + 18, ly + 28, T["langs"], 12, "muted", MONO, 500)
    bx, bw_total = lx + 18, pw - 36
    c.o.append(f'<g class="fill" style="animation-delay:500ms">')
    for i, (name, share) in enumerate(m["langs"]):
        w = bw_total * share
        c.o.append(f'<rect x="{bx:.1f}" y="{ly + 46}" width="{max(w - 3, 2):.1f}" height="14" rx="4" '
                   f'fill="{c.th["langs"][i % 6]}"/>')
        bx += w
    c.o.append("</g>")
    for i, (name, share) in enumerate(m["langs"]):
        col, row = i % 2, i // 2
        x, yy = lx + 18 + col * (pw - 36) / 2, ly + 92 + row * 24
        c.o.append(f'<rect x="{x:.1f}" y="{yy - 10}" width="10" height="10" rx="3" fill="{c.th["langs"][i % 6]}"/>')
        c.text(x + 18, yy, T["other"] if name == "Other" else name, 13, "text", SANS, 500)
        c.text(x + (pw - 36) / 2 - 14, yy, f"{share * 100:.0f}%", 13, "soft", MONO, anchor="end", cls="num")
    c.end()
    y = (y + ph) if wide else (ly + ph)
    return c.svg(int(y + p * 0.9))


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


def focus(m, width, theme, lang):
    T = TEXT[lang]
    c = Card(width, theme, T["a_focus"].format(u=USER), lang)
    p, W, wide = c.pad, width, width >= 700
    y = c.header(T["focus"], f"war focus --user {USER}", T["synced"].format(d=m["today"]))
    gap = 12
    cw = (W - 2 * p - 2 * gap) / 3 if wide else W - 2 * p
    data, repos = m["focus"], m["repo_by_name"]

    def lane_testing(x, y0):
        yy, cx = y0 + 64, x + 18
        for name, n in m["topics"]:
            label = f"{name}  ×{n}"
            w = 7.0 * len(label) + 22
            if cx + w > x + cw - 14:
                cx, yy = x + 18, yy + 30
            c.o.append(f'<rect x="{cx:.1f}" y="{yy - 15}" width="{w:.1f}" height="22" rx="11" fill="{c.th["chip"]}"/>')
            c.text(cx + w / 2, yy, label, 12, "text", MONO, 500, "middle")
            cx += w + 7
        return yy + 22 - y0

    def lane_science(x, y0):
        yy = y0 + 54
        for item in data["science"]:
            r = repos.get(item["repo"])
            if not r:
                continue
            c.text(x + 18, yy, item["repo"], 14, "accent", MONO, 600)
            pushed = datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00"))
            c.text(x + cw - 18, yy, mon(pushed.date(), lang, day=True), 11, "muted", MONO, anchor="end")
            lines = wrap(loc(item, "label", lang), int((cw - 36) / 6.6))
            for i, line in enumerate(lines):
                c.text(x + 18, yy + 19 + i * 17, line, 13, "soft", SANS)
            yy += 19 + 17 * len(lines) + 16
        return yy - y0 - 10

    def lane_learning(x, y0):
        yy = y0 + 54
        for item in data["learning"]:
            c.text(x + 18, yy, item["name"], 14, "text", SANS, 650)
            c.text(x + 18, yy + 18, item["org"], 12, "soft", SANS)
            if "progress" in item:
                total, done = item["progress"]["total"], item.get("done_weeks", 0)
                bw = cw - 36
                c.o.append(f'<rect x="{x + 18}" y="{yy + 30}" width="{bw:.1f}" height="8" rx="4" fill="{c.th["chip"]}"/>')
                c.o.append(f'<rect x="{x + 18}" y="{yy + 30}" width="{bw * min(done, total) / total:.1f}" height="8" '
                           f'rx="4" fill="{c.th["accent"]}" class="fill" style="animation-delay:700ms"/>')
                c.text(x + 18, yy + 56, T["weeks"].format(d=done, t=total, m=item.get("merged", 0)),
                       12, "muted", MONO)
                yy += 82
            else:
                c.text(x + cw - 18, yy, f"✓ {item['done']}", 12, "accent", MONO, 600, "end")
                yy += 46
        return yy - y0 - 14

    lanes = [(T["lane_test"], lane_testing), (T["lane_sci"], lane_science), (T["lane_learn"], lane_learning)]
    if wide:
        heights = []
        for i, (title, fn) in enumerate(lanes):
            x = p + i * (cw + gap)
            c.group()
            idx = len(c.o)
            c.text(x + 18, y + 28, title, 12, "muted", MONO, 500)
            heights.append((idx, x, fn(x, y)))
            c.end()
        h = max(hh for _, _, hh in heights) + 8
        for idx, x, _ in reversed(heights):  # el panel va debajo del contenido, con la altura común
            c.o.insert(idx, f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{h:.1f}" rx="16" '
                            f'fill="{c.th["panel"]}" stroke="{c.th["line"]}" stroke-opacity=".9"/>'
                            f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{h:.1f}" rx="16" fill="url(#hl)"/>')
        y += h
    else:
        for title, fn in lanes:
            c.group()
            idx = len(c.o)
            c.text(p + 18, y + 28, title, 12, "muted", MONO, 500)
            h = fn(p, y) + 8
            c.o.insert(idx, f'<rect x="{p}" y="{y}" width="{cw:.1f}" height="{h:.1f}" rx="16" '
                            f'fill="{c.th["panel"]}" stroke="{c.th["line"]}" stroke-opacity=".9"/>'
                            f'<rect x="{p}" y="{y}" width="{cw:.1f}" height="{h:.1f}" rx="16" fill="url(#hl)"/>')
            c.end()
            y += h + gap
        y -= gap

    upcoming = [e for e in data.get("next", []) if date.fromisoformat(e["date"]) >= m["today"]]
    if upcoming:
        e = upcoming[0]
        y += 14
        c.group()
        c.panel(p, y, W - 2 * p, 44, 12)
        bw = 60 if lang == "en" else 74
        c.o.append(f'<rect x="{p + 12}" y="{y + 12}" width="{bw}" height="20" rx="6" fill="{c.th["accent"]}"/>')
        c.text(p + 12 + bw / 2, y + 27, T["next"], 12, "on_accent", MONO, 700, "middle")
        label = f"{mon(date.fromisoformat(e['date']), lang, day=True)} · {loc(e, 'label', lang)}"
        c.text(p + bw + 28, y + 27, label if wide else label.split(" · EPAM")[0], 13, "soft", MONO)
        c.end()
        y += 44
    return c.svg(int(y + p * 0.9))


def oss(m, width, theme, lang):
    T = TEXT[lang]
    c = Card(width, theme, T["a_oss"].format(u=USER), lang)
    p, W, wide = c.pad, width, width >= 700
    y = c.header(T["oss"], "war oss --free --license", T["synced"].format(d=m["today"]))
    gap = 12
    items = m["focus"]["open_source"]
    cw = (W - 2 * p - gap * (len(items) - 1)) / len(items) if wide else W - 2 * p
    ch = 128
    for i, item in enumerate(items):
        x, yy = (p + i * (cw + gap), y) if wide else (p, y + i * (ch + gap))
        r = m["repo_by_name"].get(item["repo"], {})
        lic = (r.get("licenseInfo") or {}).get("spdxId") or "open"
        c.group()
        c.panel(x, yy, cw, ch)
        c.text(x + 18, yy + 34, item["repo"], 16, "accent", MONO, 600)
        lw = 7.4 * len(lic) + 16
        c.o.append(f'<rect x="{x + cw - 18 - lw:.1f}" y="{yy + 19}" width="{lw:.1f}" height="21" rx="6" '
                   f'fill="{c.th["chip"]}"/>')
        c.text(x + cw - 18 - lw / 2, yy + 34, lic, 12, "text", MONO, 600, "middle")
        for j, line in enumerate(wrap(loc(item, "label", lang), int((cw - 36) / 7.2))):
            c.text(x + 18, yy + 62 + j * 19, line, 14, "soft", SANS)
        c.text(x + 18, yy + ch - 18, f"github.com/{USER}/{item['repo']}", 11, "muted", MONO)
        c.end()
    y = (y + ch) if wide else (y + len(items) * (ch + gap) - gap)
    return c.svg(int(y + p * 0.9))


def oss_item(m, width, theme, lang, item):
    """Una tarjeta por repo gratis: en el README va envuelta en un enlace al repositorio."""
    T = TEXT[lang]
    r = m["repo_by_name"].get(item["repo"], {})
    lic = (r.get("licenseInfo") or {}).get("spdxId") or "open"
    label = loc(item, "label", lang)
    c = Card(width, theme, T["a_item"].format(r=item["repo"], l=label, lic=lic), lang)
    p, W, wide = c.pad, width, width >= 700
    h = 112 if wide else 150
    c.group(0)
    c.o.append(f'<rect x="{p * 0.5}" y="14" width="5" height="{h - 28}" rx="2.5" fill="{c.th["accent"]}"/>')
    c.text(p, 46, item["repo"], 20 if wide else 18, "accent", MONO, 600)
    lw = 7.4 * len(lic) + 16
    lx = p + 0.602 * (20 if wide else 18) * len(item["repo"]) + 14
    c.o.append(f'<rect x="{lx:.1f}" y="30" width="{lw:.1f}" height="21" rx="6" fill="{c.th["chip"]}"/>')
    c.text(lx + lw / 2, 45, lic, 12, "text", MONO, 600, "middle")
    for j, line in enumerate(wrap(label, 90 if wide else 46)):
        c.text(p, 76 + j * 20, line, 15, "soft", SANS)
    c.text(p, h - 18 if not wide else h - 14, f"github.com/{USER}/{item['repo']}", 12, "muted", MONO) if not wide else None
    if wide:
        c.text(W - p, 46, T["open"], 13, "accent", MONO, 600, "end")
        c.text(W - p, 76, f"github.com/{USER}/{item['repo']}", 12, "muted", MONO, anchor="end")
    else:
        c.text(W - p, h - 18, T["open"], 13, "accent", MONO, 600, "end")
    c.end()
    return c.svg(h)


CARDS = {"overview": overview, "activity": activity, "focus": focus}

if __name__ == "__main__":
    m = collect()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.svg"):
        old.unlink()
    for size, width in WIDTHS.items():
        for theme in THEMES:
            for lang in LANGS:
                suffix = "" if lang == "en" else f"-{lang}"
                for name, fn in CARDS.items():
                    (OUT_DIR / f"{name}-{size}-{theme}{suffix}.svg").write_text(fn(m, width, theme, lang))
                for item in m["focus"]["open_source"]:
                    (OUT_DIR / f"oss-{item['repo']}-{size}-{theme}{suffix}.svg").write_text(
                        oss_item(m, width, theme, lang, item))
    print(f"wrote {len(list(OUT_DIR.glob('*.svg')))} cards to {OUT_DIR}")
