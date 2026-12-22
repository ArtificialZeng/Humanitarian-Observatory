#!/usr/bin/env python3
"""
build_scopecheck.py
Pure Python 3 standard-library builder for the revised ScopeCheck.html report.

Reads scopecheck_data.json and outputs a standalone, offline, mobile-readable,
bilingual (English default, switchable to Simplified Chinese via toggle or #zh)
editorial verification report enforcing all ScopeRevision guardrails across
prose, charts, hover tooltips, evidence cards, and source directory.
"""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def build_html(data: dict) -> str:
    json_blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ScopeCheck — Sudan 107% Annual FSL Reach vs. Monthly Food Continuity &amp; Two-Country Scope Audit</title>
<style>
:root {{
  --bg: #f5f7fa;
  --surface: #ffffff;
  --surface-alt: #eef2f6;
  --ink: #121a24;
  --ink-muted: #4a5768;
  --border: #d4dce6;
  --accent: #164e78;
  --accent-soft: #e6f0f8;
  --teal: #1e6f5c;
  --teal-soft: #e6f5f0;
  --amber: #8c5300;
  --amber-soft: #fff4e2;
  --crimson: #8f282a;
  --crimson-soft: #fbecec;
  --slate: #334155;
  --radius: 10px;
  --shadow: 0 2px 8px rgba(18, 26, 36, 0.06);
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.56;
  -webkit-font-smoothing: antialiased;
}}
a {{ color: var(--accent); text-decoration: underline; word-break: break-word; }}
code {{
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.85em;
  background: var(--surface-alt);
  padding: 1px 5px;
  border-radius: 4px;
}}
.topbar {{
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(18, 26, 36, 0.96);
  color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.12);
  padding: 10px 16px;
}}
.topbar-inner {{
  max-width: 1240px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}}
.brand {{
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 0.96rem;
}}
.brand-tag {{
  background: #2a9d8f;
  color: #fff;
  font-size: 0.72rem;
  font-weight: 800;
  padding: 2px 8px;
  border-radius: 4px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}}
.nav-controls {{
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}}
.nav-links {{
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 0.82rem;
}}
.nav-links a {{ color: #dbe4ee; text-decoration: none; }}
.nav-links a:hover {{ color: #fff; text-decoration: underline; }}
.lang-btn {{
  background: #fff;
  color: #121a24;
  border: 0;
  border-radius: 6px;
  padding: 6px 12px;
  font-weight: 700;
  font-size: 0.84rem;
  cursor: pointer;
}}
.lang-btn:hover {{ background: #e6f0f8; }}

.container {{
  max-width: 1240px;
  margin: 0 auto;
  padding: 18px 16px 56px;
}}

.hero {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow);
  margin-bottom: 20px;
}}
.eyebrow {{
  font-size: 0.77rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent);
  margin-bottom: 6px;
}}
.hero h1 {{
  margin: 0 0 10px;
  font-size: clamp(1.28rem, 2.35vw, 1.88rem);
  line-height: 1.26;
}}
.hero-lead {{
  margin: 0 0 16px;
  color: var(--ink-muted);
  font-size: 0.95rem;
  max-width: 1040px;
}}
.hero-grid {{
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 16px;
}}
.hero-box {{
  border-radius: var(--radius);
  padding: 15px 16px;
  border: 1px solid var(--border);
}}
.hero-box-verified {{
  border-left: 5px solid var(--accent);
  background: #fafcfe;
}}
.hero-box-unanswered {{
  border-left: 5px solid var(--amber);
  background: #fffcf6;
}}
.hero-box h2 {{
  margin: 0 0 8px;
  font-size: 1.04rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}}
.hero-list {{
  margin: 0;
  padding-left: 18px;
  font-size: 0.88rem;
}}
.hero-list li {{ margin-bottom: 7px; }}

.misread-banner {{
  margin-top: 14px;
  background: var(--crimson-soft);
  border: 1px solid #e8b9ba;
  border-radius: 8px;
  padding: 12px 14px;
  font-size: 0.87rem;
  color: #5b1819;
}}
.misread-banner ul {{
  margin: 6px 0 0;
  padding-left: 18px;
}}
.misread-banner li {{ margin-bottom: 4px; }}

.badge {{
  display: inline-block;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 800;
  line-height: 1.25;
}}
.badge-accent {{ background: var(--accent-soft); color: var(--accent); border: 1px solid #bdd6ea; }}
.badge-teal {{ background: var(--teal-soft); color: var(--teal); border: 1px solid #a8dfd0; }}
.badge-amber {{ background: var(--amber-soft); color: var(--amber); border: 1px solid #f0cf93; }}
.badge-crimson {{ background: var(--crimson-soft); color: var(--crimson); border: 1px solid #e8b9ba; }}

.section {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow);
  margin-bottom: 20px;
}}
.section h2 {{
  margin: 0 0 6px;
  font-size: 1.22rem;
}}
.section-sub {{
  margin: 0 0 16px;
  color: var(--ink-muted);
  font-size: 0.9rem;
}}

/* Sudan 13-attribute Indicator Cards */
.ind-grid {{
  display: grid;
  gap: 14px;
}}
.ind-card {{
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 15px;
  background: #fff;
}}
.ind-head {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 10px;
  padding-bottom: 9px;
  border-bottom: 1px solid var(--surface-alt);
}}
.ind-title {{
  font-size: 1rem;
  font-weight: 800;
  margin: 0;
}}
.meta-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 14px;
  font-size: 0.85rem;
}}
.meta-item {{
  background: var(--surface-alt);
  padding: 8px 10px;
  border-radius: 6px;
}}
.meta-item-wide {{
  grid-column: 1 / -1;
}}
.meta-k {{
  font-weight: 800;
  font-size: 0.75rem;
  text-transform: uppercase;
  color: var(--slate);
  display: block;
  margin-bottom: 2px;
}}
.quote-callout {{
  background: #f3f7fb;
  border-left: 4px solid var(--accent);
  padding: 9px 12px;
  border-radius: 4px;
  font-size: 0.85rem;
  margin-top: 8px;
}}

/* Non-subtractive track charts */
.chart-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}}
.chart-panel {{
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px;
  background: #fafbfc;
}}
.chart-panel h3 {{ margin: 0 0 4px; font-size: 1rem; }}
.chart-note {{ font-size: 0.81rem; color: var(--ink-muted); margin: 0 0 10px; }}
.track-divider {{
  font-size: 0.76rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--accent);
  margin: 12px 0 6px;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
}}
.bar-row {{ margin-bottom: 9px; }}
.bar-meta {{
  display: flex;
  justify-content: space-between;
  font-size: 0.81rem;
  margin-bottom: 3px;
  gap: 8px;
}}
.bar-track {{
  height: 13px;
  background: #e3e8ef;
  border-radius: 7px;
  overflow: hidden;
}}
.bar-fill {{ height: 100%; border-radius: 7px; }}
.fill-cum {{ background: #164e78; }}
.fill-plan {{ background: #4a6fa5; }}
.fill-monthly {{ background: #1e6f5c; }}
.fill-needs {{ background: #b45309; }}

/* Two-country summary cards */
.country-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}}
.country-card {{
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 15px;
  background: #fff;
}}
.kpi-row {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin: 10px 0;
}}
.kpi-cell {{
  background: var(--surface-alt);
  border-radius: 6px;
  padding: 8px 9px;
}}
.kpi-cell small {{
  display: block;
  font-size: 0.72rem;
  color: var(--ink-muted);
}}
.kpi-cell strong {{
  font-size: 0.98rem;
}}

/* Matrix & edition differences */
.filter-bar {{
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 14px;
  align-items: center;
}}
.filter-btn {{
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--ink);
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.83rem;
  font-weight: 600;
  cursor: pointer;
}}
.filter-btn.active {{
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}}
.search-input {{
  flex: 1;
  min-width: 210px;
  padding: 7px 11px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 0.87rem;
}}
.matrix-list, .diff-list, .source-list {{
  display: grid;
  gap: 11px;
}}
.matrix-card, .diff-card {{
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px;
  background: #fff;
}}
.two-cols {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 9px;
  font-size: 0.86rem;
}}
.col-box {{
  background: var(--surface-alt);
  border-radius: 6px;
  padding: 10px 12px;
}}
.col-box-a {{ background: #eef4fa; border: 1px solid #cddded; }}
.col-box-b {{ background: #f5f7ef; border: 1px solid #d6dec2; }}
.col-title {{
  font-weight: 800;
  font-size: 0.76rem;
  text-transform: uppercase;
  color: var(--slate);
  margin-bottom: 4px;
}}
.cite-chips {{
  margin-top: 9px;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
  font-size: 0.78rem;
}}
.cite-chip {{
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid #bdd6ea;
  border-radius: 4px;
  padding: 2px 7px;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}}
.cite-chip:hover {{ background: #d0e4f5; }}

details.source-item {{
  border: 1px solid var(--border);
  border-radius: 8px;
  background: #fff;
  padding: 10px 14px;
}}
details.source-item[open] {{
  border-color: var(--accent);
  box-shadow: 0 0 0 2px rgba(22,78,120,0.1);
}}
details.source-item summary {{
  cursor: pointer;
  font-weight: 700;
  font-size: 0.91rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}}
.source-body {{
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid var(--border);
  font-size: 0.86rem;
  display: grid;
  gap: 5px;
}}
.footer {{
  text-align: center;
  color: var(--ink-muted);
  font-size: 0.81rem;
  margin-top: 24px;
}}

@media (max-width: 880px) {{
  .hero-grid, .meta-grid, .chart-grid, .country-grid, .two-cols {{
    grid-template-columns: 1fr;
  }}
  .kpi-row {{ grid-template-columns: 1fr 1fr; }}
  .hero, .section {{ padding: 14px; }}
}}
@media (max-width: 480px) {{
  .kpi-row {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <span class="brand-tag">ScopeCheck</span>
      <span id="ui-brand-title">Sudan Monthly Food Continuity &amp; Two-Country Scope Audit</span>
    </div>
    <div class="nav-controls">
      <nav class="nav-links">
        <a href="#top-findings" id="nav-top">Core Findings</a>
        <a href="#sudan-cards" id="nav-sudan">Sudan Indicator Cards</a>
        <a href="#visual-tracks" id="nav-tracks">Definition Tracks</a>
        <a href="#two-country" id="nav-countries">Sudan &amp; Afghanistan Scope</a>
        <a href="#editions" id="nav-editions">Edition &amp; Metric Notes</a>
        <a href="#sources" id="nav-sources">Primary Sources</a>
      </nav>
      <button type="button" class="lang-btn" id="lang-toggle" title="Switch display language / 切换显示语言">简体中文</button>
    </div>
  </div>
</header>

<main class="container">
  <!-- ABOVE THE FOLD: Verified Answer, Unanswerable Questions, and Common Misreadings -->
  <section class="hero" id="top-findings">
    <div class="eyebrow" id="hero-eyebrow">Official Indicator Verification · UN OCHA · WFP · Food Security Cluster · IPC</div>
    <h1 id="hero-title"></h1>
    <p class="hero-lead" id="hero-lead"></p>

    <div class="hero-grid">
      <div class="hero-box hero-box-verified" id="hero-verified-box"></div>
      <div class="hero-box hero-box-unanswered" id="hero-unanswered-box"></div>
    </div>

    <div class="misread-banner" id="hero-misread-box"></div>
  </section>

  <!-- SECTION 2: Sudan 13-Attribute Evidence Cards -->
  <section class="section" id="sudan-cards">
    <h2 id="sec-sdn-title"></h2>
    <p class="section-sub" id="sec-sdn-sub"></p>
    <div class="ind-grid" id="sudan-indicators-container"></div>
  </section>

  <!-- SECTION 3: Visual Definition Tracks (Non-Subtractive) -->
  <section class="section" id="visual-tracks">
    <h2 id="sec-tracks-title"></h2>
    <p class="section-sub" id="sec-tracks-sub"></p>
    <div class="chart-grid" id="tracks-charts-container"></div>
  </section>

  <!-- SECTION 4: Two-Country In-Table Reference & 7-Dimension Coverage Matrix -->
  <section class="section" id="two-country">
    <h2 id="sec-country-title"></h2>
    <p class="section-sub" id="sec-country-sub"></p>
    <div class="country-grid" id="country-cards-container"></div>
    <div class="filter-bar" id="matrix-filters"></div>
    <div class="matrix-list" id="matrix-container"></div>
  </section>

  <!-- SECTION 5: Neutral Edition, Scope & Metric-Definition Notes -->
  <section class="section" id="editions">
    <h2 id="sec-diff-title"></h2>
    <p class="section-sub" id="sec-diff-sub"></p>
    <div class="diff-list" id="differences-container"></div>
  </section>

  <!-- SECTION 6: Primary Official Source Explorer -->
  <section class="section" id="sources">
    <h2 id="sec-src-title"></h2>
    <p class="section-sub" id="sec-src-sub"></p>
    <div class="filter-bar">
      <button type="button" class="filter-btn active" data-src-filter="ALL" id="src-btn-all"></button>
      <button type="button" class="filter-btn" data-src-filter="LOCAL" id="src-btn-local"></button>
      <button type="button" class="filter-btn" data-src-filter="Sudan" id="src-btn-sdn"></button>
      <button type="button" class="filter-btn" data-src-filter="Afghanistan" id="src-btn-afg"></button>
      <button type="button" class="filter-btn" data-src-filter="Global" id="src-btn-glb"></button>
      <input type="search" class="search-input" id="src-search" aria-label="Search sources">
    </div>
    <div class="source-list" id="sources-container"></div>
  </section>

  <footer class="footer" id="footer-note"></footer>
</main>

<script id="scopecheck-data" type="application/json">{json_blob}</script>
<script>
(function() {{
  const DATA = JSON.parse(document.getElementById('scopecheck-data').textContent);
  let lang = (window.location.hash === '#zh' || new URLSearchParams(window.location.search).get('lang') === 'zh') ? 'zh' : 'en';
  let matrixCountry = 'ALL';
  let srcFilter = 'ALL';
  let srcQuery = '';

  const UI = {{
    en: {{
      brandTitle: 'Sudan Monthly Food Continuity & Two-Country Scope Audit',
      navTop: 'Core Findings',
      navSudan: 'Sudan Indicator Cards',
      navTracks: 'Definition Tracks',
      navCountries: 'Sudan & Afghanistan Scope',
      navEditions: 'Edition & Metric Notes',
      navSources: 'Primary Sources',
      toggleBtn: '简体中文',
      eyebrow: 'Official Indicator Verification · UN OCHA · WFP · Food Security Cluster · IPC',
      heroTitle: DATA.headline_en,
      heroLead: 'Can a full-year Food Security and Livelihoods (FSL) cumulative reach rate above 100% (<strong>17.6 million reached / 107%</strong> of the 16.5M target in Sudan in 2025) prove that people in severe need receive food every month? <strong>No.</strong> Primary UN methodology and cluster rules show that annual cumulative reach and monthly food coverage measure distinct statistical objects—while 2025 mid-year urgent targets and 2027 preliminary targets in Sudan and Afghanistan serve strictly as in-table cross-period references, not like-for-like cuts.',
      verifiedHeading: 'What Primary Official Records Prove',
      verifiedBadge: 'Directly Verified',
      verifiedBullets: [
        '<strong>OCHA / IASC Definition Rule (EXT-GLB-01):</strong> OCHA’s official Glossary states verbatim that <em>“People Reached”</em> counts those who received <em>“some form of assistance”</em> and, without extra data, <em>“says little about how long and how well this assistance covers the needs of the affected population.”</em>',
        '<strong>Food + Seeds/Veterinary Combination & Peak Formula (EXT-SDN-01, EXT-SDN-04):</strong> Sudan’s 2025 FSL plan (16.5M target) combined <strong>~8.4M</strong> for emergency food with <strong>~15.1M</strong> for agricultural livelihoods (seeds, livestock, fisheries, veterinary). On the cluster dashboard, Food reach takes the <em>maximum monthly headcount per organization per locality</em> (whether assisted in 1 month or 12), while Agriculture/Livelihoods sums per locality.',
        '<strong>Separate Monthly Cadence Indicators (EXT-GLB-02, EXT-SDN-02, EXT-SDN-05):</strong> OCHA’s GHO 2026 reports (8 Dec 2025, covering Jan–Nov 2025 submissions) state separately that <strong>3.5M out of 10M</strong> severely and extremely food-insecure people (FSL Severity Levels 4 & 5 = 10.20M) <em>“are receiving regular monthly food assistance”</em>. Independently, WFP’s 2025 Sudan Annual Country Report records <strong>12,064,333</strong> annual unique beneficiaries (<strong>9.9M</strong> in SO1 emergency food) alongside an <strong>average monthly reach of 4 million people every month</strong>.',
        '<strong>2025-June vs. 2027-Preliminary Tables (LOC-01, LOC-02):</strong> In both Sudan (13.84M vs. 14.20M) and Afghanistan (8.38M vs. 10.50M), June 2025 urgently prioritized targets and preliminary 2027 figures span changed intervention boundaries and preliminary plan stages—valid as an in-table reference only, never as a like-for-like cut or a drop in people actually assisted.'
      ],
      unansHeading: 'What Public Data Genuinely Cannot Answer',
      unansBadge: 'Unanswerable / Unobtained',
      misreadTitle: 'Most Common Misreadings & Editorial Guardrails (What Must Not Be Inferred):',
      misreadBullets: [
        '<strong>No subtraction or “false reporting” claims across reach indicators:</strong> 17.6M (annual cumulative food + seeds/vet vs. 16.5M target) and 3.5M (regular monthly food within 10M severe/extreme caseload) are both grounded in official records on different denominators and modalities—never subtract them to compute an “unassisted gap” or “shrinkage rate”, and never allege inflated reporting.',
        '<strong>No subtraction of population estimates (IPC 3+ or PiN minus Target):</strong> Seasonal IPC Phase 3+ estimates (e.g., Afghanistan 19.2M; Sudan Sep 2025 21.24M), annual sector PiN, and People Targeted have distinct definitions and cannot be subtracted to identify or count “excluded” individuals.',
        '<strong>No full-year vs. partial-year reach comparisons & no “global non-publication” claims:</strong> Full-year 2025 reach (12 months) cannot be compared against Jan–Sep 2026 reach (9 months) to claim an annual drop; files not obtained in this audit (where Humanitarian Action headers read <code>Unpublished</code> or environment fetches were restricted) are noted strictly as not obtained in this investigation.'
      ],
      sdnTitle: 'Sudan Key Figures: Item-by-Item Primary Definition & Continuity Cards',
      sdnSub: 'Every figure audited directly against official OCHA, WFP, Food Security Cluster, and IPC texts across 13 attributes (agency, title, direct URL, locator, publication date, observation window, geography, unit, numerator/denominator, modality, seed/input inclusion, deduplication, and verbatim continuity wording).',
      lblAgency: 'Agency & Publication Date',
      lblTitle: 'Official Document Title',
      lblUrl: 'Direct URL & Section / Cell',
      lblWindow: 'Observation Window & Geography',
      lblUnit: 'Statistical Unit & Seeds/Agri Inclusion',
      lblNum: 'Numerator Definition',
      lblDen: 'Denominator Definition',
      lblMod: 'Assistance Types & Deduplication Rule',
      lblCont: 'Verbatim Continuity Definition & Operational Meaning',
      lblGuard: 'Editorial Boundary',
      tracksTitle: 'Visualizing Separate Indicator Tracks (Definition Contrast Only — Non-Subtractive)',
      tracksSub: 'Bars on different definition tracks have different time windows, denominators, and modalities. Hover over any row to inspect its exact scope; never subtract across tracks.',
      countryTitle: 'Two-Country 2025–2027 Planning Scope & 7-Dimension Coverage Matrix',
      countrySub: 'Sudan and Afghanistan June 2025 urgent subsets vs. preliminary 2027 figures (in-table reference only), followed by the 7-dimension verification matrix.',
      filterAll: 'All Countries (14)',
      filterSdn: 'Sudan (7)',
      filterAfg: 'Afghanistan (7)',
      col25: '2025 & Mid-2025 Urgent Baseline Definition',
      col27: '2026 Reset & Preliminary 2027 Definition',
      diffTitle: 'Side-by-Side Metric, Scope & Edition Differences Across Pages and Workbooks',
      diffSub: 'Neutral documentation of indicator-definition, geographic-scope, base-year, and cut-off vintage differences across OCHA webpages and GHO spreadsheets.',
      sideA: 'Record / Workbook A',
      sideB: 'Record / Webpage B',
      srcTitle: 'Primary Official Source Directory (22 Directly Verified Records)',
      srcSub: 'Click any entry to inspect exact title, agency, publication date, validity period, direct URL, sheet/cell or section locator, redistribution license, and summary.',
      srcAll: 'All (22)',
      srcLocal: 'Local CC-BY Workbooks (7)',
      srcSdn: 'Sudan Official Records (6)',
      srcAfg: 'Afghanistan Official Records (5)',
      srcGlb: 'Global / Cross-Cutting (4)',
      searchPh: 'Search source ID, title, URL, cell reference, or keyword...',
      footer: 'ScopeCheck Revised Offline Verification Report · Built strictly from SHA-256 verified OCHA CC-BY 4.0 datasets and directly verified UN primary texts · 2026-12-22'
    }},
    zh: {{
      brandTitle: '苏丹月度口粮持续性与双国跨期口径核查终稿',
      navTop: '首屏结论与盲区',
      navSudan: '苏丹指标核查卡',
      navTracks: '分轨口径图解',
      navCountries: '苏丹与阿富汗范围',
      navEditions: '跨表口径与版次说明',
      navSources: '原始出处定位',
      toggleBtn: 'English',
      eyebrow: '联合国官方指标核查 · OCHA · 世粮署 WFP · 粮食安全集群 · IPC',
      heroTitle: DATA.headline_zh,
      heroLead: '苏丹 2025 年全年粮食安全与生计（FSL）部门累计触达率超过 100%（<strong>累计触达 1,760 万人 / 达 1,650 万目标的 107%</strong>），能否证明有严重需求的人群每个月都能收到食物？<strong>不能证明。</strong>联合国官方方法论与集群核算公式证实，“年度累计触达”与“按月经常性口粮覆盖”统计的是完全不同的对象；同时，苏丹和阿富汗 2025 年 6 月紧急优先目标与 2027 年初步完整目标仅作表内对照，非同口径削减。',
      verifiedHeading: '已核实原文能够证明的核心事实',
      verifiedBadge: '原文直核证实',
      verifiedBullets: [
        '<strong>OCHA / IASC 官方定义（EXT-GLB-01）：</strong>OCHA 官方术语表明文规定，<em>“触达人数（People Reached）”</em>指收到过某种形式援助的人，<em>“在没有额外信息的情况下，该数字几乎不能说明援助持续了多久、以及在多大程度上满足了受影响人群的需求”</em>。',
        '<strong>食物与种子/兽医合并统计及“单月峰值”去重公式（EXT-SDN-01、EXT-SDN-04）：</strong>苏丹 2025 年 FSL 计划（目标 1,650 万）合并了<strong>约 840 万应急食物</strong>与<strong>约 1,510 万应急农业生计（种子、畜牧、渔业、兽医）</strong>。按集群看板原文公式，食物援助取<em>“每个机构在每个地方的单月触达最大值”</em>（无论全年发 1 个月还是 12 个月均按峰值计），农业生计按地方求和并入总数。',
        '<strong>独立的月度频率指标对照（EXT-GLB-02、EXT-SDN-02、EXT-SDN-05）：</strong>OCHA 2025 年 12 月 8 日发布的 GHO 2026 报告（涵盖 2025 年 1–11 月国别集群数据）另行指出，全苏丹 <strong>1,000 万</strong>严重和极端粮食不安全人口（对应集群严重度 4–5 级 1,020 万人）中有 <strong>350 万人</strong><em>“正在获得经常性月度食物援助”</em>；WFP《2025 苏丹年度国别报告》则记录全年去重受援 <strong>12,064,333 人</strong>（SO1 救生应急食物 <strong>990 万人</strong>），同年<strong>月均触达为每月 400 万人</strong>。',
        '<strong>苏丹与阿富汗 2025 年中 vs 2027 初步数字（LOC-01、LOC-02）：</strong>苏丹（1,384 万 vs 1,420 万）与阿富汗（838 万 vs 1,050 万）两表跨越了活动边界调整（生计与韧性活动向发展框架过渡）且 2027 属初步汇总数，仅作表内对照，绝非同口径削减或实际获援人数减少。'
      ],
      unansHeading: '现有公开数据真正不能回答的问题',
      unansBadge: '公开数据盲区 / 未取得',
      misreadTitle: '最容易误读之处与报道红线（严禁作出的推论）：',
      misreadBullets: [
        '<strong>仅作指标释义对照，严禁相减算“落差”或控诉“虚报”：</strong>1,760 万（107% 年度粮农合并累计）与 350 万（1,000 万极重度群体中的经常性月度口粮）各自符合其官方定义，分母、时段与援助构成均不同——不可相减计算“未获援人数”或“覆盖缩水率”，更不能定性为数据虚报。',
        '<strong>严禁从人群估计相减识别“被排除人群”：</strong>阿富汗季节性 IPC 3+ 估计（1,920 万）、年度部门需求 PIN（1,357 万）与目标（797 万），以及苏丹 PIN 与目标各有定义，不得用 IPC 减 PIN 或 PIN 减目标来声称多少人“被排除或转入发展框架”，亦不得把单一政策或分母变动写成全部差额原因。',
        '<strong>严禁拿全年累计比部分年度触达、不把未取得原件等同于全球未公开：</strong>不得拿 2025 全年触达（12 个月）对比 2026 前 9 个月触达断言下滑；不得把网页与表格的口径/版次差异直接称为“官方错误”；对计划页标注 <code>Unpublished</code> 或因环境限制未获取的分地区表，仅说明“本次调查未取得”。'
      ],
      sdnTitle: '苏丹核心指标逐项证据卡（13 项原始要素逐一定位）',
      sdnSub: '逐一把草稿涉及数字及新核实的 WFP/集群/IPC 权威指标对应到机构、标题、直接网址、章节/单元格、发布日期、观测起止日、地理范围、统计单位、分子分母、援助类型、是否含种子农资、去重方式与持续性英文原文定义。',
      lblAgency: '发布机构与发布日期',
      lblTitle: '官方原件真实标题',
      lblUrl: '直接网址与章节 / 单元格定位',
      lblWindow: '观测起止日与地理范围',
      lblUnit: '统计单位与是否含种子农资',
      lblNum: '分子定义',
      lblDen: '分母定义',
      lblMod: '援助类型与去重计算方式',
      lblCont: '持续性英文原文定义与核查释义',
      lblGuard: '指标使用边界',
      tracksTitle: '分轨指标释义图解（不同统计轨道严禁跨轨相减）',
      tracksSub: '不同统计轨道对应不同时间窗口、分母与援助类型。悬停可查看完整口径提示；仅作释义对照，不作跨轨加减。',
      countryTitle: '苏丹与阿富汗 2025–2027 表内对照及七维口径覆盖矩阵',
      countrySub: '明确区分 2025 年期中紧急优先子集与 2027 年初步目标的制度背景，按国家逐项展示七大核查维度。',
      filterAll: '全部国家 (14)',
      filterSdn: '苏丹 (7)',
      filterAfg: '阿富汗 (7)',
      col25: '2025 全年及年中紧急优先基期定义',
      col27: '2026 边界调整与 2027 初步计划定义',
      diffTitle: '公开网页与官方工作簿的指标口径、地理范围及版次差异对照',
      diffSub: '中立并列展示不同官方页面与工作簿在统计口径、区域剔除规则、对比基期及截至时点上的差异（不作“官方错误”定性）。',
      sideA: '官方记录 / 工作簿 A',
      sideB: '官方记录 / 公开网页 B',
      srcTitle: '原始出处定位目录（22 份全文/单元格直核记录）',
      srcSub: '点击任一条目查看完整标题、机构、发布日期、有效期、直接网址、章节或单元格定位、再分发许可与双语摘要。',
      srcAll: '全部记录 (22)',
      srcLocal: '本地 CC-BY 工作簿 (7)',
      srcSdn: '苏丹官方原件 (6)',
      srcAfg: '阿富汗官方原件 (5)',
      srcGlb: '全球方法论与综述 (4)',
      searchPh: '搜索来源编号、标题、网址、单元格或关键词…',
      footer: 'ScopeCheck 退修终稿离线双语报告 · 严格基于 SHA-256 校验的 OCHA CC-BY 4.0 工作簿与全文核实的联合国官方公开文献构建 · 2026-12-22'
    }}
  }};

  function esc(s) {{
    const d = document.createElement('div');
    d.textContent = s == null ? '' : String(s);
    return d.innerHTML;
  }}

  function fmt(n) {{
    if (n === null || n === undefined || n === '') return '—';
    return Number(n).toLocaleString('en-US');
  }}

  function fmtM(n) {{
    return (Number(n) / 1e6).toFixed(2) + 'M';
  }}

  window.jumpToSource = function(id) {{
    srcFilter = 'ALL';
    srcQuery = '';
    document.getElementById('src-search').value = '';
    renderSources();
    const el = document.getElementById('src-' + id);
    if (el) {{
      el.open = true;
      el.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
    }}
  }};

  function renderHero() {{
    const u = UI[lang];
    document.getElementById('hero-eyebrow').textContent = u.eyebrow;
    document.getElementById('hero-title').textContent = u.heroTitle;
    document.getElementById('hero-lead').innerHTML = u.heroLead;

    const vBullets = u.verifiedBullets.map(b => `<li>${{b}}</li>`).join('');
    document.getElementById('hero-verified-box').innerHTML = `
      <h2><span>${{esc(u.verifiedHeading)}}</span><span class="badge badge-accent">${{esc(u.verifiedBadge)}}</span></h2>
      <ul class="hero-list">${{vBullets}}</ul>
    `;

    const uItems = DATA.unanswered_questions.map(q => `
      <li>
        <strong>${{esc(lang === 'zh' ? q.title_zh : q.title_en)}}</strong><br>
        <span>${{esc(lang === 'zh' ? q.detail_zh : q.detail_en)}}</span>
      </li>
    `).join('');
    document.getElementById('hero-unanswered-box').innerHTML = `
      <h2><span>${{esc(u.unansHeading)}}</span><span class="badge badge-amber">${{esc(u.unansBadge)}}</span></h2>
      <ul class="hero-list">${{uItems}}</ul>
    `;

    const mBullets = u.misreadBullets.map(b => `<li>${{b}}</li>`).join('');
    document.getElementById('hero-misread-box').innerHTML = `
      <strong>${{esc(u.misreadTitle)}}</strong>
      <ul>${{mBullets}}</ul>
    `;
  }}

  function renderSudanCards() {{
    const u = UI[lang];
    document.getElementById('sec-sdn-title').textContent = u.sdnTitle;
    document.getElementById('sec-sdn-sub').textContent = u.sdnSub;

    document.getElementById('sudan-indicators-container').innerHTML = DATA.sudan_indicators.map(ind => {{
      const title = lang === 'zh' ? ind.figure_label_zh : ind.figure_label_en;
      const num = lang === 'zh' ? ind.numerator_definition_zh : ind.numerator_definition_en;
      const den = lang === 'zh' ? ind.denominator_definition_zh : ind.denominator_definition_en;
      const ast = lang === 'zh' ? ind.assistance_types_zh : ind.assistance_types_en;
      const ded = lang === 'zh' ? ind.deduplication_method_zh : ind.deduplication_method_en;
      const seeds = lang === 'zh' ? ind.includes_seeds_agri_zh : ind.includes_seeds_agri;
      const guard = lang === 'zh' ? ind.allowed_use_zh : ind.allowed_use_en;
      const extraUrls = ind.secondary_urls ? ind.secondary_urls.split(';').map(x => x.trim()).filter(Boolean) : [];
      const urlLinks = [ind.direct_url].concat(extraUrls).map(url =>
        `<a href="${{esc(url)}}" target="_blank" rel="noopener noreferrer">${{esc(url)}}</a>`
      ).join(' · ');

      return `
        <article class="ind-card" id="${{esc(ind.indicator_id)}}">
          <div class="ind-head">
            <h3 class="ind-title"><span class="badge badge-accent">${{esc(ind.indicator_id)}}</span> ${{esc(title)}}</h3>
            <span class="badge badge-teal">${{esc(ind.observation_start)}} → ${{esc(ind.observation_end)}}</span>
          </div>
          <div class="meta-grid">
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblAgency)}}</span>
              <div>${{esc(ind.agency)}} · <code>${{esc(ind.publication_date)}}</code></div>
            </div>
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblTitle)}}</span>
              <div>${{esc(ind.exact_title)}}</div>
            </div>
            <div class="meta-item meta-item-wide">
              <span class="meta-k">${{esc(u.lblUrl)}}</span>
              <div>${{urlLinks}}<br><code>${{esc(ind.section_or_cell)}}</code></div>
            </div>
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblWindow)}}</span>
              <div><code>${{esc(ind.observation_start)}}</code> – <code>${{esc(ind.observation_end)}}</code><br>${{esc(ind.geographic_scope)}}</div>
            </div>
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblUnit)}}</span>
              <div><strong>${{esc(ind.statistical_unit)}}</strong><br>${{esc(seeds)}}</div>
            </div>
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblNum)}}</span>
              <div>${{esc(num)}}</div>
            </div>
            <div class="meta-item">
              <span class="meta-k">${{esc(u.lblDen)}}</span>
              <div>${{esc(den)}}</div>
            </div>
            <div class="meta-item meta-item-wide">
              <span class="meta-k">${{esc(u.lblMod)}}</span>
              <div><strong>${{lang === 'zh' ? '援助类型：' : 'Modality: '}}</strong>${{esc(ast)}}<br><strong>${{lang === 'zh' ? '去重规则：' : 'Deduplication: '}}</strong>${{esc(ded)}}</div>
            </div>
          </div>
          <div class="quote-callout">
            <span class="meta-k">${{esc(u.lblCont)}}</span>
            <div><code>${{esc(ind.continuity_verbatim_en)}}</code></div>
            <div style="margin-top:4px;">${{esc(ind.continuity_explanation_zh)}}</div>
            <div style="margin-top:5px;color:var(--crimson);font-weight:700;">${{esc(u.lblGuard)}}: ${{esc(guard)}}</div>
          </div>
        </article>
      `;
    }}).join('');
  }}

  function renderTracks() {{
    const u = UI[lang];
    document.getElementById('sec-tracks-title').textContent = u.tracksTitle;
    document.getElementById('sec-tracks-sub').textContent = u.tracksSub;

    const sdnGroups = [
      {{
        header_en: 'Track A · 2025 Annual Needs & Planning Envelopes (Not Monthly Delivery)',
        header_zh: '轨道 A · 2025 年度需求与事前计划上限（非月度实际发放）',
        rows: [
          {{ label_en: '2025 FSL Sector PiN (IPC 3+ excl. refugees)', label_zh: '2025 粮农集群需求 PiN（不含难民）', val: 25100000, max: 29000000, cls: 'fill-needs', note: '25.10M', tip_en: 'Annual sector People in Need (Plan 1220 §3.3)', tip_zh: '年度部门需求人口 PiN（Plan 1220 第3.3章）' }},
          {{ label_en: '2025 FSL Full Target (~15.1M agri + ~8.4M food)', label_zh: '2025 粮农全年目标（含约1,510万农业生计+约840万食物）', val: 16459354, max: 29000000, cls: 'fill-plan', note: '16.46M', tip_en: 'Combined food and agricultural livelihoods target (2025_6!C179)', tip_zh: '合并应急食物与农业生计的全年目标（2025_6!C179）' }},
          {{ label_en: '↳ Planned Emergency Agricultural Livelihoods sub-target', label_zh: '↳ 其中：计划应急农业生计子目标（种子/畜牧/兽医）', val: 15100000, max: 29000000, cls: 'fill-plan', note: '~15.10M', tip_en: 'Seasonal agricultural/livestock inputs sub-target (Plan 1220 §3.3)', tip_zh: '季节性农业畜牧投入子目标（Plan 1220 第3.3章）' }},
          {{ label_en: '↳ Planned Emergency Food Assistance sub-target', label_zh: '↳ 其中：计划应急食物援助子目标（全量/七折/半量口粮等）', val: 8400000, max: 29000000, cls: 'fill-plan', note: '~8.40M', tip_en: 'Emergency food assistance sub-target within 16.5M envelope (Plan 1220 §3.3)', tip_zh: '1,650万总盘子内的应急食物子目标（Plan 1220 第3.3章）' }}
        ]
      }},
      {{
        header_en: 'Track B · 2025 Annual At-Least-Once Cumulative Reach (Jan–Dec 2025)',
        header_zh: '轨道 B · 2025 全年“至少一次/分机构单月峰值”累计触达（1–12月）',
        rows: [
          {{ label_en: '2025 FSL Cluster Cumulative Reach (food + seeds/vet; 107% of target)', label_zh: '2025 粮农集群全年累计触达（合并食物与种子/兽医；达目标107%）', val: 17600000, max: 29000000, cls: 'fill-cum', note: '17.60M (107%)', tip_en: 'Max per org per locality (food) + sum per locality (agri); does not measure monthly continuity', tip_zh: '食物取机构×地方单月峰值+农资按地方加总；不代表跨月连续领粮' }},
          {{ label_en: '2025 WFP Annual Unique Beneficiaries (all CSP activities)', label_zh: '2025 世粮署（WFP）全年去重受援总人数（全活动）', val: 12064333, max: 29000000, cls: 'fill-cum', note: '12.06M', tip_en: 'WFP ACR 2025 deduplicated yearly total across all activities', tip_zh: 'WFP 2025年报跨活动去重后的全年受援人数' }},
          {{ label_en: '↳ 2025 WFP SO1 Emergency Food Annual Unique Beneficiaries', label_zh: '↳ 其中：WFP 战略成果1（救生应急食物）全年去重人数', val: 9900000, max: 29000000, cls: 'fill-cum', note: '9.90M', tip_en: 'WFP ACR 2025 SO1 life-saving emergency food yearly unique reach', tip_zh: 'WFP 2025年报 SO1 救生应急食物全年去重人数' }}
        ]
      }},
      {{
        header_en: 'Track C · Monthly Delivery Cadence Metrics (Distinct Scope — Do Not Subtract From Track B)',
        header_zh: '轨道 C · 月度发放频率指标（独立口径——严禁与轨道 B 相减）',
        rows: [
          {{ label_en: '2025 WFP Average Monthly Reach (across 2025)', label_zh: '2025 世粮署（WFP）月均触达人数（每月平均）', val: 4000000, max: 29000000, cls: 'fill-monthly', note: '4.00M / mo', tip_en: 'WFP ACR 2025 average monthly reach (4M people every month in 2025)', tip_zh: 'WFP 2025年报披露的月均触达规模（每月400万人）' }},
          {{ label_en: 'GHO 2026 Report: Receiving Regular Monthly Food (within 10M severe/extreme)', label_zh: 'GHO 2026 报告：1,000万极重度群体中获经常性月度食物援助人数', val: 3500000, max: 29000000, cls: 'fill-monthly', note: '3.50M (of 10M)', tip_en: 'OCHA GHO 2026 (8 Dec 2025): 3.5M out of 10M severely & extremely food insecure', tip_zh: 'OCHA GHO 2026（2025-12-08）：1,000万严重和极端饥饿人口中350万获经常性月度口粮' }}
        ]
      }}
    ];

    const scopeGroups = [
      {{
        header_en: 'Sudan In-Table Planning Reference (Scope Reset in 2026: Livelihoods Shifted Out)',
        header_zh: '苏丹跨期表内对照（2026年起剥离生计支持并收紧地方纳入边界）',
        rows: [
          {{ label_en: 'June 2025 Urgent FSL Subset (+1.80M urgent standalone MPC in 2025_6)', label_zh: '2025年6月紧急优先FSL（同年表内另有180万紧急单列MPC）', val: 14200000, max: 25000000, cls: 'fill-plan', note: '14.20M (+1.80M MPC)', tip_en: 'In-table mid-2025 urgent subset from pre-Reset mixed food+livelihoods plan', tip_zh: '重置前粮农混合计划下的2025年6月紧急优先子集' }},
          {{ label_en: '2026 Post-Reset FSL Target (out of 28.9M FSL PiN; livelihoods shifted)', label_zh: '2026 边界重置后FSL目标（对应2,890万PiN；生计转交发展框架）', val: 11400000, max: 25000000, cls: 'fill-plan', note: '11.40M ($644.9M)', tip_en: '2026 HNRP FSL target after strict Severity 4-5 & livelihood boundary reset', tip_zh: '2026 HNRP 剥离生计并限定4-5级地方后的FSL目标' }},
          {{ label_en: '2027 Preliminary Food Target (10.19M prioritized; +2.85M MPCA = 13.84M)', label_zh: '2027 初步粮食目标（优先1,019万；表内加285万MPCA为1,384万）', val: 10990764, max: 25000000, cls: 'fill-cum', note: '10.99M ($734.7M)', tip_en: 'Preliminary 2027 Food Security target; national HNRP target is 23.27M', tip_zh: '2027初步粮食安全目标（全国HNRP总目标升至2,327万）' }}
        ]
      }},
      {{
        header_en: 'Afghanistan Separate Indicators & In-Table Planning Reference (Do Not Subtract IPC - PiN)',
        header_zh: '阿富汗独立指标与跨期表内对照（IPC季节估计与年度PiN/目标不可相减）',
        rows: [
          {{ label_en: '2027 Projected Acute Food Insecurity (IPC Phase 3+, incl. 5M Emergency)', label_zh: '2027 预计急性粮食不安全（IPC 3+季节评估，含500万紧急饥饿）', val: 19200000, max: 25000000, cls: 'fill-needs', note: '19.20M (IPC 3+)', tip_en: 'IPC acute food insecurity projection (distinct methodology from HNRP PiN)', tip_zh: 'IPC急性粮食不安全评估（与HNRP部门PiN定义不同，不可相减）' }},
          {{ label_en: '2027 Preliminary HNRP Food Security PiN (narrower SO1/SO2 shock scope)', label_zh: '2027 初步人道粮食安全PiN（聚焦SO1/SO2、限制SO3的更窄冲击范围）', val: 13568706, max: 25000000, cls: 'fill-needs', note: '13.57M (Food PiN)', tip_en: 'Preliminary 2027 Food Security PiN (2027_0.xlsx!C3)', tip_zh: '2027初步粮食安全部门需求PiN（2027_0.xlsx!C3）' }},
          {{ label_en: 'June 2025 Urgent Food Target (145/401 priority districts; 2025 reach: 10.5M)', label_zh: '2025年6月紧急粮食目标（145/401优先县；2025全年去重触达1,050万）', val: 10500000, max: 25000000, cls: 'fill-plan', note: '10.50M (2025_6!D4)', tip_en: 'Mid-2025 urgent Food Security subset (2025_6.xlsx!D4)', tip_zh: '2025年6月紧急优先粮食目标（2025_6.xlsx!D4）' }},
          {{ label_en: '2027 Preliminary Food Target (5.77M prioritized; +0.41M MPCA = 8.38M)', label_zh: '2027 初步粮食目标（优先577万；表内加41.3万MPCA为838万）', val: 7967189, max: 25000000, cls: 'fill-cum', note: '7.97M ($673.0M)', tip_en: 'Preliminary 2027 Food Security target as of 30 Nov 2026 (2027_0.xlsx!D3)', tip_zh: '截至2026年11月30日的2027初步粮食安全目标（2027_0.xlsx!D3）' }}
        ]
      }}
    ];

    function buildPanel(titleEn, titleZh, noteEn, noteZh, groups) {{
      const gHtml = groups.map(g => {{
        const rHtml = g.rows.map(r => {{
          const pct = Math.max(3, Math.min(100, (r.val / r.max) * 100)).toFixed(1);
          const tip = lang === 'zh' ? r.tip_zh : r.tip_en;
          return `
            <div class="bar-row" title="${{esc(tip)}}">
              <div class="bar-meta">
                <span>${{esc(lang === 'zh' ? r.label_zh : r.label_en)}}</span>
                <strong>${{esc(r.note)}}</strong>
              </div>
              <div class="bar-track"><div class="bar-fill ${{r.cls}}" style="width:${{pct}}%"></div></div>
            </div>
          `;
        }}).join('');
        return `<div class="track-divider">${{esc(lang === 'zh' ? g.header_zh : g.header_en)}}</div>${{rHtml}}`;
      }}).join('');
      return `
        <div class="chart-panel">
          <h3>${{esc(lang === 'zh' ? titleZh : titleEn)}}</h3>
          <p class="chart-note">${{esc(lang === 'zh' ? noteZh : noteEn)}}</p>
          ${{gHtml}}
        </div>
      `;
    }}

    document.getElementById('tracks-charts-container').innerHTML =
      buildPanel(
        'Sudan 2025: Annual Cumulative vs. Monthly Cadence Tracks',
        '苏丹 2025：年度累计触达轨道 vs 月度经常性发放轨道',
        'Scale: 0–29M. Tracks A, B, and C measure distinct statistical objects and cannot be subtracted.',
        '标尺：0–2,900万人。轨道 A、B、C 统计定义不同，仅作释义对照，严禁相减。',
        sdnGroups
      ) +
      buildPanel(
        'Sudan & Afghanistan: Cross-Period Planning Reference (Non-Comparable Scopes)',
        '苏丹与阿富汗：跨期计划表内对照（边界已变，非同口径削减）',
        'Scale: 0–25M. Preliminary 2027 figures reflect revised boundaries and non-finalized GHO tables.',
        '标尺：0–2,500万人。2027初步数字反映调整后的响应边界与未定稿汇总表，不可作同口径削减或人群相减。',
        scopeGroups
      );
  }}

  function renderCountriesAndMatrix() {{
    const u = UI[lang];
    document.getElementById('sec-country-title').textContent = u.countryTitle;
    document.getElementById('sec-country-sub').textContent = u.countrySub;

    document.getElementById('country-cards-container').innerHTML = DATA.country_comparison.map(c => {{
      const name = lang === 'zh' ? c.country_zh + ' (' + c.country + ')' : c.country;
      const badge = lang === 'zh' ? c.badge_zh : c.badge_en;
      const finding = lang === 'zh' ? c.core_finding_zh : c.core_finding_en;
      const counter = lang === 'zh' ? c.strongest_counterexample_zh : c.strongest_counterexample_en;
      const guard = lang === 'zh' ? c.guardrails_zh : c.guardrails_en;
      const subStat = lang === 'zh' ? c.subnational_status_zh : c.subnational_status_en;

      return `
        <article class="country-card">
          <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:center;">
            <h3 style="margin:0;font-size:1.1rem;">${{esc(name)}}</h3>
            <span class="badge badge-amber">${{esc(badge)}}</span>
          </div>
          <div class="kpi-row">
            <div class="kpi-cell">
              <small>${{lang === 'zh' ? '2025年6月紧急粮食目标' : 'June 2025 Urgent Food'}}</small>
              <strong>${{fmtM(c.food_2025_june_urgent)}}</strong>
            </div>
            <div class="kpi-cell">
              <small>${{lang === 'zh' ? '2027初步粮食目标(单列)' : '2027 Prelim Food Target'}}</small>
              <strong>${{fmtM(c.food_2027_targeted)}}</strong>
            </div>
            <div class="kpi-cell">
              <small>${{lang === 'zh' ? '2027表内粮食+100% MPCA' : '2027 In-Table Food+MPCA'}}</small>
              <strong>${{fmtM(c.food_plus_100pct_mpca_2027)}}</strong>
            </div>
          </div>
          <p style="font-size:0.86rem;margin:8px 0;"><strong>${{lang === 'zh' ? '核心核查结论：' : 'Verified Scope Finding: '}}</strong>${{esc(finding)}}</p>
          <p style="font-size:0.85rem;margin:8px 0;background:var(--surface-alt);padding:8px 10px;border-radius:6px;"><strong>${{lang === 'zh' ? '同年度实证反例：' : 'Same-Year Empirical Counterexample: '}}</strong>${{esc(counter)}}</p>
          <p style="font-size:0.84rem;margin:8px 0;color:var(--ink-muted);"><strong>${{lang === 'zh' ? '分地区表获取情况：' : 'Subnational Table Status: '}}</strong>${{esc(subStat)}}</p>
          <p style="font-size:0.84rem;margin:8px 0 0;color:var(--crimson);"><strong>${{lang === 'zh' ? '编辑红线：' : 'Editorial Guardrails: '}}</strong>${{esc(guard)}}</p>
        </article>
      `;
    }}).join('');

    document.getElementById('matrix-filters').innerHTML = `
      <button type="button" class="filter-btn ${{matrixCountry === 'ALL' ? 'active' : ''}}" data-m-country="ALL">${{esc(u.filterAll)}}</button>
      <button type="button" class="filter-btn ${{matrixCountry === 'Sudan' ? 'active' : ''}}" data-m-country="Sudan">${{esc(u.filterSdn)}}</button>
      <button type="button" class="filter-btn ${{matrixCountry === 'Afghanistan' ? 'active' : ''}}" data-m-country="Afghanistan">${{esc(u.filterAfg)}}</button>
    `;
    document.querySelectorAll('[data-m-country]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        matrixCountry = btn.getAttribute('data-m-country');
        renderCountriesAndMatrix();
      }});
    }});

    const rows = DATA.coverage_matrix.filter(r => matrixCountry === 'ALL' || r.country === matrixCountry);
    document.getElementById('matrix-container').innerHTML = rows.map(r => {{
      const cName = lang === 'zh' ? (r.country === 'Sudan' ? '苏丹' : '阿富汗') : r.country;
      const dim = lang === 'zh' ? r.dimension_zh : r.dimension_en;
      const b25 = lang === 'zh' ? r.baseline_2025_zh : r.baseline_2025_en;
      const c27 = lang === 'zh' ? r.comparison_2026_2027_zh : r.comparison_2026_2027_en;
      const chips = r.evidence_ids.split(';').map(x => x.trim()).filter(Boolean).map(id =>
        `<a href="#src-${{esc(id)}}" class="cite-chip" onclick="jumpToSource('${{esc(id)}}');return false;">${{esc(id)}}</a>`
      ).join('');
      return `
        <div class="matrix-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
            <div><span class="badge badge-accent">${{esc(cName)}}</span> <strong style="margin-left:6px;">${{esc(dim)}}</strong></div>
            <code>${{esc(r.audit_finding)}}</code>
          </div>
          <div class="two-cols">
            <div class="col-box">
              <div class="col-title">${{esc(u.col25)}}</div>
              <div>${{esc(b25)}}</div>
            </div>
            <div class="col-box">
              <div class="col-title">${{esc(u.col27)}}</div>
              <div>${{esc(c27)}}</div>
            </div>
          </div>
          <div class="cite-chips">
            <span>${{lang === 'zh' ? '核实出处：' : 'Verified Sources:'}}</span>
            ${{chips}}
          </div>
        </div>
      `;
    }}).join('');
  }}

  function renderDifferences() {{
    const u = UI[lang];
    document.getElementById('sec-diff-title').textContent = u.diffTitle;
    document.getElementById('sec-diff-sub').textContent = u.diffSub;

    document.getElementById('differences-container').innerHTML = DATA.edition_differences.map(d => {{
      const cName = lang === 'zh' ? (d.country === 'Sudan' ? '苏丹' : '阿富汗') : d.country;
      const topic = lang === 'zh' ? d.topic_zh : d.topic_en;
      const note = lang === 'zh' ? d.neutral_explanation_zh : d.neutral_explanation_en;
      return `
        <div class="diff-card">
          <div>
            <span class="badge badge-amber">${{esc(d.diff_id)}}</span>
            <span class="badge badge-accent" style="margin-left:4px;">${{esc(cName)}}</span>
            <strong style="margin-left:6px;">${{esc(topic)}}</strong>
          </div>
          <div class="two-cols">
            <div class="col-box col-box-a">
              <div class="col-title">${{esc(u.sideA)}}</div>
              <div style="font-size:0.8rem;color:var(--ink-muted);">${{esc(d.workbook_or_table_a_ref)}}</div>
              <div style="margin-top:4px;font-weight:700;">${{esc(d.workbook_or_table_a_val)}}</div>
            </div>
            <div class="col-box col-box-b">
              <div class="col-title">${{esc(u.sideB)}}</div>
              <div style="font-size:0.8rem;color:var(--ink-muted);">${{esc(d.webpage_or_table_b_ref)}}</div>
              <div style="margin-top:4px;font-weight:700;">${{esc(d.webpage_or_table_b_val)}}</div>
            </div>
          </div>
          <div style="margin-top:8px;font-size:0.86rem;color:var(--ink-muted);"><strong>${{lang === 'zh' ? '口径与版次说明：' : 'Scope & Vintage Note: '}}</strong>${{esc(note)}}</div>
        </div>
      `;
    }}).join('');
  }}

  function renderSources() {{
    const q = srcQuery.trim().toLowerCase();
    const filtered = DATA.source_catalog.filter(s => {{
      if (srcFilter === 'LOCAL' && !s.source_id.startsWith('LOC-')) return false;
      if (srcFilter === 'Sudan' && s.country_scope !== 'Sudan') return false;
      if (srcFilter === 'Afghanistan' && s.country_scope !== 'Afghanistan') return false;
      if (srcFilter === 'Global' && !s.source_id.startsWith('EXT-GLB-')) return false;
      if (!q) return true;
      const hay = [
        s.source_id, s.exact_title, s.issuing_agency, s.publication_date,
        s.validity_period, s.public_url, s.locator_ref, s.paraphrase_en, s.paraphrase_zh
      ].join(' ').toLowerCase();
      return hay.includes(q);
    }});

    document.querySelectorAll('[data-src-filter]').forEach(btn => {{
      btn.classList.toggle('active', btn.getAttribute('data-src-filter') === srcFilter);
    }});

    document.getElementById('sources-container').innerHTML = filtered.map(s => {{
      const summary = lang === 'zh' ? s.paraphrase_zh : s.paraphrase_en;
      const isLocal = s.source_id.startsWith('LOC-');
      return `
        <details class="source-item" id="src-${{esc(s.source_id)}}">
          <summary>
            <span><span class="badge ${{isLocal ? 'badge-teal' : 'badge-accent'}}">${{esc(s.source_id)}}</span> ${{esc(s.exact_title)}}</span>
            <span style="font-size:0.8rem;color:var(--ink-muted);font-weight:500;">${{esc(s.publication_date)}} · ${{esc(s.country_scope)}}</span>
          </summary>
          <div class="source-body">
            <div><strong>${{lang === 'zh' ? '发布机构：' : 'Issuing Agency: '}}</strong>${{esc(s.issuing_agency)}}</div>
            <div><strong>${{lang === 'zh' ? '发布日期：' : 'Publication Date: '}}</strong><code>${{esc(s.publication_date)}}</code> &nbsp;|&nbsp; <strong>${{lang === 'zh' ? '适用期：' : 'Validity Period: '}}</strong><code>${{esc(s.validity_period)}}</code></div>
            <div><strong>${{lang === 'zh' ? '直接网址：' : 'Direct Public URL: '}}</strong><a href="${{esc(s.public_url)}}" target="_blank" rel="noopener noreferrer">${{esc(s.public_url)}}</a></div>
            <div><strong>${{lang === 'zh' ? '章节 / 单元格定位：' : 'Section / Cell Locator: '}}</strong><code>${{esc(s.locator_ref)}}</code></div>
            <div><strong>${{lang === 'zh' ? '再分发状态：' : 'Redistribution License: '}}</strong>${{esc(s.license_redistribution)}}</div>
            <div style="margin-top:4px;background:var(--surface-alt);padding:9px 11px;border-radius:6px;"><strong>${{lang === 'zh' ? '原文要点核实摘要：' : 'Verified Primary Summary: '}}</strong>${{esc(summary)}}</div>
          </div>
        </details>
      `;
    }}).join('');
  }}

  function applyLang() {{
    const u = UI[lang];
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.getElementById('ui-brand-title').textContent = u.brandTitle;
    document.getElementById('nav-top').textContent = u.navTop;
    document.getElementById('nav-sudan').textContent = u.navSudan;
    document.getElementById('nav-tracks').textContent = u.navTracks;
    document.getElementById('nav-countries').textContent = u.navCountries;
    document.getElementById('nav-editions').textContent = u.navEditions;
    document.getElementById('nav-sources').textContent = u.navSources;
    document.getElementById('lang-toggle').textContent = u.toggleBtn;
    document.getElementById('sec-src-title').textContent = u.srcTitle;
    document.getElementById('sec-src-sub').textContent = u.srcSub;
    document.getElementById('src-btn-all').textContent = u.srcAll;
    document.getElementById('src-btn-local').textContent = u.srcLocal;
    document.getElementById('src-btn-sdn').textContent = u.srcSdn;
    document.getElementById('src-btn-afg').textContent = u.srcAfg;
    document.getElementById('src-btn-glb').textContent = u.srcGlb;
    document.getElementById('src-search').placeholder = u.searchPh;
    document.getElementById('footer-note').textContent = u.footer;

    renderHero();
    renderSudanCards();
    renderTracks();
    renderCountriesAndMatrix();
    renderDifferences();
    renderSources();
  }}

  document.getElementById('lang-toggle').addEventListener('click', () => {{
    lang = lang === 'en' ? 'zh' : 'en';
    if (history.replaceState) {{
      history.replaceState(null, '', lang === 'zh' ? '#zh' : window.location.pathname + window.location.search);
    }}
    applyLang();
  }});

  document.querySelectorAll('[data-src-filter]').forEach(btn => {{
    btn.addEventListener('click', () => {{
      srcFilter = btn.getAttribute('data-src-filter');
      renderSources();
    }});
  }});

  document.getElementById('src-search').addEventListener('input', (e) => {{
    srcQuery = e.target.value;
    renderSources();
  }});

  applyLang();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    data = json.loads((BASE_DIR / "scopecheck_data.json").read_text(encoding="utf-8"))
    out_html = build_html(data)
    (BASE_DIR / "ScopeCheck.html").write_text(out_html, encoding="utf-8")
    print(f"OK: Built revised ScopeCheck.html ({len(out_html):,} bytes)")


if __name__ == "__main__":
    main()
