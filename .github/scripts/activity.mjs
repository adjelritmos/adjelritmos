// Gera assets/activity-{dark,light}.svg com estatísticas reais do GitHub.
// Uso: GITHUB_TOKEN=... node activity.mjs <utilizador> <pasta-de-saída>
import fs from 'node:fs';
import path from 'node:path';
import { ICONS } from './icons.mjs';

const [user = 'adjelritmos', outDir = 'dist'] = process.argv.slice(2);

// ───────────────────────── dados ─────────────────────────
export async function fetchData(login, token) {
  const query = `query($login: String!) {
    user(login: $login) {
      name
      followers { totalCount }
      repositories(ownerAffiliations: OWNER, isFork: false, first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
        totalCount
        nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
      }
      contributionsCollection {
        totalCommitContributions
        totalPullRequestContributions
        totalIssueContributions
        restrictedContributionsCount
        contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      }
    }
  }`;
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { Authorization: `bearer ${token}`, 'Content-Type': 'application/json', 'User-Agent': 'profile-activity' },
    body: JSON.stringify({ query, variables: { login } }),
  });
  const json = await res.json();
  if (!json.data?.user) throw new Error('GraphQL: ' + JSON.stringify(json.errors ?? json));
  const u = json.data.user;
  const c = u.contributionsCollection;
  const langs = {};
  for (const r of u.repositories.nodes)
    for (const e of r.languages.edges) {
      langs[e.node.name] ??= { name: e.node.name, color: e.node.color || '#8b949e', size: 0 };
      langs[e.node.name].size += e.size;
    }
  return {
    login,
    repos: u.repositories.totalCount,
    stars: u.repositories.nodes.reduce((a, r) => a + r.stargazerCount, 0),
    followers: u.followers.totalCount,
    commits: c.totalCommitContributions + c.restrictedContributionsCount,
    prs: c.totalPullRequestContributions,
    total: c.contributionCalendar.totalContributions,
    days: c.contributionCalendar.weeks.flatMap((w) => w.contributionDays.map((d) => ({ date: d.date, count: d.contributionCount }))),
    langs: Object.values(langs),
  };
}

// ───────────────────────── render ─────────────────────────
const THEMES = {
  dark: { bg: '#0d1117', card: '#161b22', border: '#30363d', title: '#f0f6fc', text: '#9198a1', grid: '#21262d', a: '#00f0ff', b: '#7c3aed' },
  light: { bg: '#ffffff', card: '#f6f8fa', border: '#d0d7de', title: '#1f2328', text: '#59636e', grid: '#eaeef2', a: '#0891b2', b: '#7c3aed' },
};
const MONTHS = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
const FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif";
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const fmt = (n) => (n >= 1000 ? (n / 1000).toFixed(1).replace('.0', '') + 'k' : String(n));

function streaks(days) {
  let longest = 0, run = 0;
  for (const d of days) { run = d.count > 0 ? run + 1 : 0; longest = Math.max(longest, run); }
  let current = 0, i = days.length - 1;
  if (i >= 0 && days[i].count === 0) i--; // hoje ainda sem contribuições não quebra a sequência
  for (; i >= 0 && days[i].count > 0; i--) current++;
  return { current, longest };
}

function smoothPath(pts, minY, maxY) {
  const cl = (v) => Math.min(maxY, Math.max(minY, v));
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, y0] = pts[Math.max(i - 1, 0)], [x1, y1] = pts[i], [x2, y2] = pts[i + 1], [x3, y3] = pts[Math.min(i + 2, pts.length - 1)];
    const c1x = x1 + (x2 - x0) / 6, c1y = cl(y1 + (y2 - y0) / 6), c2x = x2 - (x3 - x1) / 6, c2y = cl(y2 - (y3 - y1) / 6);
    d += ` C${c1x.toFixed(1)},${c1y.toFixed(1)} ${c2x.toFixed(1)},${c2y.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`;
  }
  return d;
}

export function render(data, t) {
  const W = 880, H = 470, P = 24;
  const { current, longest } = streaks(data.days);

  // semanas
  const weeks = [];
  for (let i = 0; i < data.days.length; i += 7) {
    const chunk = data.days.slice(i, i + 7);
    weeks.push({ date: chunk[0].date, count: chunk.reduce((a, d) => a + d.count, 0) });
  }

  const tiles = [
    ['Contribuições', fmt(data.total), 'último ano', 'activity'],
    ['Commits', fmt(data.commits), 'último ano', 'git-commit-horizontal'],
    ['Pull Requests', fmt(data.prs), 'último ano', 'git-pull-request'],
    ['Repositórios', fmt(data.repos), 'públicos', 'folder-git-2'],
    ['Sequência', `${current}`, current === 1 ? 'dia seguido' : 'dias seguidos', 'flame'],
    ['Recorde', `${longest}`, longest === 1 ? 'dia seguido' : 'dias seguidos', 'trophy'],
  ];

  const s = [];
  s.push(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Atividade no GitHub de ${esc(data.login)}">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${t.a}"/><stop offset="1" stop-color="${t.b}"/></linearGradient>
  <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${t.b}" stop-opacity=".45"/><stop offset="1" stop-color="${t.b}" stop-opacity="0"/></linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${t.a}" stop-opacity=".8"/><stop offset=".3" stop-color="${t.border}"/><stop offset="1" stop-color="${t.border}"/></linearGradient>
  <linearGradient id="ig" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="24"><stop offset="0" stop-color="${t.a}"/><stop offset="1" stop-color="${t.b}"/></linearGradient>
  <clipPath id="bar"><rect x="${P + 20}" y="410" width="${W - 2 * P - 40}" height="10" rx="5"/></clipPath>
</defs>
<style>
  text { font-family: ${FONT}; }
  .h { font-size: 18px; font-weight: 700; fill: ${t.title}; }
  .sub { font-size: 12px; fill: ${t.text}; }
  .lbl { font-size: 12px; font-weight: 600; fill: ${t.text}; }
  .sec { font-size: 11px; font-weight: 700; fill: ${t.text}; letter-spacing: .08em; }
  .num { font-size: 28px; font-weight: 800; fill: url(#g); }
  .unit { font-size: 11px; fill: ${t.text}; }
  .ax { font-size: 10px; fill: ${t.text}; }
  .lg { font-size: 12px; fill: ${t.title}; } .pc { font-size: 12px; fill: ${t.text}; }
  .fade { }
  .draw { }
  .areaf { }
  @keyframes fade { from { opacity: 0; } to { opacity: 1; } }
  @keyframes draw { to { stroke-dashoffset: 0; } }
</style>
<rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="18" fill="${t.bg}" stroke="url(#edge)"/>
<text class="h" x="${P + 4}" y="${P + 22}">Atividade no GitHub</text>
<text class="sub" x="${P + 4}" y="${P + 42}">@${esc(data.login)} · últimos 12 meses</text>
<text class="sub" x="${W - P - 4}" y="${P + 22}" text-anchor="end">atualizado ${new Date().toLocaleDateString('pt-PT')}</text>`);

  // tiles
  const TW = (W - 2 * P - 5 * 10) / 6, TY = 86;
  tiles.forEach(([label, num, unit, icon], i) => {
    const x = P + i * (TW + 10);
    s.push(`<g class="fade" style="animation-delay:${(0.1 + i * 0.08).toFixed(2)}s">
  <rect x="${x}" y="${TY}" width="${TW}" height="84" rx="12" fill="${t.card}" stroke="${t.border}"/>
  <g transform="translate(${x + 13},${TY + 13}) scale(.66)" fill="none" stroke="url(#ig)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${ICONS[icon]}</g>
  <text class="lbl" x="${x + 35}" y="${TY + 25}">${esc(label)}</text>
  <text class="num" x="${x + 14}" y="${TY + 58}">${esc(num)}</text>
  <text class="unit" x="${x + 14}" y="${TY + 74}">${esc(unit)}</text>
</g>`);
  });

  // gráfico semanal
  const CX = P + 20, CY = 196, CW = W - 2 * P - 40, CH = 150;
  const GX = CX + 26, GW = CW - 26;
  s.push(`<rect x="${P}" y="${CY - 14}" width="${W - 2 * P}" height="${CH + 50}" rx="12" fill="${t.card}" stroke="${t.border}"/>`);
  const max = Math.max(1, ...weeks.map((w) => w.count));
  const top = CY + 26, bottom = CY + CH - 8;
  for (let k = 0; k <= 3; k++) {
    const y = top + ((bottom - top) * k) / 3;
    s.push(`<line x1="${GX}" y1="${y.toFixed(1)}" x2="${GX + GW}" y2="${y.toFixed(1)}" stroke="${t.grid}" stroke-dasharray="3 5"/>`);
    s.push(`<text class="ax" x="${GX - 8}" y="${(y + 3).toFixed(1)}" text-anchor="end">${Math.round(max * (1 - k / 3))}</text>`);
  }
  const pts = weeks.map((w, i) => [GX + (GW * i) / Math.max(1, weeks.length - 1), bottom - ((bottom - top) * w.count) / max]);
  const line = smoothPath(pts, top - 6, bottom);
  s.push(`<path class="areaf" d="${line} L${GX + GW},${bottom} L${GX},${bottom} Z" fill="url(#area)"/>`);
  s.push(`<path class="draw" d="${line}" fill="none" stroke="url(#g)" stroke-width="2.5" stroke-linecap="round"/>`);
  const peak = pts[weeks.findIndex((w) => w.count === max)];
  s.push(`<g class="areaf"><circle cx="${peak[0].toFixed(1)}" cy="${peak[1].toFixed(1)}" r="5" fill="${t.bg}" stroke="${t.a}" stroke-width="2.5"/></g>`);
  let lastM = -1;
  weeks.forEach((w, i) => {
    const m = new Date(w.date + 'T00:00:00Z').getUTCMonth();
    if (m !== lastM && i > 0 && i < weeks.length - 2) s.push(`<text class="ax" x="${pts[i][0].toFixed(1)}" y="${CY + CH + 22}" text-anchor="middle">${MONTHS[m]}</text>`);
    lastM = m;
  });
  s.push(`<text class="sec" x="${CX}" y="${CY + 8}">CONTRIBUIÇÕES POR SEMANA</text>`);

  // linguagens
  const total = data.langs.reduce((a, l) => a + l.size, 0) || 1;
  const langs = data.langs.filter((l) => l.size / total >= 0.01).sort((a, b) => b.size - a.size).slice(0, 6);
  const others = total - langs.reduce((a, l) => a + l.size, 0);
  if (others / total >= 0.005) langs.push({ name: 'Outras', color: t.border, size: others });
  s.push(`<text class="sec" x="${CX}" y="400">LINGUAGENS MAIS USADAS</text>`);
  s.push(`<g clip-path="url(#bar)" class="fade" style="animation-delay:.6s">`);
  let x = CX;
  for (const l of langs) {
    const w = (CW * l.size) / total;
    s.push(`<rect x="${x.toFixed(1)}" y="410" width="${(w + 0.5).toFixed(1)}" height="10" fill="${l.color}"/>`);
    x += w;
  }
  s.push(`</g>`);
  const colW = Math.min(CW / langs.length, 140);
  langs.forEach((l, i) => {
    const lx = CX + i * colW;
    s.push(`<g class="fade" style="animation-delay:${(0.7 + i * 0.06).toFixed(2)}s"><circle cx="${lx + 5}" cy="442" r="5" fill="${l.color}"/><text class="lg" x="${lx + 15}" y="446">${esc(l.name)}</text><text class="pc" x="${lx + 15}" y="461">${((100 * l.size) / total).toFixed(1)}%</text></g>`);
  });

  s.push('</svg>\n');
  return s.join('\n');
}

// ───────────────────────── main ─────────────────────────
if (import.meta.url === `file://${process.argv[1]}`) {
  const token = process.env.GITHUB_TOKEN;
  const data = process.env.ACTIVITY_DATA ? JSON.parse(fs.readFileSync(process.env.ACTIVITY_DATA, 'utf8')) : await fetchData(user, token);
  fs.mkdirSync(outDir, { recursive: true });
  for (const [name, theme] of Object.entries(THEMES)) fs.writeFileSync(path.join(outDir, `activity-${name}.svg`), render(structuredClone(data), theme));
  console.log(`activity: ${data.total} contribuições, ${data.repos} repos, ${data.langs.length} linguagens`);
}
