#!/usr/bin/env python3
"""Gera todos os componentes visuais do README (SVG, temas claro e escuro).

Uso:  python3 .github/design/build.py
Edita os dados em baixo (PROJECTS, OTHERS, TIMELINE, STACK) e volta a correr.
"""
import base64, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "ui")
os.makedirs(OUT, exist_ok=True)
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

# ─────────────────────────────── dados ───────────────────────────────
PROJECTS = [
    dict(id="adjeltron", name="adjeltron", tag="Web + Desktop · 2026", url="adjeltron.vercel.app",
         desc="Simulador de eletrónica e robótica no navegador: liga o circuito em 2D, monta peças à escala em 3D e programa em C/C++ como num Arduino — com eletrónica, física e rede reais. 384 componentes e 18 placas programáveis.",
         stack=["3D", "C/C++", "Simulação"]),
    dict(id="edi", name="EDI⁺ Tools", tag="CeDRI · IPB · 2026", url="edi.ipb.pt/edi",
         desc="Ferramentas de avaliação de Equidade, Diversidade e Inclusão para instituições de investigação, com insights orientados a dados. Desenvolvida de ponta a ponta, do frontend às APIs.",
         stack=["React", "Node.js", "Full Stack"]),
    dict(id="chempixel", name="ChemPixel", tag="CeDRI · IPB · 2026", url="chempixel.cedri.ipb.pt",
         desc="Análise científica de imagens de emulsões de Pickering: deteta gotas, mede diâmetros e gera a distribuição de tamanhos em segundos.",
         stack=["React", "Python"]),
    dict(id="lenyon", name="Lenyon", tag="Web · 2026", url="lenyon.onrender.com",
         desc="Reuniões por vídeo, partilha de ecrã, chat e sessões para ver vídeos em conjunto — em tempo real, direto no navegador.",
         stack=["React", "Node.js", "Tempo real"]),
    dict(id="lungwa", name="Lungwá Nón", tag="Web · 2025", url="lungwa-non.onrender.com",
         desc="Dicionário e tradutor Santome (Forro) ⇄ Português com +4 800 palavras, pronúncia, exemplos reais e um jogo para aprender.",
         stack=["React", "Cultura"]),
    dict(id="lmcruz", name="Levando a Mensagem da Cruz", tag="Web · 2026", url="lmcruz.onrender.com",
         desc="Site do ministério LMCruz com atividades, devocionais e formas de participar — amor, esperança e ação prática nas comunidades.",
         stack=["React", "Vite"]),
]
OTHERS = [
    ("book-open", "Bíblia LMCruz", "Ouvir e partilhar versículos, planos de leitura e devocionais.", "Mobile"),
    ("music", "Louvores Evangélicos", "Hinário com reprodução offline.", "Mobile"),
    ("calendar-days", "Escala dos Irmãos", "Gestão de membros e exportação de escalas.", "Desktop"),
    ("house", "CasaFlow", "Divisão justa de despesas em casas partilhadas.", "Desktop"),
    ("graduation-cap", "Academia de Treinamento", "Projeto final de licenciatura — módulos progressivos e comandos de voz.", "Mobile · Desktop"),
    ("audio-lines", "AssemblyGram", "Conversação natural com speech-to-text e text-to-speech.", "Web · IA"),
    ("circle-help", "Quiz Bíblico Online", "Quiz interativo com ranking e modos de jogo.", "Web"),
]
TIMELINE = [
    ("ATUAL", "Mestrado em Electrotecnia e Computação", "Instituto Politécnico de Bragança", "Aprofundamento em engenharia de software e sistemas.", "graduation-cap", True),
    ("MAR – AGO 2026", "Bolsa de Iniciação à Investigação", "CeDRI · IPB", "Desenvolvimento full stack da plataforma EDI⁺ Tools, hoje em produção.", "microscope", False),
    ("JAN 2026", "Estágio · Frontend", "CeDRI · IPB", "Frontend do portal científico ChemPixel (análise de imagens).", "flask-conical", False),
    ("2022 – 2025", "Licenciatura em Informática de Gestão", "Instituto Politécnico de Bragança", "Certificado de Mérito — melhor aluno do curso, média 15 valores.", "award", False),
    ("JUL – AGO 2023", "Estágio curricular · Mobile", "Megatic", "Desenvolvimento de aplicação mobile com FlutterFlow.", "smartphone", False),
]
STACK = [
    ("globe", "Web", "React · Next.js · TypeScript · Vite", ["react", "nextjs", "ts", "js", "vite", "tailwind"]),
    ("smartphone", "Mobile", "React Native · Expo · FlutterFlow", ["react", "androidstudio", "flutter"]),
    ("monitor", "Desktop", "Electron · Tauri · Wails", ["electron", "tauri", "go"]),
    ("server", "Backend", "Node.js · Python · Java", ["nodejs", "python", "java"]),
    ("database", "Dados", "PostgreSQL · MySQL · MongoDB · SQLite", ["postgres", "mysql", "mongodb", "sqlite", "firebase"]),
    ("terminal", "Ferramentas", "Git · Docker · Figma · VS Code", ["git", "docker", "figma", "vscode"]),
]

# ─────────────────────────────── tema ───────────────────────────────
THEMES = {
    "dark": dict(bg="#0d1117", card="#161b22", card2="#10151c", border="#30363d", title="#f0f6fc", text="#9198a1",
                 accent="#00f0ff", a="#00f0ff", b="#7c3aed", chip="#21262d", chipt="#c9d1d9", glow=".5", grid="#ffffff", gridop=".045",
                 code_bg="#0d1117", kw="#ff7b72", prop="#79c0ff", str="#a5d6ff", punc="#c9d1d9", cm="#6e7681", fn="#d2a8ff"),
    "light": dict(bg="#ffffff", card="#f6f8fa", card2="#ffffff", border="#d0d7de", title="#1f2328", text="#59636e",
                  accent="#0e7490", a="#06b6d4", b="#7c3aed", chip="#eaeef2", chipt="#1f2328", glow=".25", grid="#0d1117", gridop=".05",
                  code_bg="#ffffff", kw="#cf222e", prop="#0550ae", str="#0a3069", punc="#1f2328", cm="#6e7781", fn="#8250df"),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
e = html.escape


def defs(t, extra=""):
    return f'''<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['a']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <linearGradient id="ig" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="24"><stop offset="0" stop-color="{t['a']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['a']}" stop-opacity=".85"/><stop offset=".3" stop-color="{t['border']}"/><stop offset=".75" stop-color="{t['border']}"/><stop offset="1" stop-color="{t['b']}" stop-opacity=".7"/></linearGradient>
  <linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['card']}"/><stop offset="1" stop-color="{t['card2']}"/></linearGradient>
  <radialGradient id="ga"><stop offset="0" stop-color="{t['a']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['a']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="gb"><stop offset="0" stop-color="{t['b']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['b']}" stop-opacity="0"/></radialGradient>
  {extra}
</defs>'''


def style(t, extra=""):
    return f'''<style>
  text {{ font-family: {FONT}; }}
  .mono {{ font-family: {MONO}; }}
  .fade {{ }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 1.8s ease-out infinite; }}
  .drift1 {{ animation: d1 12s ease-in-out infinite alternate; }}
  .drift2 {{ animation: d2 14s ease-in-out infinite alternate; }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes pulse {{ 0% {{ transform: scale(1); opacity: .8; }} 100% {{ transform: scale(2.8); opacity: 0; }} }}
  @keyframes d1 {{ to {{ transform: translate(80px, 26px); }} }}
  @keyframes d2 {{ to {{ transform: translate(-90px, -20px); }} }}
  {extra}
</style>'''


def icon(name, x, y, size=24, stroke="url(#ig)", sw=2):
    s = size / 24
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})" fill="none" stroke="{stroke}" stroke-width="{sw / s if s < 1 else sw:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>'


def wrap(text, size, width, bold=False):
    cw = size * (0.58 if bold else 0.53)
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur + " " + w) * cw > width and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def tw(text, size, bold=False):
    return len(text) * size * (0.6 if bold else 0.54)


def chip(x, y, label, t, h=24, size=12):
    w = tw(label, size, True) + 20
    return w, f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{t["chip"]}"/><text x="{x + w / 2:.1f}" y="{y + h / 2 + 4}" text-anchor="middle" font-size="{size}" font-weight="600" fill="{t["chipt"]}">{e(label)}</text>'


def live_pill(x, y, t):
    return f'''<g><rect x="{x}" y="{y}" width="74" height="26" rx="13" fill="{t['bg']}" stroke="url(#g)" stroke-width="1.4"/>
  <circle cx="{x + 15}" cy="{y + 13}" r="4" fill="#22c55e"/><circle class="pulse" cx="{x + 15}" cy="{y + 13}" r="4" fill="#22c55e"/>
  <text x="{x + 26}" y="{y + 17.5}" font-size="12" font-weight="700" fill="{t['title']}">Online</text></g>'''


def save(name, theme, svg):
    open(os.path.join(OUT, f"{name}-{theme}.svg"), "w").write(svg)


def b64img(path):
    return "data:image/jpeg;base64," + base64.b64encode(open(path, "rb").read()).decode()


def skill(name, theme):
    data = open(os.path.join(HERE, "skill", f"{name}-{theme}.svg"), "rb").read()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def frame(W, H, t, r=20):
    return f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="{r}" fill="url(#cardbg)" stroke="url(#edge)" stroke-width="1.5"/>'


# ─────────────────────────────── hero ───────────────────────────────
def hero(t, th):
    W, H, cx = 880, 300, 440
    chips = [("code-xml", "Web"), ("smartphone", "Mobile"), ("monitor", "Desktop"), ("server", "Backend")]
    widths = [44 + tw(l, 13, True) for _, l in chips]
    x = cx - (sum(widths) + 10 * (len(chips) - 1)) / 2
    cs = []
    for i, ((ic, label), w) in enumerate(zip(chips, widths)):
        cs.append(f'<g class="fade" style="animation-delay:{.55 + i * .1:.2f}s"><rect x="{x:.1f}" y="212" width="{w:.1f}" height="36" rx="18" fill="{t["card"]}" stroke="{t["border"]}"/>{icon(ic, x + 14, 221, 18)}<text x="{x + 38:.1f}" y="235" font-size="13" font-weight="600" fill="{t["chipt"]}">{label}</text></g>')
        x += w + 10
    extra = f'''<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{t['grid']}" stroke-opacity="{t['gridop']}"/></pattern>
  <radialGradient id="fm"><stop offset=".25" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient><mask id="m"><rect width="{W}" height="{H}" fill="url(#fm)"/></mask>
  <clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22"/></clipPath>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset=".2" stop-color="{t['title']}"/><stop offset=".55" stop-color="{t['a']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['a']}"/><stop offset="1" stop-color="{t['b']}" stop-opacity="0"/></linearGradient>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Adjel Soares — Full Stack Developer">
{defs(t, extra)}
{style(t, ".cur { animation: blink 1.1s steps(1) infinite; } @keyframes blink { 50% { opacity: 0; } }")}
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <ellipse class="drift1" cx="160" cy="30" rx="320" ry="200" fill="url(#ga)"/>
  <ellipse class="drift2" cx="740" cy="290" rx="330" ry="210" fill="url(#gb)"/>
  <rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#m)"/>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" stroke="{t['border']}"/>
<rect x="{cx - 170}" y=".5" width="340" height="1.5" fill="url(#hl)"/>
<g class="fade" style="animation-delay:.05s"><rect x="{cx - 118}" y="44" width="236" height="28" rx="14" fill="{t['card']}" stroke="{t['border']}"/><circle cx="{cx - 98}" cy="58" r="4" fill="#22c55e"/><circle class="pulse" cx="{cx - 98}" cy="58" r="4" fill="#22c55e"/><text x="{cx + 8}" y="62.5" text-anchor="middle" font-size="12" font-weight="600" fill="{t['text']}">Disponível para novos projetos</text></g>
<g class="fade" style="animation-delay:.18s"><text x="{cx}" y="140" text-anchor="middle" font-size="66" font-weight="800" letter-spacing="-1.5" fill="url(#name)">Adjel Soares</text></g>
<g class="fade" style="animation-delay:.32s"><text class="mono" x="{cx}" y="180" text-anchor="middle" font-size="15" font-weight="600" letter-spacing="3" fill="{t['accent']}">FULL STACK DEVELOPER<tspan class="cur">_</tspan></text></g>
{chr(10).join(cs)}
</svg>
'''


# ─────────────────────────────── sobre (editor) ───────────────────────────────
def about(t, th):
    W, H = 880, 330
    k, p, s, u, c, f = t["kw"], t["prop"], t["str"], t["punc"], t["cm"], t["fn"]
    def arr(*xs): return f'<tspan fill="{u}">[</tspan>' + f'<tspan fill="{u}">, </tspan>'.join(f'<tspan fill="{s}">"{e(x)}"</tspan>' for x in xs) + f'<tspan fill="{u}">]</tspan>'
    def st(x): return f'<tspan fill="{s}">"{e(x)}"</tspan>'
    lines = [
        f'<tspan fill="{c}">// Olá! Eu sou o Adjel 👋</tspan>'.replace(" 👋", ""),
        f'<tspan fill="{k}">const</tspan> <tspan fill="{f}">adjel</tspan> <tspan fill="{k}">=</tspan> <tspan fill="{u}">{{</tspan>',
        f'  <tspan fill="{p}">role</tspan><tspan fill="{u}">:</tspan>       {st("Full Stack Developer")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">now</tspan><tspan fill="{u}">:</tspan>        {st("Bolsa de Investigação @ CeDRI · IPB")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">education</tspan><tspan fill="{u}">:</tspan>  {st("Mestrado em Electrotecnia e Computação")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">platforms</tspan><tspan fill="{u}">:</tspan>  {arr("Web", "Mobile", "Desktop")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">learning</tspan><tspan fill="{u}">:</tspan>   {arr("Next.js", "Tauri", "Arquiteturas modernas")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">superpower</tspan><tspan fill="{u}">:</tspan> {st("Aprender uma stack nova em dias, não meses")}<tspan fill="{u}">,</tspan>',
        f'  <tspan fill="{p}">openTo</tspan><tspan fill="{u}">:</tspan>     {arr("Freelance", "Emprego", "Open Source")}<tspan fill="{u}">,</tspan>',
        f'<tspan fill="{u}">}};</tspan>',
    ]
    rows = []
    for i, ln in enumerate(lines):
        y = 88 + i * 22
        rows.append(f'<g class="fade" style="animation-delay:{.1 + i * .07:.2f}s"><text class="mono" x="40" y="{y}" font-size="12" fill="{t["cm"]}" text-anchor="end" opacity=".7">{i + 1}</text><text class="mono" x="60" y="{y}" font-size="14" xml:space="preserve">{ln}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Sobre o Adjel">
{defs(t, f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>')}
{style(t, ".cur { animation: blink 1.1s steps(1) infinite; } @keyframes blink { 50% { opacity: 0; } }")}
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{t['code_bg']}"/><ellipse cx="{W}" cy="0" rx="300" ry="160" fill="url(#gb)" opacity=".6"/>
<rect width="{W}" height="46" fill="{t['card']}"/><line x1="0" y1="46" x2="{W}" y2="46" stroke="{t['border']}"/></g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="url(#edge)" stroke-width="1.5"/>
<circle cx="24" cy="23" r="6" fill="#ff5f57"/><circle cx="44" cy="23" r="6" fill="#febc2e"/><circle cx="64" cy="23" r="6" fill="#28c840"/>
<rect x="92" y="10" width="128" height="36" rx="8" fill="{t['code_bg']}"/><rect x="92" y="44" width="128" height="3" fill="{t['code_bg']}"/>
{icon("code-xml", 104, 19, 16)}<text class="mono" x="126" y="32" font-size="13" font-weight="600" fill="{t['title']}">adjel.ts</text>
<text class="mono" x="{W - 20}" y="32" font-size="12" text-anchor="end" fill="{t['text']}">TypeScript · UTF-8</text>
{chr(10).join(rows)}
<rect class="cur" x="78" y="{88 + 9 * 22 + 6}" width="9" height="17" fill="{t['a']}" opacity=".9"/>
</svg>
'''


# ─────────────────────────────── cartões de projeto ───────────────────────────────
def browser(x, y, w, h, img, url, t, uid):
    bar = 30
    return f'''<clipPath id="sc{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/></clipPath>
<g clip-path="url(#sc{uid})">
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t['bg']}"/>
  <image href="{img}" x="{x}" y="{y + bar}" width="{w}" height="{h - bar}" preserveAspectRatio="xMidYMin slice"/>
  <rect x="{x}" y="{y}" width="{w}" height="{bar}" fill="{t['chip']}"/>
  <circle cx="{x + 16}" cy="{y + 15}" r="4.5" fill="#ff5f57"/><circle cx="{x + 31}" cy="{y + 15}" r="4.5" fill="#febc2e"/><circle cx="{x + 46}" cy="{y + 15}" r="4.5" fill="#28c840"/>
  <rect x="{x + 64}" y="{y + 7}" width="{min(w - 84, 260)}" height="16" rx="8" fill="{t['bg']}"/>
  <text class="mono" x="{x + 76}" y="{y + 19}" font-size="10" fill="{t['text']}">{e(url)}</text>
</g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{t['border']}"/>'''


def project_card(p, t, th, wide=False):
    img = b64img(os.path.join(HERE, "screens", p["id"] + ".jpg"))
    if wide:
        W, H = 880, 340
        sx, sy, sw, sh = 20, 20, 480, 300
        tx, ty, tw_ = 528, 52, 330
    else:
        W, H = 430, 470
        sx, sy, sw, sh = 16, 16, 398, 250
        tx, ty, tw_ = 28, 300, 374
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(p["name"])}">', defs(t), style(t), frame(W, H, t),
           f'<ellipse cx="{W}" cy="{H}" rx="{W * .55}" ry="{H * .5}" fill="url(#gb)" opacity=".5"/>',
           f'<g class="fade">{browser(sx, sy, sw, sh, img, p["url"], t, p["id"])}</g>']
    y = ty
    out.append(f'<g class="fade" style="animation-delay:.15s"><text class="mono" x="{tx}" y="{y}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["accent"]}">{e(p["tag"].upper())}</text>')
    name_lines = wrap(p["name"], 24, tw_, True) if wide else [p["name"]]
    for i, nl in enumerate(name_lines):
        y += 32 if i == 0 else 30
        out.append(f'<text x="{tx}" y="{y}" font-size="{24 if wide else 21}" font-weight="800" fill="{t["title"]}">{e(nl)}</text>')
    y += 10
    for ln in wrap(p["desc"], 14 if wide else 13.5, tw_):
        y += 22
        out.append(f'<text x="{tx}" y="{y}" font-size="{14 if wide else 13.5}" fill="{t["text"]}">{e(ln)}</text>')
    out.append('</g>')
    cy = H - 50
    cx = tx
    out.append('<g class="fade" style="animation-delay:.3s">')
    for s_ in p["stack"]:
        w, c = chip(cx, cy, s_, t)
        out.append(c); cx += w + 8
    out.append(live_pill(W - 28 - 74 if not wide else W - 28 - 74, cy - 1, t))
    out.append('</g></svg>\n')
    return "\n".join(out)


# ─────────────────────────────── outros projetos (bento) ───────────────────────────────
def others(t, th):
    W, gap = 880, 14
    rows = [OTHERS[:4], OTHERS[4:]]
    ch = 168
    H = len(rows) * ch + (len(rows) - 1) * gap
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Outros projetos">', defs(t), style(t)]
    n = 0
    for r, row in enumerate(rows):
        cw = (W - gap * (len(row) - 1)) / len(row)
        for i, (ic, name, desc, plat) in enumerate(row):
            x, y = i * (cw + gap), r * (ch + gap)
            out.append(f'<g class="fade" style="animation-delay:{.08 * n:.2f}s">')
            out.append(f'<rect x="{x + .75:.1f}" y="{y + .75}" width="{cw - 1.5:.1f}" height="{ch - 1.5}" rx="16" fill="url(#cardbg)" stroke="{t["border"]}"/>')
            out.append(f'<rect x="{x + 18:.1f}" y="{y + 18}" width="40" height="40" rx="11" fill="{t["bg"]}" stroke="{t["border"]}"/>' + icon(ic, x + 28, y + 28, 20))
            pw = tw(plat, 11, True) + 18
            out.append(f'<rect x="{x + cw - 18 - pw:.1f}" y="{y + 26}" width="{pw:.1f}" height="22" rx="11" fill="none" stroke="url(#g)" stroke-width="1.2"/><text x="{x + cw - 18 - pw / 2:.1f}" y="{y + 41}" text-anchor="middle" font-size="11" font-weight="700" fill="{t["accent"]}">{e(plat)}</text>')
            out.append(f'<text x="{x + 18:.1f}" y="{y + 88}" font-size="15.5" font-weight="700" fill="{t["title"]}">{e(name)}</text>')
            for j, ln in enumerate(wrap(desc, 12.5, cw - 36)[:3]):
                out.append(f'<text x="{x + 18:.1f}" y="{y + 112 + j * 19}" font-size="12.5" fill="{t["text"]}">{e(ln)}</text>')
            out.append('</g>')
            n += 1
    out.append('</svg>\n')
    return "\n".join(out)


# ─────────────────────────────── stack ───────────────────────────────
def stack(t, th):
    W, gap, cols, ch = 880, 14, 3, 150
    rows = (len(STACK) + cols - 1) // cols
    H = rows * ch + (rows - 1) * gap
    cw = (W - gap * (cols - 1)) / cols
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Stack tecnológico">', defs(t), style(t)]
    for n, (ic, title, sub, skills) in enumerate(STACK):
        x, y = (n % cols) * (cw + gap), (n // cols) * (ch + gap)
        out.append(f'<g class="fade" style="animation-delay:{.08 * n:.2f}s">')
        out.append(f'<rect x="{x + .75:.1f}" y="{y + .75}" width="{cw - 1.5:.1f}" height="{ch - 1.5}" rx="16" fill="url(#cardbg)" stroke="{t["border"]}"/>')
        out.append(f'<rect x="{x + 1:.1f}" y="{y + 22}" width="3" height="28" rx="1.5" fill="url(#gv)"/>')
        out.append(icon(ic, x + 20, y + 24, 22))
        out.append(f'<text x="{x + 52:.1f}" y="{y + 42}" font-size="16" font-weight="700" fill="{t["title"]}">{e(title)}</text>')
        out.append(f'<text x="{x + 20:.1f}" y="{y + 72}" font-size="12" fill="{t["text"]}">{e(sub)}</text>')
        for j, s_ in enumerate(skills):
            out.append(f'<image href="{skill(s_, th)}" x="{x + 20 + j * 42:.1f}" y="{y + 92}" width="36" height="36"/>')
        out.append('</g>')
    out.append('</svg>\n')
    return "\n".join(out)


# ─────────────────────────────── percurso ───────────────────────────────
def timeline(t, th):
    W, TOP, CH, GAP = 880, 20, 104, 16
    H = TOP + len(TIMELINE) * (CH + GAP)
    LX, CX = 30, 66
    CW = W - CX - 2
    extra = f'<linearGradient id="vl" gradientUnits="userSpaceOnUse" x1="0" y1="{TOP}" x2="0" y2="{H}"><stop offset="0" stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient><filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Percurso">', defs(t, extra),
           style(t, f".draw {{ }}"),
           f'<line class="draw" x1="{LX}" y1="{TOP + 36}" x2="{LX}" y2="{H - 40}" stroke="url(#vl)" stroke-width="3" stroke-linecap="round"/>']
    for i, (period, title, org, desc, ic, cur) in enumerate(TIMELINE):
        y = TOP + i * (CH + GAP); ny = y + 36
        out.append(f'<g class="fade" style="animation-delay:{.15 + i * .16:.2f}s">')
        if cur:
            out.append(f'<circle class="pulse" cx="{LX}" cy="{ny}" r="8" fill="{t["a"]}"/>')
        out.append(f'<circle cx="{LX}" cy="{ny}" r="10" fill="{t["bg"]}" stroke="url(#g)" stroke-width="3"/><circle cx="{LX}" cy="{ny}" r="4" fill="{t["a"] if cur else t["b"]}" filter="url(#glow)"/>')
        out.append(f'<rect x="{CX + .75}" y="{y + .75}" width="{CW - 1.5}" height="{CH - 1.5}" rx="16" fill="url(#cardbg)" stroke="{t["border"]}"/>')
        out.append(f'<rect x="{CX + 20}" y="{y + 24}" width="48" height="48" rx="13" fill="{t["bg"]}" stroke="{t["border"]}"/>' + icon(ic, CX + 32, y + 36, 24))
        tx = CX + 88
        out.append(f'<text x="{tx}" y="{y + 36}" font-size="17" font-weight="700" fill="{t["title"]}">{e(title)}</text>')
        out.append(f'<text x="{tx}" y="{y + 58}" font-size="13" font-weight="600" fill="{t["accent"]}">{e(org)}</text>')
        out.append(f'<text x="{tx}" y="{y + 82}" font-size="13" fill="{t["text"]}">{e(desc)}</text>')
        pw = tw(period, 11, True) + 22
        px = CX + CW - 20 - pw
        if cur:
            out.append(f'<rect x="{px:.1f}" y="{y + 20}" width="{pw:.1f}" height="24" rx="12" fill="url(#g)"/><text x="{px + pw / 2:.1f}" y="{y + 36}" text-anchor="middle" font-size="11" font-weight="800" letter-spacing=".8" fill="{t["bg"]}">{e(period)}</text>')
        else:
            out.append(f'<rect x="{px:.1f}" y="{y + 20}" width="{pw:.1f}" height="24" rx="12" fill="none" stroke="url(#g)" stroke-width="1.2"/><text x="{px + pw / 2:.1f}" y="{y + 36}" text-anchor="middle" font-size="11" font-weight="800" letter-spacing=".8" fill="{t["accent"]}">{e(period)}</text>')
        out.append('</g>')
    out.append('</svg>\n')
    return "\n".join(out)


# ─────────────────────────────── CTA final ───────────────────────────────
def cta(t, th):
    W, H, cx = 880, 210, 440
    extra = f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22"/></clipPath>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vamos construir juntos">
{defs(t, extra)}
{style(t)}
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{t['bg']}"/>
<ellipse class="drift1" cx="200" cy="210" rx="300" ry="160" fill="url(#ga)"/><ellipse class="drift2" cx="700" cy="0" rx="300" ry="160" fill="url(#gb)"/></g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="url(#edge)" stroke-width="1.5"/>
<g class="fade">{icon("sparkles", cx - 14, 38, 28)}</g>
<g class="fade" style="animation-delay:.12s"><text x="{cx}" y="112" text-anchor="middle" font-size="32" font-weight="800" letter-spacing="-.5" fill="{t['title']}">Tens um projeto em mente?</text></g>
<g class="fade" style="animation-delay:.24s"><text x="{cx}" y="146" text-anchor="middle" font-size="16" fill="{t['text']}">Freelance, emprego ou open source — vamos construí-lo juntos.</text></g>
<g class="fade" style="animation-delay:.36s"><text class="mono" x="{cx}" y="180" text-anchor="middle" font-size="12" fill="{t['accent']}">"A melhor stack é aquela que resolve o problema do cliente."</text></g>
</svg>
'''



# ─────────────────────────────── títulos de secção ───────────────────────────────
SECTIONS = [("sobre", "01", "user-round", "Sobre mim"), ("producao", "02", "rocket", "Em produção"),
            ("outros", "03", "folder-open", "Outros projetos"), ("stack", "04", "layers", "Stack"),
            ("percurso", "05", "route", "Percurso"), ("atividade", "06", "activity", "Atividade")]


def section(num, ic, title, t, th):
    W, H = 880, 64
    x_line = 116 + tw(title, 26, True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(title)}">
{defs(t, f'<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["a"]}"/><stop offset=".6" stop-color="{t["b"]}" stop-opacity=".5"/><stop offset="1" stop-color="{t["b"]}" stop-opacity="0"/></linearGradient>')}
{style(t)}
<rect x="1" y="12" width="40" height="40" rx="12" fill="{t['card']}" stroke="{t['border']}"/>{icon(ic, 11, 22, 20)}
<text class="mono" x="56" y="40" font-size="13" font-weight="700" fill="{t['accent']}">{num}</text>
<text x="84" y="42" font-size="26" font-weight="800" letter-spacing="-.4" fill="{t['title']}">{e(title)}</text>
<rect x="{x_line:.0f}" y="31" width="{W - x_line:.0f}" height="2" rx="1" fill="url(#ln)"/>
</svg>
'''

# ─────────────────────────────── build ───────────────────────────────
for th, t in THEMES.items():
    save("hero", th, hero(t, th))
    save("about", th, about(t, th))
    for p in PROJECTS[:2]:
        save("project-" + p["id"], th, project_card(p, t, th, wide=True))
    for p in PROJECTS[2:]:
        save("project-" + p["id"], th, project_card(p, t, th))
    save("others", th, others(t, th))
    save("stack", th, stack(t, th))
    save("timeline", th, timeline(t, th))
    save("cta", th, cta(t, th))
    for sid, num, ic, title in SECTIONS:
        save("section-" + sid, th, section(num, ic, title, t, th))
print("ok →", os.path.relpath(OUT))
