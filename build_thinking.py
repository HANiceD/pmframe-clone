#!/usr/bin/env python3
"""
build_thinking.py — Parse 937 thinking models from 8 MD files and generate:
  - thinking-data-{1..10}.js  (FW array + MODAL_META)
  - thinking-progress.js      (progress dots data)
  - thinking.html              (main index page)
  - thinking-canvas.html       (scatter plot)
  - model-{slug}.html          (937 detail pages)
  - model-skills/{slug}.md     (937 skill files)
"""

import re, os, json, hashlib, html as html_mod

# ─── PATHS ───────────────────────────────────────────────────────────────────
SRC_DIR = '/home/node/a0/workspace/b01dca40-8558-403a-bfb0-ebbc175b8922/workspace/outputs'
OUT_DIR = '/home/node/a0/workspace/ad9f8c91-1370-4c07-9094-8cc0aa4b21c3/workspace/outputs/pmframe-clone'

SRC_FILES = [
    ('01a_cognitive_biases.md',                    'cognitive-bias'),
    ('01b_memory_attention_models_decision.md',    'memory-attention'),
    ('02_social_psychology_communication.md',      'social-comm'),
    ('03_linguistics_logic.md',                    'language-logic'),
    ('04_media_organizational_communication.md',   'media-org'),
    ('05a_epistemology_interdisciplinary.md',      'epistemology'),
    ('05b_neuroscience.md',                        'neuroscience'),
    ('05c_education_emotion.md',                   'edu-emotion'),
]

# ─── CATEGORY SYSTEM ─────────────────────────────────────────────────────────
CATEGORIES = {
    'cognitive-bias':    {'label': '认知偏差',   'en': 'Cognitive Bias',
                          'bg': '#fff3e0', 'text': '#7a3800', 'border': '#f0c880',
                          'amber': '#7a3800', 'amber_rgb': '122,56,0', 'amber_light': '#fff3e0', 'amber_mid': '#c49040', 'amber_ink': '#6a2800',
                          'teal': '#8a4800', 'teal_rgb': '138,72,0', 'teal_light': '#fff8f0', 'teal_mid': '#d4a060',
                          'rose': '#6a3000', 'rose_rgb': '106,48,0', 'rose_light': '#fff5e8', 'rose_mid': '#c09050'},
    'memory-attention':  {'label': '记忆与注意', 'en': 'Memory & Attention',
                          'bg': '#e8f4fd', 'text': '#1a4a70', 'border': '#a8d4f0',
                          'amber': '#1a4a70', 'amber_rgb': '26,74,112', 'amber_light': '#e8f4fd', 'amber_mid': '#6090b8', 'amber_ink': '#0a3a60',
                          'teal': '#1a5a80', 'teal_rgb': '26,90,128', 'teal_light': '#eaf6ff', 'teal_mid': '#70a0c8',
                          'rose': '#103860', 'rose_rgb': '16,56,96', 'rose_light': '#e8f0fa', 'rose_mid': '#6088b0'},
    'social-comm':       {'label': '社会心理',   'en': 'Social Psychology',
                          'bg': '#fde8f0', 'text': '#7a1a45', 'border': '#f0a8c8',
                          'amber': '#7a1a45', 'amber_rgb': '122,26,69', 'amber_light': '#fde8f0', 'amber_mid': '#c06090', 'amber_ink': '#6a0a35',
                          'teal': '#8a2050', 'teal_rgb': '138,32,80', 'teal_light': '#fff0f5', 'teal_mid': '#d070a0',
                          'rose': '#6a1040', 'rose_rgb': '106,16,64', 'rose_light': '#fce8ee', 'rose_mid': '#b05888'},
    'language-logic':    {'label': '语言与逻辑', 'en': 'Language & Logic',
                          'bg': '#e8fdf0', 'text': '#0a5020', 'border': '#a8f0c0',
                          'amber': '#0a5020', 'amber_rgb': '10,80,32', 'amber_light': '#e8fdf0', 'amber_mid': '#50a070', 'amber_ink': '#003810',
                          'teal': '#106030', 'teal_rgb': '16,96,48', 'teal_light': '#eafff2', 'teal_mid': '#60b080',
                          'rose': '#084018', 'rose_rgb': '8,64,24', 'rose_light': '#e8f8ec', 'rose_mid': '#489868'},
    'media-org':         {'label': '媒介与组织', 'en': 'Media & Organization',
                          'bg': '#fdf5e8', 'text': '#6b4a08', 'border': '#f0d0a0',
                          'amber': '#6b4a08', 'amber_rgb': '107,74,8', 'amber_light': '#fdf5e8', 'amber_mid': '#b89040', 'amber_ink': '#5a3a00',
                          'teal': '#7a5810', 'teal_rgb': '122,88,16', 'teal_light': '#fef8ee', 'teal_mid': '#c8a050',
                          'rose': '#5a3800', 'rose_rgb': '90,56,0', 'rose_light': '#faf2e0', 'rose_mid': '#a88038'},
    'epistemology':      {'label': '认识论',     'en': 'Epistemology',
                          'bg': '#e8f0ff', 'text': '#0a3a6b', 'border': '#90c0f0',
                          'amber': '#0a3a6b', 'amber_rgb': '10,58,107', 'amber_light': '#e8f0ff', 'amber_mid': '#5080b8', 'amber_ink': '#002a5a',
                          'teal': '#104a7a', 'teal_rgb': '16,74,122', 'teal_light': '#eaf2ff', 'teal_mid': '#6090c8',
                          'rose': '#082a50', 'rose_rgb': '8,42,80', 'rose_light': '#e8eef8', 'rose_mid': '#4878a8'},
    'neuroscience':      {'label': '神经科学',   'en': 'Neuroscience',
                          'bg': '#f0e8fd', 'text': '#3a0a6b', 'border': '#c0a0f0',
                          'amber': '#3a0a6b', 'amber_rgb': '58,10,107', 'amber_light': '#f0e8fd', 'amber_mid': '#8050b8', 'amber_ink': '#2a005a',
                          'teal': '#4a1a7a', 'teal_rgb': '74,26,122', 'teal_light': '#f4eeff', 'teal_mid': '#9060c8',
                          'rose': '#300850', 'rose_rgb': '48,8,80', 'rose_light': '#ece8f4', 'rose_mid': '#7848a8'},
    'edu-emotion':       {'label': '学习与情绪', 'en': 'Education & Emotion',
                          'bg': '#f5ffe8', 'text': '#3a5a0a', 'border': '#c0e890',
                          'amber': '#3a5a0a', 'amber_rgb': '58,90,10', 'amber_light': '#f5ffe8', 'amber_mid': '#80a850', 'amber_ink': '#2a4a00',
                          'teal': '#4a6a10', 'teal_rgb': '74,106,16', 'teal_light': '#f8ffee', 'teal_mid': '#90b860',
                          'rose': '#304800', 'rose_rgb': '48,72,0', 'rose_light': '#f0f8e0', 'rose_mid': '#789840'},
}

# ─── VIZ TYPE ASSIGNMENT RULES ──────────────────────────────────────────────
VIZ_TYPES = ['flow', 'cycle', 'matrix', 'funnel', 'pyramid', 'diamond', 'tree', 'canvas', 'venn', 'timeline']

def assign_viz(entry, idx):
    """Assign a viz type based on content characteristics."""
    strategies = entry.get('countermeasures', '')
    definition = entry.get('definition', '')
    cn = entry.get('cn', '')

    # Count strategies
    strat_count = len([l for l in strategies.split('\n') if l.strip().startswith(('1.', '2.', '3.', '4.', '5.'))])

    # Heuristic rules
    if any(w in cn for w in ['效应', '偏差', '偏误', '谬误']):
        choices = ['matrix', 'venn', 'flow']
    elif any(w in cn for w in ['模型', '模式', '理论', '定律']):
        choices = ['tree', 'canvas', 'pyramid']
    elif any(w in cn for w in ['循环', '螺旋', '反馈']):
        choices = ['cycle', 'flow']
    elif any(w in cn for w in ['层级', '阶段', '阶梯']):
        choices = ['pyramid', 'funnel']
    elif any(w in definition for w in ['对立', '两种', '二元', '双重']):
        choices = ['venn', 'diamond', 'matrix']
    elif strat_count >= 4:
        choices = ['flow', 'timeline']
    else:
        choices = ['flow', 'matrix', 'tree', 'cycle', 'canvas']

    # Deterministic selection based on hash
    h = int(hashlib.md5(entry.get('slug', str(idx)).encode()).hexdigest(), 16)
    return choices[h % len(choices)]

# ─── SCENARIO ICONS ──────────────────────────────────────────────────────────
SCENARIO_ICONS = {
    'cognitive-bias': ['🧠', '⚡', '🔍', '💡'],
    'memory-attention': ['🧩', '👁️', '📝', '🎯'],
    'social-comm': ['👥', '🗣️', '🤝', '🌐'],
    'language-logic': ['📖', '💬', '🔗', '⚖️'],
    'media-org': ['📡', '🏢', '📊', '🔄'],
    'epistemology': ['🔬', '📚', '🌍', '💎'],
    'neuroscience': ['🧬', '⚡', '🧠', '🔮'],
    'edu-emotion': ['🎓', '❤️', '📈', '🌱'],
}

# ─── PARSER ──────────────────────────────────────────────────────────────────
def parse_md_file(filepath, category):
    """Parse a markdown file and extract all ### entries with 6 fields."""
    entries = []
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by ### headers
    parts = re.split(r'\n### ', content)
    for part in parts[1:]:  # skip before first ###
        lines = part.strip().split('\n')
        if not lines:
            continue

        # Parse header: 中文名 | English Name
        header = lines[0].strip().rstrip('\r')
        if '|' in header:
            cn, en = header.split('|', 1)
            cn = cn.strip()
            en = en.strip()
        else:
            cn = header
            en = ''

        # Skip section headers (## level that got split)
        if not cn or cn.startswith('#'):
            continue

        # Parse fields
        full_text = '\n'.join(lines[1:])
        fields = {}
        for field_name, key in [
            ('**定义**：', 'definition'),
            ('**定义**:', 'definition'),
            ('**对信息传递的影响**：', 'impact'),
            ('**对信息传递的影响**:', 'impact'),
            ('**经典实验/研究**：', 'experiment'),
            ('**经典实验/研究**:', 'experiment'),
            ('**去偏策略/应对方法**：', 'countermeasures'),
            ('**去偏策略/应对方法**:', 'countermeasures'),
            ('**交叉引用**：', 'cross_refs'),
            ('**交叉引用**:', 'cross_refs'),
            ('**日常案例**：', 'daily_cases'),
            ('**日常案例**:', 'daily_cases'),
        ]:
            m = re.search(re.escape(field_name) + r'(.*?)(?=\n\*\*|\n---|\Z)', full_text, re.DOTALL)
            if m and key not in fields:
                fields[key] = m.group(1).strip()

        if not fields.get('definition'):
            continue

        entries.append({
            'cn': cn,
            'en': en,
            'cat': category,
            'fields': fields,
        })

    return entries


def make_slug(en_name, cn_name, used_slugs):
    """Generate a URL-safe slug from the English name."""
    if en_name:
        s = en_name.lower()
        s = re.sub(r'[（(][^)）]*[)）]', '', s)  # remove parentheticals
        s = re.sub(r"[''']", '', s)
        s = re.sub(r'[^a-z0-9\s-]', '', s)
        s = re.sub(r'\s+', '-', s.strip())
        s = re.sub(r'-+', '-', s)
        s = s[:60].rstrip('-')
    else:
        # Fallback: use pinyin-like hash
        s = 'model-' + hashlib.md5(cn_name.encode()).hexdigest()[:10]

    base = s
    counter = 2
    while s in used_slugs:
        s = f"{base}-{counter}"
        counter += 1
    used_slugs.add(s)
    return s


def extract_steps(entry):
    """Extract 3-5 short step labels from countermeasures."""
    cm = entry['fields'].get('countermeasures', '')
    steps = []
    for m in re.finditer(r'\d+\.\s*(.+?)(?:；|;|\n|$)', cm):
        text = m.group(1).strip()
        # Extract first key phrase (before comma or colon)
        short = re.split(r'[，,：:——]', text)[0].strip()
        if len(short) > 15:
            short = short[:15]
        steps.append(short)
    if not steps:
        # Fallback: split definition into chunks
        defn = entry['fields'].get('definition', '')
        words = re.split(r'[，。；]', defn)
        steps = [w.strip()[:12] for w in words if w.strip()][:4]
    return steps[:5] if steps else ['识别', '分析', '应对']


def extract_researcher_year(experiment_text):
    """Extract (researcher, year, finding) tuples from experiment field."""
    results = []
    # Pattern: Name（YYYY）description or Name (YYYY) description
    patterns = [
        r'([A-Za-z\s&\.·]+(?:等人|等)?)\s*[（(](\d{4})[)）]\s*(.+?)(?=\n[A-Z]|\n\d|\Z)',
        r'([^\n（(]+?)[（(](\d{4})[)）]\s*(.+?)(?=\n|$)',
    ]
    for pat in patterns:
        for m in re.finditer(pat, experiment_text, re.DOTALL):
            researcher = m.group(1).strip()
            year = m.group(2)
            finding = m.group(3).strip()
            if finding:
                # Clean up finding
                finding = re.sub(r'\n+', ' ', finding)
                finding = finding[:200]
                results.append((researcher, year, finding))
        if results:
            break

    if not results and experiment_text.strip():
        # Fallback: just use the whole text with unknown year
        results.append(('', '', experiment_text.strip()[:200]))

    return results


def parse_cross_refs(cross_ref_text):
    """Parse cross-reference text into list of concept names."""
    refs = []
    # Split by -> or ；
    parts = re.split(r'(?:->|→|；|;)', cross_ref_text)
    for p in parts:
        p = p.strip()
        if not p:
            continue
        # Extract just the concept name (before parenthetical explanation)
        name = re.split(r'[（(]', p)[0].strip()
        if name:
            refs.append(name)
    return refs[:6]


def split_daily_cases(cases_text):
    """Split daily cases into individual case strings."""
    cases = []
    # Try splitting by sentence-ending period followed by a new scenario
    parts = re.split(r'(?<=[。！？])\s*(?=[^\s])', cases_text)
    if len(parts) >= 2:
        cases = [p.strip() for p in parts if p.strip()]
    else:
        cases = [cases_text.strip()]
    return cases[:3]


def split_impact_to_scenarios(impact_text):
    """Split impact text into scenario-like segments."""
    segments = re.split(r'(?<=[。！？])\s*', impact_text)
    segments = [s.strip() for s in segments if s.strip() and len(s.strip()) > 10]
    return segments[:4]


# ─── MAIN BUILD ──────────────────────────────────────────────────────────────
def main():
    print("=== Parsing 8 MD files ===")
    all_entries = []
    used_slugs = set()

    for filename, category in SRC_FILES:
        filepath = os.path.join(SRC_DIR, filename)
        entries = parse_md_file(filepath, category)
        for e in entries:
            e['slug'] = make_slug(e['en'], e['cn'], used_slugs)
            e['steps'] = extract_steps(e)
            e['viz'] = assign_viz(e, len(all_entries))
        all_entries.append((category, entries))
        print(f"  {filename}: {len(entries)} entries")

    # Flatten
    flat = []
    for cat, entries in all_entries:
        flat.extend(entries)
    print(f"\nTotal: {len(flat)} entries")

    # Build slug -> entry lookup for cross-refs
    slug_map = {}
    cn_to_slug = {}
    for e in flat:
        slug_map[e['slug']] = e
        cn_to_slug[e['cn']] = e['slug']
        # Also map partial names
        if '|' not in e['cn']:
            # Try without parenthetical
            base_cn = re.split(r'[（(]', e['cn'])[0].strip()
            if base_cn and base_cn != e['cn']:
                cn_to_slug[base_cn] = e['slug']

    # ─── Generate thinking-data JS files ─────────────────────────────────
    print("\n=== Generating thinking-data JS files ===")
    os.makedirs(os.path.join(OUT_DIR, 'svgs'), exist_ok=True)

    CHUNK_SIZE = 94
    chunks = [flat[i:i+CHUNK_SIZE] for i in range(0, len(flat), CHUNK_SIZE)]

    for ci, chunk in enumerate(chunks):
        num = ci + 1
        fw_items = []
        meta_items = []

        for e in chunk:
            desc = e['fields'].get('definition', '')[:80]
            steps_js = json.dumps(e['steps'], ensure_ascii=False)

            fw_items.append(
                "  {n:'" + js_escape(e['cn']) + "',cat:'" + e['cat'] + "',slug:'" + e['slug'] + "',"
                "viz:'" + e['viz'] + "',desc:'" + js_escape(desc) + "',steps:" + steps_js + "}"
            )

            # Extract researcher and year from experiment
            experiments = extract_researcher_year(e['fields'].get('experiment', ''))
            by = experiments[0][0] if experiments and experiments[0][0] else ''
            year = experiments[0][1] if experiments and experiments[0][1] else ''
            fit_text = e['fields'].get('impact', '')[:60]
            cat_info = CATEGORIES[e['cat']]

            meta_items.append(
                "  '" + e['slug'] + "':{by:'" + js_escape(by) + "',type:'" + js_escape(cat_info['label']) + "·" + js_escape(cat_info['en']) + "',"
                "fit:'" + js_escape(fit_text) + "',year:'" + year + "'}"
            )

        content = f"// thinking-data-{num}.js — entries {ci*CHUNK_SIZE+1}-{ci*CHUNK_SIZE+len(chunk)}\n"
        content += f"var _THINKING_FW_{num}=[\n" + ',\n'.join(fw_items) + "\n];\n"
        content += "var _THINKING_META_" + str(num) + "={\n" + ',\n'.join(meta_items) + "\n};\n"

        outpath = os.path.join(OUT_DIR, 'svgs', f'thinking-data-{num}.js')
        with open(outpath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  thinking-data-{num}.js: {len(chunk)} entries, {len(content)} bytes")

    # Generate merger script
    num_chunks = len(chunks)
    merge_arrays = ','.join(f'..._THINKING_FW_{i+1}' for i in range(num_chunks))
    merge_metas = ','.join(f'_THINKING_META_{i+1}' for i in range(num_chunks))
    merger = "var THINKING_FW=[" + merge_arrays + "];\nvar THINKING_META=Object.assign({}," + merge_metas + ");\n"
    with open(os.path.join(OUT_DIR, 'svgs', 'thinking-merge.js'), 'w', encoding='utf-8') as f:
        f.write(merger)

    # ─── Generate thinking-progress.js ───────────────────────────────────
    print("\n=== Generating thinking-progress.js ===")
    progress_entries = []
    for e in flat:
        progress_entries.append("    {slug:'" + e['slug'] + "',name:'" + js_escape(e['cn']) + "'}")

    progress_js = THINKING_PROGRESS_TEMPLATE.replace('__FRAMEWORKS_ARRAY__', ',\n'.join(progress_entries))
    progress_js = progress_js.replace('__TOTAL__', str(len(flat)))
    with open(os.path.join(OUT_DIR, 'svgs', 'thinking-progress.js'), 'w', encoding='utf-8') as f:
        f.write(progress_js)
    print(f"  thinking-progress.js: {len(flat)} entries")

    # ─── Generate model-skills ───────────────────────────────────────────
    print("\n=== Generating model-skills ===")
    os.makedirs(os.path.join(OUT_DIR, 'model-skills'), exist_ok=True)
    for e in flat:
        skill_content = generate_skill_md(e)
        with open(os.path.join(OUT_DIR, 'model-skills', f"{e['slug']}.md"), 'w', encoding='utf-8') as f:
            f.write(skill_content)
    print(f"  Generated {len(flat)} skill files")

    # ─── Generate 937 model detail pages ─────────────────────────────────
    print("\n=== Generating model detail pages ===")
    for gi, e in enumerate(flat):
        page_html = generate_detail_page(e, gi, flat, cn_to_slug, slug_map)
        with open(os.path.join(OUT_DIR, f"model-{e['slug']}.html"), 'w', encoding='utf-8') as f:
            f.write(page_html)
        if (gi + 1) % 100 == 0:
            print(f"  Generated {gi + 1}/{len(flat)} pages...")
    print(f"  Generated {len(flat)} detail pages")

    # ─── Generate thinking.html ──────────────────────────────────────────
    print("\n=== Generating thinking.html ===")
    thinking_html = generate_thinking_index(flat, num_chunks)
    with open(os.path.join(OUT_DIR, 'thinking.html'), 'w', encoding='utf-8') as f:
        f.write(thinking_html)
    print(f"  thinking.html: {len(thinking_html)} bytes")

    # ─── Generate thinking-canvas.html ───────────────────────────────────
    print("\n=== Generating thinking-canvas.html ===")
    canvas_html = generate_thinking_canvas(flat)
    with open(os.path.join(OUT_DIR, 'thinking-canvas.html'), 'w', encoding='utf-8') as f:
        f.write(canvas_html)
    print(f"  thinking-canvas.html: {len(canvas_html)} bytes")

    # ─── Add collection toggle to index.html ─────────────────────────────
    print("\n=== Adding toggle to index.html ===")
    add_toggle_to_index()

    print("\n=== BUILD COMPLETE ===")
    print(f"Total files generated:")
    print(f"  - {num_chunks} thinking-data JS files")
    print(f"  - 1 thinking-merge.js")
    print(f"  - 1 thinking-progress.js")
    print(f"  - {len(flat)} model detail pages")
    print(f"  - {len(flat)} model skill files")
    print(f"  - 1 thinking.html")
    print(f"  - 1 thinking-canvas.html")


def js_escape(s):
    """Escape a string for use in JS single-quoted strings."""
    return s.replace('\\', '\\\\').replace("'", "\\'").replace('\n', ' ').replace('\r', '')


def h(s):
    """HTML-escape a string."""
    return html_mod.escape(s, quote=True)


# ─── TEMPLATES ───────────────────────────────────────────────────────────────

THINKING_PROGRESS_TEMPLATE = """/* thinking-progress.js — progress dots for thinking models */
(function () {
  'use strict';
  var FRAMEWORKS = [
__FRAMEWORKS_ARRAY__
  ];
  var TOTAL = __TOTAL__;
  var ANCHOR = 5;
  var WSIZE = 15;
  var STORAGE_KEY = 'thinking_visited';

  function getVisited() {
    try { var raw = localStorage.getItem(STORAGE_KEY); return raw ? JSON.parse(raw) : []; }
    catch (e) { return []; }
  }
  function markVisited(slug) {
    var arr = getVisited();
    if (arr.indexOf(slug) === -1) arr.push(slug);
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(arr)); } catch (e) {}
    return arr;
  }
  function dotPositions(n) {
    var WIN_MIN = ANCHOR + 1, WIN_MAX = TOTAL - ANCHOR;
    var wstart, wend;
    if (n <= ANCHOR) { wstart = WIN_MIN; wend = WIN_MIN + WSIZE - 1; }
    else if (n > WIN_MAX) { wend = WIN_MAX; wstart = WIN_MAX - WSIZE + 1; }
    else { wstart = Math.max(WIN_MIN, n - Math.floor(WSIZE / 2)); wend = Math.min(WIN_MAX, wstart + WSIZE - 1); if (wend - wstart < WSIZE - 1) wstart = Math.max(WIN_MIN, wend - WSIZE + 1); }
    var positions = [], i;
    for (i = 1; i <= ANCHOR; i++) positions.push(i);
    positions.push('ell');
    for (i = wstart; i <= wend; i++) positions.push(i);
    positions.push('ell');
    for (i = TOTAL - ANCHOR + 1; i <= TOTAL; i++) positions.push(i);
    return positions;
  }
  function currentSlug() {
    var path = window.location.pathname;
    var file = path.split('/').pop() || '';
    var m = file.match(/^model-(.+?)(?:\\.html)?$/);
    return m ? m[1] : null;
  }
  function init() {
    var slug = currentSlug();
    if (!slug) return;
    var idx = -1;
    for (var i = 0; i < TOTAL; i++) { if (FRAMEWORKS[i].slug === slug) { idx = i; break; } }
    if (idx === -1) return;
    var n = idx + 1;
    var visitedArr = markVisited(slug);
    var visitedSet = {};
    for (var v = 0; v < visitedArr.length; v++) visitedSet[visitedArr[v]] = true;
    var positions = dotPositions(n);
    var dotsRow = document.querySelector('.fc-progress-row');
    if (!dotsRow) return;
    var html = '';
    for (var p = 0; p < positions.length; p++) {
      var pos = positions[p];
      if (pos === 'ell') { html += '<span class="fc-ell">\\u00b7\\u00b7\\u00b7</span>'; }
      else {
        var fwSlug = FRAMEWORKS[pos - 1].slug;
        var cls = 'fc-dot';
        if (pos === n) cls += ' current';
        else if (visitedSet[fwSlug]) cls += ' visited';
        html += '<div class="' + cls + '"></div>';
      }
    }
    dotsRow.innerHTML = html;
    var label = document.querySelector('.fc-progress-label');
    if (label) label.textContent = n + ' / ' + TOTAL + ' \\u4E2A\\u6A21\\u578B';
    var nextLink = document.querySelector('.fc-next-link');
    if (nextLink) {
      if (n < TOTAL) {
        var next = FRAMEWORKS[idx + 1];
        nextLink.href = 'model-' + next.slug + '.html';
        nextLink.querySelector('.fc-nl-title').textContent = next.name + ' #' + String(n + 1).replace(/^(\\d)$/, '0$1');
      } else {
        nextLink.href = 'thinking.html';
        nextLink.querySelector('.fc-nl-label').textContent = '\\u8FD4\\u56DE\\u6A21\\u578B\\u5217\\u8868';
        nextLink.querySelector('.fc-nl-title').textContent = '\\u5168\\u90E8 ' + TOTAL + ' \\u4E2A\\u6A21\\u578B';
      }
      nextLink.style.display = '';
    }
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init); }
  else { init(); }
})();
"""


def generate_skill_md(entry):
    """Generate a skill markdown file for a thinking model."""
    cn = entry['cn']
    en = entry['en']
    defn = entry['fields'].get('definition', '')
    cm = entry['fields'].get('countermeasures', '')
    xref = entry['fields'].get('cross_refs', '')

    lines = [
        f"---",
        f"description: Use when recognizing or countering {en or cn} in communication or decision-making",
        f"---",
        f"",
        f"# {cn}" + (f" ({en})" if en else ""),
        f"",
        defn[:300],
        f"",
        f"## Countermeasures",
        f"",
    ]

    for m in re.finditer(r'\d+\.\s*(.+?)(?:\n|$)', cm):
        lines.append(f"- {m.group(1).strip()}")

    if xref:
        lines.append(f"")
        lines.append(f"## Cross-References")
        lines.append(f"")
        lines.append(xref[:200])

    return '\n'.join(lines) + '\n'


def generate_detail_page(entry, global_idx, all_entries, cn_to_slug, slug_map):
    """Generate a model-{slug}.html detail page."""
    e = entry
    cat = CATEGORIES[e['cat']]
    cat_idx = sum(1 for prev in all_entries[:global_idx] if prev['cat'] == e['cat'])
    num_str = str(cat_idx + 1).zfill(2)
    global_num = str(global_idx + 1).zfill(3)

    defn = e['fields'].get('definition', '')
    impact = e['fields'].get('impact', '')
    experiment = e['fields'].get('experiment', '')
    countermeasures = e['fields'].get('countermeasures', '')
    cross_refs_raw = e['fields'].get('cross_refs', '')
    daily_cases = e['fields'].get('daily_cases', '')

    # Hero description: first sentence of definition
    hero_desc = re.split(r'[。！？]', defn)[0] + '。' if defn else ''
    if len(hero_desc) > 120:
        hero_desc = hero_desc[:117] + '...'

    # Title split
    cn_name = e['cn']
    if len(cn_name) > 4:
        mid = len(cn_name) // 2
        title_line1 = cn_name[:mid]
        title_line2 = cn_name[mid:]
    else:
        title_line1 = cn_name
        title_line2 = e['en'] if e['en'] else ''

    # Experiments -> timeline
    timeline_items = extract_researcher_year(experiment)

    # Scenarios from impact
    scenarios = split_impact_to_scenarios(impact)
    icons = SCENARIO_ICONS.get(e['cat'], ['🔍', '💡', '⚡', '🧠'])

    # Daily cases
    cases = split_daily_cases(daily_cases)

    # Countermeasure steps
    steps = []
    for m in re.finditer(r'\d+\.\s*(.+?)(?=\n\d+\.|\Z)', countermeasures, re.DOTALL):
        text = m.group(1).strip()
        title = re.split(r'[，,：:——]', text)[0].strip()
        body = text[len(title):].lstrip('，,：:—— ')
        steps.append((title[:20], body[:150]))
    if not steps:
        steps = [('识别偏差', defn[:100]), ('分析影响', impact[:100]), ('采取应对', countermeasures[:100])]

    # Cross-references -> related tools
    ref_names = parse_cross_refs(cross_refs_raw)
    related_items = []
    for rn in ref_names:
        slug = cn_to_slug.get(rn)
        if slug:
            href = f"model-{slug}.html"
            related_items.append((rn, href, '相关概念'))
        else:
            # Try matching partial
            for cn_key, s in cn_to_slug.items():
                if rn in cn_key or cn_key in rn:
                    related_items.append((rn, f"model-{s}.html", '相关概念'))
                    break
            else:
                related_items.append((rn, '', '相关概念'))

    # Researcher info for meta
    by = timeline_items[0][0] if timeline_items and timeline_items[0][0] else ''
    year = timeline_items[0][1] if timeline_items and timeline_items[0][1] else ''

    # ── Build HTML ──
    page = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<title>{h(cn_name)} · PMFrame.works</title>
<link rel="stylesheet" href="fonts/framework.css">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
:root {{
  --ink: #111009; --ink2: #4a4740; --ink3: #8a8780;
  --paper: #faf9f6; --paper2: #f2f0eb; --paper3: #e8e5de; --line: #dedad2;
  --amber: {cat['amber']}; --amber-rgb: {cat['amber_rgb']}; --amber-light: {cat['amber_light']};
  --amber-light-rgb: {css_rgb(cat['amber_light'])}; --amber-mid: {cat['amber_mid']};
  --amber-mid-rgb: {css_rgb(cat['amber_mid'])}; --amber-ink: {cat['amber_ink']};
  --amber-ink-rgb: {css_rgb(cat['amber_ink'])};
  --teal: {cat['teal']}; --teal-rgb: {cat['teal_rgb']}; --teal-light: {cat['teal_light']};
  --teal-light-rgb: {css_rgb(cat['teal_light'])}; --teal-mid: {cat['teal_mid']};
  --teal-mid-rgb: {css_rgb(cat['teal_mid'])};
  --rose: {cat['rose']}; --rose-rgb: {cat['rose_rgb']}; --rose-light: {cat['rose_light']};
  --rose-light-rgb: {css_rgb(cat['rose_light'])}; --rose-mid: {cat['rose_mid']};
  --rose-mid-rgb: {css_rgb(cat['rose_mid'])};
}}
html {{ scroll-behavior: smooth; }}
nav, .hero, section, footer {{ max-width: 1600px; margin-left: auto; margin-right: auto; }}
body {{ background: var(--paper); color: var(--ink); font-family: 'Instrument Sans', sans-serif; font-size: 15px; line-height: 1.65; }}
nav {{ position: sticky; top: 0; z-index: 50; background: var(--paper); border-bottom: 1px solid var(--line); padding: 0 48px; height: 52px; display: flex; align-items: center; justify-content: space-between; }}
.nav-back {{ display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--ink3); text-decoration: none; font-family: 'JetBrains Mono', monospace; transition: color 0.15s; }}
.nav-back:hover {{ color: var(--ink); }}
.nav-badge {{ font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--teal); background: var(--teal-light); padding: 3px 10px; border-radius: 3px; letter-spacing: 0.05em; }}
.hero {{ background: linear-gradient(135deg, var(--paper) 60%, var(--teal-light) 100%); padding: 48px 48px 40px; border-bottom: 1px solid var(--line); position: relative; overflow: hidden; }}
.hero .float-svg {{ position: absolute; right: 48px; top: 50%; transform: translateY(-50%); width: 160px; height: 160px; color: var(--teal); opacity: 0.25; pointer-events: none; }}
.hero .float-svg svg {{ width: 100%; height: 100%; display: block; }}
.hero-tag {{ font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink3); margin-bottom: 12px; position: relative; z-index: 1; }}
h1 {{ font-family: 'Fraunces', serif; font-size: 52px; font-weight: 300; line-height: 1.1; letter-spacing: -0.025em; color: var(--ink); margin-bottom: 12px; position: relative; z-index: 1; }}
h1 em {{ font-style: italic; color: var(--teal); }}
.hero-desc {{ font-size: 16px; color: var(--ink2); line-height: 1.75; max-width: 520px; margin-bottom: 20px; position: relative; z-index: 1; }}
.meta-inline {{ display: flex; gap: 24px; flex-wrap: wrap; position: relative; z-index: 1; }}
.m-item {{ display: flex; flex-direction: column; gap: 1px; }}
.m-label {{ font-family: 'JetBrains Mono', monospace; font-size: 9px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink3); }}
.m-value {{ font-size: 12px; color: var(--ink); font-weight: 500; }}
section {{ padding: 64px 48px; border-bottom: 1px solid var(--line); }}
.section-label {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink3); margin-bottom: 32px; display: flex; align-items: center; gap: 16px; }}
.section-label span {{ padding: 2px 8px; border: 1px solid var(--line); border-radius: 3px; }}
.section-label::after {{ content: ''; flex: 1; height: 1px; background: var(--line); }}
h2 {{ font-family: 'Fraunces', serif; font-size: 32px; font-weight: 300; letter-spacing: -0.015em; color: var(--ink); margin-bottom: 16px; }}
.prose {{ font-size: 15px; color: var(--ink2); line-height: 1.8; max-width: 680px; }}
.scenarios {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; margin-top: 32px; }}
.scenario-card {{ padding: 20px; border: 1px solid var(--line); border-radius: 8px; background: var(--paper); opacity: 0; transform: translateY(12px); animation: fadeUp 0.4s ease forwards; }}
.scenario-card:nth-child(1) {{ animation-delay: 0.05s; }}
.scenario-card:nth-child(2) {{ animation-delay: 0.12s; }}
.scenario-card:nth-child(3) {{ animation-delay: 0.19s; }}
.scenario-card:nth-child(4) {{ animation-delay: 0.26s; }}
@keyframes fadeUp {{ to {{ opacity: 1; transform: translateY(0); }} }}
.sc-icon {{ font-size: 22px; margin-bottom: 10px; }}
.sc-title {{ font-size: 13px; font-weight: 600; color: var(--ink); margin-bottom: 6px; }}
.sc-desc {{ font-size: 12px; color: var(--ink3); line-height: 1.55; }}
.timeline {{ margin-top: 40px; position: relative; }}
.timeline::before {{ content: ''; position: absolute; left: 80px; top: 0; bottom: 0; width: 1px; background: var(--line); }}
.tl-item {{ display: flex; gap: 32px; margin-bottom: 36px; position: relative; }}
.tl-year {{ font-family: 'Fraunces', serif; font-size: 20px; font-weight: 300; color: var(--amber); width: 80px; flex-shrink: 0; text-align: right; padding-top: 2px; }}
.tl-dot {{ position: absolute; left: 74px; top: 10px; width: 12px; height: 12px; border-radius: 50%; background: var(--amber); border: 2px solid var(--paper); box-shadow: 0 0 0 1px var(--amber-mid); z-index: 2; }}
.tl-content {{ padding-top: 2px; }}
.tl-event {{ font-size: 14px; font-weight: 600; color: var(--ink); margin-bottom: 4px; }}
.tl-detail {{ font-size: 13px; color: var(--ink3); line-height: 1.6; max-width: 520px; }}
.case-list {{ margin-top: 40px; display: flex; flex-direction: column; gap: 0; }}
.case-item {{ display: grid; grid-template-columns: 48px 1fr; gap: 20px; padding: 24px 0; border-bottom: 1px solid var(--line); }}
.case-item:last-child {{ border-bottom: none; }}
.case-num {{ width: 36px; height: 36px; border-radius: 50%; background: var(--amber-light); border: 1px solid var(--amber-mid); display: flex; align-items: center; justify-content: center; font-family: 'Fraunces', serif; font-size: 15px; color: var(--amber); flex-shrink: 0; }}
.case-body {{ font-size: 14px; color: var(--ink2); line-height: 1.7; }}
.steps-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 0; margin-top: 32px; }}
.step-item {{ padding: 20px 16px; border-right: 1px solid var(--line); position: relative; }}
.step-item:last-child {{ border-right: none; }}
.step-num {{ font-family: 'Fraunces', serif; font-size: 32px; font-weight: 300; color: var(--paper3); line-height: 1; margin-bottom: 8px; }}
.step-title {{ font-size: 12px; font-weight: 600; color: var(--ink); margin-bottom: 6px; }}
.step-desc {{ font-size: 11px; color: var(--ink3); line-height: 1.55; }}
.step-arrow {{ position: absolute; right: -10px; top: 50%; transform: translateY(-50%); font-size: 16px; color: var(--line); z-index: 2; background: var(--paper); padding: 2px 0; }}
.step-item:last-child .step-arrow {{ display: none; }}
.tips-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 32px; }}
.tip-card {{ padding: 20px; border-radius: 8px; border: 1px solid var(--line); }}
.tip-card.do {{ background: var(--teal-light); border-color: var(--teal-mid); }}
.tip-card.dont {{ background: var(--rose-light); border-color: var(--rose-mid); }}
.tip-badge {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 12px; font-weight: 500; }}
.do .tip-badge {{ color: var(--teal); }}
.dont .tip-badge {{ color: var(--rose); }}
.tip-list {{ display: flex; flex-direction: column; gap: 8px; }}
.tip-row {{ display: flex; gap: 8px; font-size: 13px; line-height: 1.5; }}
.do .tip-row {{ color: var(--teal); }}
.dont .tip-row {{ color: var(--rose); }}
.tip-icon {{ flex-shrink: 0; font-size: 14px; }}
footer {{ padding: 48px 48px 40px; text-align: center; border-top: 1px solid var(--line); background: var(--paper); }}
.fc-progress-row {{ display: flex; align-items: center; justify-content: center; gap: 3px; margin-bottom: 24px; flex-wrap: wrap; }}
.fc-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--line); flex-shrink: 0; }}
.fc-dot.visited {{ background: var(--teal); opacity: 0.4; }}
.fc-dot.current {{ background: var(--teal); width: 20px; border-radius: 3px; }}
.fc-ell {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--ink3); margin: 0 4px; }}
.fc-progress-label {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--ink3); margin-bottom: 20px; letter-spacing: 0.08em; }}
.fc-next-link {{ display: inline-flex; flex-direction: column; align-items: center; gap: 8px; padding: 24px 40px; border: 1px solid var(--teal); border-radius: 10px; background: var(--teal-light); transition: all 0.2s; text-decoration: none; }}
.fc-next-link:hover {{ background: var(--teal); }}
.fc-next-link:hover .fc-nl-title, .fc-next-link:hover .fc-nl-label, .fc-next-link:hover .fc-nl-arrow {{ color: white; }}
.fc-nl-label {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--teal); transition: color 0.2s; }}
.fc-nl-title {{ font-family: 'Fraunces', serif; font-size: 22px; font-weight: 300; color: var(--ink); transition: color 0.2s; }}
.fc-nl-arrow {{ font-size: 18px; color: var(--teal); transition: color 0.2s, transform 0.2s; }}
.fc-next-link:hover .fc-nl-arrow {{ transform: translateX(4px); }}
.fc-bottom {{ margin-top: 32px; font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--ink3); opacity: 0.5; }}
.rt-e-list {{ margin-top: 24px; }}
.rt-e-item {{ display: flex; align-items: baseline; gap: 12px; padding: 10px 0; border-bottom: 1px dashed var(--line); text-decoration: none; transition: background 0.15s; }}
.rt-e-item:last-child {{ border-bottom: none; }}
.rt-e-item:hover {{ background: var(--paper2); margin: 0 -12px; padding: 10px 12px; border-radius: 4px; }}
.rt-e-name {{ font-size: 14px; font-weight: 600; color: var(--ink); white-space: nowrap; flex-shrink: 0; }}
.rt-e-sep {{ font-size: 11px; color: var(--line); flex-shrink: 0; }}
.rt-e-rel {{ font-size: 13px; color: var(--ink2); line-height: 1.5; }}
.rt-e-arrow {{ font-size: 11px; color: var(--ink3); opacity: 0.3; margin-left: auto; flex-shrink: 0; }}
.rt-e-item:hover .rt-e-arrow {{ opacity: 1; color: var(--amber); }}
.nav-fav-group {{ display: flex; align-items: center; gap: 8px; }}
.nav-fav-btn {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.04em; color: var(--ink3); background: var(--paper2); border: 1px solid var(--line); padding: 3px 10px; border-radius: 3px; cursor: pointer; transition: all 0.15s; display: flex; align-items: center; gap: 4px; }}
.nav-fav-btn:hover {{ background: var(--paper3); color: var(--ink2); }}
.nav-fav-btn.is-fav {{ color: #b88010; background: #fdf8ec; border-color: #e8c870; }}
.skill-btn-meta {{ display: inline-flex; align-items: center; gap: 7px; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.04em; color: var(--teal); background: var(--teal-light); border: 1px solid rgba(var(--teal-rgb),0.2); padding: 8px 16px; border-radius: 8px; cursor: pointer; transition: all 0.18s; text-decoration: none; margin-left: auto; align-self: center; }}
.skill-btn-meta:hover {{ background: var(--teal); color: white; border-color: var(--teal); }}
.skill-btn-meta svg {{ width: 14px; height: 14px; stroke: currentColor; fill: none; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }}
.hero .float-svg svg > * {{ opacity: 0; transform-origin: center; animation: assembleIn 0.8s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
.hero .float-svg svg > *:nth-child(odd)  {{ transform: translate(-30px, -20px) rotate(-90deg); }}
.hero .float-svg svg > *:nth-child(even) {{ transform: translate(30px, 20px) rotate(90deg); }}
.hero .float-svg svg > *:nth-child(1)  {{ animation-delay: 0.05s; }}
.hero .float-svg svg > *:nth-child(2)  {{ animation-delay: 0.11s; }}
.hero .float-svg svg > *:nth-child(3)  {{ animation-delay: 0.17s; }}
.hero .float-svg svg > *:nth-child(4)  {{ animation-delay: 0.23s; }}
.hero .float-svg svg > *:nth-child(5)  {{ animation-delay: 0.29s; }}
.hero .float-svg svg > *:nth-child(6)  {{ animation-delay: 0.35s; }}
.hero .float-svg svg > *:nth-child(7)  {{ animation-delay: 0.41s; }}
.hero .float-svg svg > *:nth-child(8)  {{ animation-delay: 0.47s; }}
.hero .float-svg svg > *:nth-child(9)  {{ animation-delay: 0.53s; }}
.hero .float-svg svg > *:nth-child(10) {{ animation-delay: 0.59s; }}
@keyframes assembleIn {{ to {{ opacity: 1; transform: translate(0,0) rotate(0deg); }} }}
@media (max-width: 900px) {{
  .hero {{ padding: 32px 20px 28px; }}
  h1 {{ font-size: 38px; }}
  section {{ padding: 40px 20px; }}
  nav {{ padding: 0 20px; }}
  footer {{ padding: 32px 20px 28px; }}
  .scenarios {{ grid-template-columns: 1fr; }}
  .steps-grid {{ grid-template-columns: 1fr 1fr; }}
  .tips-grid {{ grid-template-columns: 1fr; }}
  .skill-btn-meta {{ display: none !important; }}
  .nav-fav-btn {{ display: none !important; }}
  .nav-badge {{ display: none !important; }}
}}
</style>
<script src="svgs/viz-templates.js"></script>
<script src="svgs/thinking-progress.js"></script>
<script src="svgs/favorites.js"></script>
</head>
<body>

<nav>
  <a class="nav-back" href="thinking.html">&larr; 返回模型列表</a>
  <div class="nav-fav-group">
    <span class="nav-badge">{h(cat['label'])} &middot; #{global_num}</span>
    <button class="nav-fav-btn" id="nav-fav-btn"></button>
  </div>
</nav>

<div class="hero">
  <div class="float-svg" id="hero-svg"></div>
  <div class="hero-tag">Thinking Model Deep Dive</div>
  <h1>{h(title_line1)}<br><em>{h(title_line2)}</em></h1>
  <p class="hero-desc">{h(hero_desc)}</p>
  <div class="meta-inline">
    <div class="m-item"><span class="m-label">研究者</span><span class="m-value">{h(by) if by else "多项研究"}</span></div>
    <div class="m-item"><span class="m-label">分类</span><span class="m-value">{h(cat['label'])}</span></div>
    <div class="m-item"><span class="m-label">年份</span><span class="m-value">{h(year) if year else "经典"}</span></div>
    <a class="skill-btn-meta" href="model-skills/{e['slug']}.md">
      <svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
      下载 Skill
    </a>
  </div>
</div>

<section>
  <div class="section-label"><span>01</span> 核心定义</div>
  <h2>{h(cn_name)}</h2>
  <p class="prose">{h(defn)}</p>
  {_scenarios_html(scenarios, icons)}
</section>

<section>
  <div class="section-label"><span>02</span> 对信息传递的影响</div>
  <h2>它如何影响沟通？</h2>
  <p class="prose">{h(impact)}</p>
</section>

{_timeline_html(timeline_items, experiment)}

<section>
  <div class="section-label"><span>04</span> 日常案例</div>
  <h2>身边的真实场景</h2>
  {_cases_html(cases)}
</section>

<section>
  <div class="section-label"><span>05</span> 应对策略</div>
  <h2>如何识别与应对</h2>
  {_steps_html(steps)}
  {_tips_html(steps)}
</section>

{_related_html(related_items)}

<footer>
  <div class="fc-progress-row"></div>
  <div class="fc-progress-label"></div>
  <a class="fc-next-link" href="" style="display:none">
    <span class="fc-nl-label">继续阅读下一个</span>
    <span class="fc-nl-title"></span>
    <span class="fc-nl-arrow">&rarr;</span>
  </a>
  <div class="fc-bottom">pmframe.works &middot; &copy; 2026</div>
</footer>

<script>
(function(){{
  var slug='{e['slug']}';
  // Generate hero SVG using viz-templates
  var svgEl=document.getElementById('hero-svg');
  if(svgEl && typeof renderViz==='function'){{
    var steps={json.dumps(e['steps'], ensure_ascii=False)};
    var colors={{bg:'{cat['bg']}',text:'{cat['text']}',border:'{cat['border']}'}};
    svgEl.innerHTML=renderViz('{e['viz']}',steps,colors);
  }}
  // Favorites
  var favBtn=document.getElementById('nav-fav-btn');
  if(favBtn&&typeof isFav==='function'){{
    function updateFavBtn(){{
      var f=isFav(slug);
      favBtn.className='nav-fav-btn'+(f?' is-fav':'');
      favBtn.textContent=f?'\\u2605 \\u5df2\\u6536\\u85cf':'\\u2606 \\u6536\\u85cf';
    }}
    favBtn.onclick=function(){{toggleFav(slug);updateFavBtn();}};
    updateFavBtn();
  }}
}})();
</script>
</body>
</html>'''

    return page


def _scenarios_html(scenarios, icons):
    if not scenarios:
        return ''
    cards = []
    for i, s in enumerate(scenarios):
        icon = icons[i % len(icons)]
        title = s[:15].rstrip('，。、') if len(s) > 15 else s
        desc = s[len(title):].lstrip('，。、 ') if len(s) > 15 else ''
        cards.append(f'''    <div class="scenario-card">
      <div class="sc-icon">{icon}</div>
      <div class="sc-title">{h(title)}</div>
      <div class="sc-desc">{h(desc or s)}</div>
    </div>''')
    return f'  <div class="scenarios">\n' + '\n'.join(cards) + '\n  </div>'


def _timeline_html(timeline_items, experiment_text):
    if not timeline_items or (len(timeline_items) == 1 and not timeline_items[0][1]):
        # No proper timeline data, just show experiment text
        return f'''<section>
  <div class="section-label"><span>03</span> 经典研究</div>
  <h2>关键研究与发现</h2>
  <p class="prose">{h(experiment_text[:500])}</p>
</section>'''

    items = []
    for researcher, year, finding in timeline_items:
        items.append(f'''    <div class="tl-item">
      <div class="tl-year">{h(year) if year else '&mdash;'}</div>
      <div class="tl-dot"></div>
      <div class="tl-content">
        <div class="tl-event">{h(researcher)}</div>
        <div class="tl-detail">{h(finding)}</div>
      </div>
    </div>''')

    return f'''<section>
  <div class="section-label"><span>03</span> 经典研究</div>
  <h2>关键研究与发现</h2>
  <div class="timeline">
{chr(10).join(items)}
  </div>
</section>'''


def _cases_html(cases):
    if not cases:
        return ''
    items = []
    for i, c in enumerate(cases):
        items.append(f'''    <div class="case-item">
      <div class="case-num">{i+1}</div>
      <div class="case-body">{h(c)}</div>
    </div>''')
    return f'  <div class="case-list">\n' + '\n'.join(items) + '\n  </div>'


def _steps_html(steps):
    items = []
    for i, (title, body) in enumerate(steps):
        arrow = f'<div class="step-arrow">&rsaquo;</div>' if i < len(steps) - 1 else ''
        items.append(f'''    <div class="step-item">
      <div class="step-num">{str(i+1).zfill(2)}</div>
      <div class="step-title">{h(title)}</div>
      <div class="step-desc">{h(body[:120])}</div>
      {arrow}
    </div>''')
    return f'  <div class="steps-grid">\n' + '\n'.join(items) + '\n  </div>'


def _tips_html(steps):
    if len(steps) < 2:
        return ''
    do_items = []
    dont_items = []
    for title, body in steps:
        do_items.append(f'        <div class="tip-row"><span class="tip-icon">&rarr;</span><span>{h(title + "：" + body[:60])}</span></div>')
        # Generate a "don't" from negating
        dont_items.append(f'        <div class="tip-row"><span class="tip-icon">&rarr;</span><span>忽视{h(title)}的存在</span></div>')

    return f'''  <div class="tips-grid">
    <div class="tip-card do">
      <div class="tip-badge">&check; 这样做</div>
      <div class="tip-list">
{chr(10).join(do_items[:4])}
      </div>
    </div>
    <div class="tip-card dont">
      <div class="tip-badge">&cross; 避免这些</div>
      <div class="tip-list">
{chr(10).join(dont_items[:4])}
      </div>
    </div>
  </div>'''


def _related_html(related_items):
    if not related_items:
        return ''
    items = []
    for name, href, rel in related_items:
        if href:
            items.append(f'''    <a class="rt-e-item" href="{href}">
      <span class="rt-e-name">{h(name)}</span>
      <span class="rt-e-sep">&mdash;</span>
      <span class="rt-e-rel">{h(rel)}</span>
      <span class="rt-e-arrow">&rarr;</span>
    </a>''')
        else:
            items.append(f'''    <span class="rt-e-item" style="cursor:default">
      <span class="rt-e-name">{h(name)}</span>
      <span class="rt-e-sep">&mdash;</span>
      <span class="rt-e-rel">{h(rel)}</span>
    </span>''')

    return f'''<section>
  <div class="section-label"><span>关联</span></div>
  <h2>相关概念与模型</h2>
  <div class="rt-e-list">
{chr(10).join(items)}
  </div>
</section>'''


def css_rgb(hex_color):
    """Convert #rrggbb to 'r, g, b' string."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 6:
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return f'{r},{g},{b}'
    return '128,128,128'


def generate_thinking_index(all_entries, num_chunks):
    """Generate thinking.html — the main index page for 937 thinking models."""
    # Read existing index.html as reference for structure
    with open(os.path.join(OUT_DIR, 'index.html'), 'r', encoding='utf-8') as f:
        original_index = f.read()

    # Category counts
    cat_counts = {}
    for e in all_entries:
        cat_counts[e['cat']] = cat_counts.get(e['cat'], 0) + 1

    # Build catColors JS
    cat_colors_js = []
    for key, info in CATEGORIES.items():
        cat_colors_js.append(
            f"  '{key}':{{bg:'{info['bg']}',text:'{info['text']}',border:'{info['border']}',label:'{info['label']}'}}"
        )

    # Script tags for data files
    data_scripts = '\n'.join(
        f'<script src="svgs/thinking-data-{i+1}.js"></script>'
        for i in range(num_chunks)
    )

    total = len(all_entries)

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<title>{total} 个思维与认知模型 · PMFrame.works</title>
<link rel="stylesheet" href="fonts/main.css">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
:root {{
  --bg: #ffffff;
  --surface: #f8f7f4;
  --surface2: #f0ede8;
  --border: #e8e4de;
  --border-dark: #d4cfc8;
  --text: #1a1916;
  --text-secondary: #6b6660;
  --text-muted: #9b9590;
  --accent: #1a1916;
}}
html {{ scroll-behavior: smooth; }}
body {{
  font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.5;
}}
/* HEADER */
header {{
  position: sticky; top: 0; z-index: 100;
  background: var(--bg);
  border-bottom: 1px solid var(--border);
  padding: 0 32px;
  height: 56px;
  display: flex; align-items: center; justify-content: space-between;
}}
.logo {{
  font-family: 'DM Serif Display', serif;
  font-size: 18px;
  color: var(--text);
  text-decoration: none;
}}
.toggle-nav {{
  display: flex;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}}
.toggle-nav a {{
  padding: 6px 16px;
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  text-decoration: none;
  color: var(--text-secondary);
  transition: all 0.15s;
  letter-spacing: 0.02em;
}}
.toggle-nav a.active {{
  background: var(--text);
  color: var(--bg);
}}
.toggle-nav a:hover:not(.active) {{
  background: var(--surface2);
}}
/* HERO */
.hero-section {{
  padding: 48px 32px 32px;
  max-width: 1600px;
  margin: 0 auto;
}}
.hero-section h1 {{
  font-family: 'DM Serif Display', serif;
  font-size: 48px;
  font-weight: 400;
  letter-spacing: -0.02em;
  margin-bottom: 8px;
}}
.hero-section .subtitle {{
  font-size: 15px;
  color: var(--text-secondary);
  margin-bottom: 24px;
}}
/* FILTERS */
.filters {{
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  padding: 0 32px;
  max-width: 1600px;
  margin: 0 auto 4px;
}}
.filter-btn {{
  padding: 6px 14px;
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  background: var(--surface);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s;
  letter-spacing: 0.02em;
}}
.filter-btn:hover {{ background: var(--surface2); }}
.filter-btn.active {{ background: var(--text); color: var(--bg); border-color: var(--text); }}
.filter-btn.fav-filter {{ color: #b88010; border-color: #e8c870; }}
.filter-btn.fav-filter.active {{ background: #b88010; color: white; border-color: #b88010; }}
/* SEARCH */
.search-wrap {{
  padding: 8px 32px;
  max-width: 1600px;
  margin: 0 auto;
  display: flex;
  gap: 12px;
  align-items: center;
}}
.search-input {{
  flex: 1;
  max-width: 360px;
  padding: 8px 14px;
  font-size: 13px;
  font-family: 'DM Sans', sans-serif;
  border: 1px solid var(--border);
  border-radius: 6px;
  outline: none;
  background: var(--bg);
  transition: border-color 0.15s;
}}
.search-input:focus {{ border-color: var(--text-secondary); }}
.counter {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: var(--text-muted);
}}
/* GRID */
.grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 1px;
  border: 1px solid var(--border);
  max-width: 1600px;
  margin: 16px auto 0;
  background: var(--border);
}}
.card {{
  background: var(--bg);
  padding: 20px;
  cursor: pointer;
  position: relative;
  transition: background 0.15s;
  overflow: hidden;
}}
.card:hover {{ background: var(--surface); }}
.card-ghost {{
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100px;
  height: 100px;
  opacity: 0.07;
  pointer-events: none;
  color: var(--text-muted);
}}
.fav-star {{
  position: absolute; top: 10px; right: 10px;
  background: none; border: none;
  font-size: 16px; cursor: pointer;
  color: var(--border-dark);
  transition: color 0.15s;
  z-index: 2;
}}
.fav-star.is-fav {{ color: #b88010; }}
.card-num {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: var(--text-muted);
  margin-bottom: 6px;
  letter-spacing: 0.08em;
}}
.card-header {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}}
.card-name {{
  font-family: 'DM Serif Display', serif;
  font-size: 16px;
  color: var(--text);
  line-height: 1.2;
}}
.card-tag {{
  font-size: 10px;
  font-family: 'JetBrains Mono', monospace;
  padding: 2px 8px;
  border-radius: 3px;
  white-space: nowrap;
  flex-shrink: 0;
  letter-spacing: 0.04em;
}}
.card-desc {{
  font-size: 12px;
  color: var(--text-muted);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}
/* MODAL */
#overlay {{
  display: none;
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.4);
  z-index: 200;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(4px);
}}
#overlay.open {{ display: flex; }}
.modal {{
  background: var(--bg);
  border-radius: 12px;
  max-width: 720px;
  width: 90%;
  max-height: 85vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0,0,0,0.2);
}}
.modal-hero {{
  padding: 28px;
  border-radius: 12px 12px 0 0;
  position: relative;
  overflow: hidden;
}}
.modal-hero-svg {{
  position: absolute;
  right: 20px; top: 50%;
  transform: translateY(-50%);
  width: 220px; height: 155px;
  opacity: 0.25;
  pointer-events: none;
}}
.modal-cat-pill {{
  display: inline-block;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  padding: 3px 10px;
  border-radius: 4px;
  letter-spacing: 0.06em;
  margin-bottom: 12px;
  position: relative; z-index: 1;
}}
.modal-title {{
  font-family: 'DM Serif Display', serif;
  font-size: 28px;
  margin-bottom: 8px;
  position: relative; z-index: 1;
}}
.modal-desc {{
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  position: relative; z-index: 1;
}}
.modal-content {{
  padding: 20px 28px;
  display: flex;
  gap: 20px;
}}
.modal-main {{ flex: 1; }}
.modal-cta {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  text-decoration: none;
  padding: 10px 20px;
  border: 1px solid var(--border);
  border-radius: 8px;
  transition: all 0.15s;
}}
.modal-cta:hover {{
  background: var(--text);
  color: var(--bg);
  border-color: var(--text);
}}
.modal-meta {{
  width: 180px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 12px;
}}
.mm-label {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 9px;
  color: var(--text-muted);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}}
.mm-value {{ color: var(--text); font-weight: 500; }}
.modal-nav {{
  position: fixed;
  top: 50%;
  transform: translateY(-50%);
  width: 40px; height: 40px;
  border-radius: 50%;
  background: var(--bg);
  border: 1px solid var(--border);
  cursor: pointer;
  font-size: 18px;
  display: flex; align-items: center; justify-content: center;
  z-index: 201;
  transition: all 0.15s;
  color: var(--text-secondary);
}}
.modal-nav:hover {{ background: var(--text); color: var(--bg); }}
.modal-nav.prev {{ left: max(16px, calc(50% - 390px)); }}
.modal-nav.next {{ right: max(16px, calc(50% - 390px)); }}
.empty-state {{
  padding: 60px 20px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
  grid-column: 1 / -1;
}}
/* CANVAS LINK */
.canvas-link {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 14px;
  font-size: 12px; font-family: 'JetBrains Mono', monospace;
  color: var(--text-secondary);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  text-decoration: none;
  transition: all 0.15s;
  margin-left: auto;
}}
.canvas-link:hover {{ background: var(--text); color: var(--bg); border-color: var(--text); }}
@media (max-width: 768px) {{
  header {{ padding: 0 16px; }}
  .hero-section {{ padding: 32px 16px 20px; }}
  .hero-section h1 {{ font-size: 32px; }}
  .filters {{ padding: 0 16px; }}
  .search-wrap {{ padding: 8px 16px; }}
  .grid {{ margin: 16px 16px 0; }}
  .modal {{ width: 95%; }}
  .modal-content {{ flex-direction: column; }}
  .modal-meta {{ width: 100%; flex-direction: row; flex-wrap: wrap; gap: 16px; }}
  .modal-nav.prev {{ left: 8px; }}
  .modal-nav.next {{ right: 8px; }}
}}
</style>
{data_scripts}
<script src="svgs/thinking-merge.js"></script>
<script src="svgs/viz-templates.js"></script>
<script src="svgs/favorites.js"></script>
<script src="quotes.js"></script>
</head>
<body>

<header>
  <a class="logo" href="thinking.html">PMFrame.works</a>
  <div class="toggle-nav">
    <a href="index.html">100 产品框架</a>
    <a href="thinking.html" class="active">{total} 思维模型</a>
  </div>
  <a class="canvas-link" href="thinking-canvas.html">模型地图 &rarr;</a>
</header>

<div class="hero-section">
  <h1>{total} 个思维与认知模型</h1>
  <p class="subtitle" id="quote">人际信息传递障碍全景知识库 &mdash; 认知、心理、语言、社会、文化与制度性因素</p>
</div>

<div class="filters" id="filters"></div>
<div class="search-wrap">
  <input class="search-input" id="searchInput" type="text" placeholder="搜索模型 (Cmd+K)">
  <span class="counter" id="counter"></span>
</div>
<div class="grid" id="grid"></div>

<div id="overlay" onclick="if(event.target===this)closeModal()">
  <button class="modal-nav prev" id="prevBtn" onclick="event.stopPropagation();navModal(-1)">&lsaquo;</button>
  <div class="modal" id="modal"></div>
  <button class="modal-nav next" id="nextBtn" onclick="event.stopPropagation();navModal(1)">&rsaquo;</button>
</div>

<script>
'use strict';
var FW = THINKING_FW;
var catColors = {{
{",".join(cat_colors_js)}
}};

var _svgCache = {{}};
function getModelSVG(f) {{
  if (!_svgCache[f.slug]) {{
    _svgCache[f.slug] = renderViz(f.viz, f.steps, catColors[f.cat]);
  }}
  return _svgCache[f.slug];
}}

var active = 'all';
var searchQ = '';
var _modalIdx = -1;
var _filtered = [];

function cardHTML(f, globalIdx) {{
  var c = catColors[f.cat];
  var num = String(globalIdx + 1).padStart(3, '0');
  var starred = isFav(f.slug);
  return '<div class="card" onclick="showModal(' + globalIdx + ')">' +
    '<div class="card-ghost" data-slug="' + f.slug + '" data-viz="' + f.viz + '"></div>' +
    '<button class="fav-star ' + (starred ? 'is-fav' : '') + '" onclick="toggleFavAndRender(\\'' + f.slug + '\\',event)">' +
    (starred ? '\\u2605' : '\\u2606') +
    '</button>' +
    '<div class="card-num"># ' + num + '</div>' +
    '<div class="card-header">' +
      '<div class="card-name">' + f.n + '</div>' +
      '<span class="card-tag" style="background:' + c.bg + ';color:' + c.text + '">' + c.label + '</span>' +
    '</div>' +
    '<div class="card-desc">' + f.desc.substring(0, 60) + '\\u2026</div>' +
  '</div>';
}}

function render() {{
  var favOnly = active === 'fav';
  _filtered = FW.filter(function(f, i) {{
    if (favOnly) return isFav(f.slug);
    var catOk = active === 'all' || f.cat === active;
    var textOk = !searchQ || f.n.toLowerCase().includes(searchQ) || f.desc.toLowerCase().includes(searchQ);
    return catOk && textOk;
  }});
  var grid = document.getElementById('grid');
  if (_filtered.length === 0) {{
    grid.innerHTML = '<div class="empty-state">没有找到匹配的模型</div>';
  }} else {{
    grid.innerHTML = _filtered.map(function(f) {{
      var gi = FW.indexOf(f);
      return cardHTML(f, gi);
    }}).join('');
  }}
  document.getElementById('counter').textContent = _filtered.length + ' / ' + FW.length;
  // Load ghost SVGs
  setTimeout(loadGhostSvgs, 50);
}}

function loadGhostSvgs() {{
  document.querySelectorAll('.card-ghost').forEach(function(el) {{
    var slug = el.dataset.slug;
    var viz = el.dataset.viz;
    var f = FW.find(function(x) {{ return x.slug === slug; }});
    if (f) el.innerHTML = getModelSVG(f);
  }});
}}

function showModal(idx) {{
  _modalIdx = idx;
  var f = FW[idx];
  var c = catColors[f.cat];
  var m = THINKING_META[f.slug] || {{}};
  var starred = isFav(f.slug);
  var svgHtml = getModelSVG(f);

  document.getElementById('modal').innerHTML =
    '<div class="modal-hero" style="background:' + c.bg + '">' +
      '<div class="modal-hero-svg">' + svgHtml + '</div>' +
      '<div class="modal-cat-pill" style="background:white;color:' + c.text + '">' + c.label + '</div>' +
      '<div class="modal-title">' + f.n + '</div>' +
      '<div class="modal-desc">' + f.desc + '</div>' +
    '</div>' +
    '<div class="modal-content">' +
      '<div class="modal-main">' +
        '<a class="modal-cta" href="model-' + f.slug + '.html">深入了解 \\u2192</a>' +
      '</div>' +
      '<div class="modal-meta">' +
        (m.by ? '<div><div class="mm-label">研究者</div><div class="mm-value">' + m.by + '</div></div>' : '') +
        '<div><div class="mm-label">分类</div><div class="mm-value">' + (m.type || c.label) + '</div></div>' +
        (m.year ? '<div><div class="mm-label">年份</div><div class="mm-value">' + m.year + '</div></div>' : '') +
      '</div>' +
    '</div>';

  document.getElementById('overlay').classList.add('open');
  document.body.style.overflow = 'hidden';
}}

function closeModal() {{
  document.getElementById('overlay').classList.remove('open');
  document.body.style.overflow = '';
  _modalIdx = -1;
}}

function navModal(dir) {{
  var newIdx = _modalIdx + dir;
  if (newIdx >= 0 && newIdx < FW.length) showModal(newIdx);
}}

function toggleFavAndRender(slug, event) {{
  event.stopPropagation();
  toggleFav(slug);
  render();
}}

// Build filters
(function() {{
  var filtersEl = document.getElementById('filters');
  var counts = {{}};
  FW.forEach(function(f) {{ counts[f.cat] = (counts[f.cat] || 0) + 1; }});

  var html = '<button class="filter-btn active" onclick="setFilter(\\'all\\')">全部 (' + FW.length + ')</button>';
  html += '<button class="filter-btn fav-filter" onclick="setFilter(\\'fav\\')">\\u2605 收藏</button>';
  Object.keys(catColors).forEach(function(key) {{
    var c = catColors[key];
    html += '<button class="filter-btn" onclick="setFilter(\\'' + key + '\\')">' + c.label + ' (' + (counts[key] || 0) + ')</button>';
  }});
  filtersEl.innerHTML = html;
}})();

function setFilter(key) {{
  active = key;
  document.querySelectorAll('.filter-btn').forEach(function(b) {{ b.classList.remove('active'); }});
  event.target.classList.add('active');
  render();
}}

// Search
document.getElementById('searchInput').addEventListener('input', function(e) {{
  searchQ = e.target.value.toLowerCase().trim();
  render();
}});

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {{
  if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {{
    e.preventDefault();
    document.getElementById('searchInput').focus();
  }}
  if (_modalIdx >= 0) {{
    if (e.key === 'Escape') closeModal();
    if (e.key === 'ArrowLeft') navModal(-1);
    if (e.key === 'ArrowRight') navModal(1);
  }}
}});

render();
</script>

</body>
</html>'''


def generate_thinking_canvas(all_entries):
    """Generate thinking-canvas.html — scatter plot for 937 models."""
    # Assign canvas coordinates
    cat_ranges = {
        'cognitive-bias':   (5, 30, 55, 95),
        'memory-attention': (10, 35, 40, 85),
        'social-comm':      (30, 70, 50, 95),
        'language-logic':   (40, 80, 20, 70),
        'media-org':        (50, 90, 40, 85),
        'epistemology':     (60, 95, 60, 95),
        'neuroscience':     (5, 40, 15, 60),
        'edu-emotion':      (20, 60, 25, 75),
    }

    data_items = []
    for i, e in enumerate(all_entries):
        x_min, x_max, y_min, y_max = cat_ranges.get(e['cat'], (10, 90, 10, 90))
        h_val = int(hashlib.md5(e['slug'].encode()).hexdigest()[:8], 16)
        x = x_min + (h_val % 1000) / 1000 * (x_max - x_min)
        y = y_min + ((h_val >> 10) % 1000) / 1000 * (y_max - y_min)
        x = round(min(max(x, 2), 98), 1)
        y = round(min(max(y, 2), 98), 1)
        desc_short = e['fields'].get('definition', '')[:30]
        data_items.append(
            f"  {{s:'{e['slug']}',n:'{js_escape(e['cn'])}',c:'{e['cat']}',"
            f"d:'{js_escape(desc_short)}',x:{x},y:{y}}}"
        )

    cat_js = []
    for key, info in CATEGORIES.items():
        cat_js.append(f"  '{key}':{{bg:'{info['bg']}',text:'{info['text']}',border:'{info['border']}',label:'{info['label']}'}}")

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<title>模型地图 · PMFrame.works</title>
<link rel="stylesheet" href="fonts/main.css">
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--bg:#fff;--surface:#f8f7f4;--border:#e8e4de;--text:#1a1916;--text2:#6b6660;--text3:#9b9590}}
body{{font-family:'DM Sans',sans-serif;background:var(--bg);color:var(--text)}}
header{{position:sticky;top:0;z-index:50;background:var(--bg);border-bottom:1px solid var(--border);padding:0 32px;height:56px;display:flex;align-items:center;justify-content:space-between}}
.logo{{font-family:'DM Serif Display',serif;font-size:18px;color:var(--text);text-decoration:none}}
.toggle-nav{{display:flex;background:var(--surface);border:1px solid var(--border);border-radius:8px;overflow:hidden}}
.toggle-nav a{{padding:6px 16px;font-size:12px;font-family:'JetBrains Mono',monospace;text-decoration:none;color:var(--text2);transition:all .15s}}
.toggle-nav a.active{{background:var(--text);color:var(--bg)}}
.back-link{{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--text2);text-decoration:none}}
.filters{{display:flex;gap:6px;flex-wrap:wrap;padding:16px 32px;max-width:1600px;margin:0 auto}}
.filter-btn{{padding:5px 12px;font-size:11px;font-family:'JetBrains Mono',monospace;background:var(--surface);color:var(--text2);border:1px solid var(--border);border-radius:5px;cursor:pointer;transition:all .15s}}
.filter-btn:hover{{background:#f0ede8}}
.filter-btn.active{{background:var(--text);color:var(--bg);border-color:var(--text)}}
.canvas-wrap{{position:relative;max-width:1500px;margin:0 auto;padding:0 32px 32px}}
.canvas{{position:relative;width:100%;padding-bottom:55%;background:var(--surface);border:1px solid var(--border);border-radius:10px;overflow:hidden}}
.dot{{position:absolute;width:7px;height:7px;border-radius:50%;transform:translate(-50%,-50%);cursor:pointer;transition:all .15s;z-index:2;text-decoration:none}}
.dot:hover{{transform:translate(-50%,-50%) scale(2.5);z-index:10}}
.tooltip{{display:none;position:absolute;background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:10px 14px;box-shadow:0 4px 12px rgba(0,0,0,.1);z-index:100;width:220px;pointer-events:none}}
.tooltip.show{{display:block}}
.tt-name{{font-family:'DM Serif Display',serif;font-size:14px;margin-bottom:4px}}
.tt-cat{{font-size:10px;font-family:'JetBrains Mono',monospace;padding:2px 6px;border-radius:3px;display:inline-block;margin-bottom:4px}}
.tt-desc{{font-size:11px;color:var(--text2);line-height:1.4}}
.axis-label{{position:absolute;font-family:'JetBrains Mono',monospace;font-size:10px;color:var(--text3);letter-spacing:.05em}}
.ax-left{{left:12px;bottom:50%;transform:rotate(-90deg) translateX(50%);transform-origin:left center}}
.ax-bottom{{bottom:8px;left:50%;transform:translateX(-50%)}}
.quad-label{{position:absolute;font-family:'JetBrains Mono',monospace;font-size:9px;color:var(--text3);opacity:.5}}
@media(max-width:768px){{header{{padding:0 16px}}.filters{{padding:12px 16px}}.canvas-wrap{{padding:0 16px 16px}}.canvas{{padding-bottom:80%}}}}
</style>
</head>
<body>
<header>
  <a class="logo" href="thinking.html">PMFrame.works</a>
  <div class="toggle-nav">
    <a href="index.html">100 产品框架</a>
    <a href="thinking.html" class="active">{len(all_entries)} 思维模型</a>
  </div>
  <a class="back-link" href="thinking.html">&larr; 返回列表</a>
</header>
<div class="filters" id="filters"></div>
<div class="canvas-wrap">
  <div class="canvas" id="canvas">
    <div class="axis-label ax-left">&uarr; 社会影响 Social Impact</div>
    <div class="axis-label ax-bottom">&larr; 个体认知 Individual &nbsp;&nbsp;&nbsp;&nbsp; 系统思维 Systemic &rarr;</div>
    <div class="quad-label" style="top:12px;left:16px">社会 &middot; 个体</div>
    <div class="quad-label" style="top:12px;right:16px">社会 &middot; 系统</div>
    <div class="quad-label" style="bottom:24px;left:16px">认知 &middot; 个体</div>
    <div class="quad-label" style="bottom:24px;right:16px">认知 &middot; 系统</div>
  </div>
  <div class="tooltip" id="tooltip">
    <div class="tt-name" id="ttName"></div>
    <div class="tt-cat" id="ttCat"></div>
    <div class="tt-desc" id="ttDesc"></div>
  </div>
</div>
<script>
var DATA=[
{",".join(data_items)}
];
var CATS={{
{",".join(cat_js)}
}};
var activeCat='all';
var canvas=document.getElementById('canvas');
var tooltip=document.getElementById('tooltip');

DATA.forEach(function(fw){{
  var c=CATS[fw.c];
  var a=document.createElement('a');
  a.className='dot';
  a.href='model-'+fw.s+'.html';
  a.style.left=fw.x+'%';
  a.style.bottom=fw.y+'%';
  a.style.background=c.text;
  a.dataset.cat=fw.c;
  a.dataset.slug=fw.s;
  a.addEventListener('mouseenter',function(e){{
    document.getElementById('ttName').textContent=fw.n;
    var catEl=document.getElementById('ttCat');
    catEl.textContent=c.label;
    catEl.style.background=c.bg;
    catEl.style.color=c.text;
    document.getElementById('ttDesc').textContent=fw.d;
    tooltip.classList.add('show');
    var rect=canvas.getBoundingClientRect();
    var x=e.clientX-rect.left+16;
    var y=e.clientY-rect.top-60;
    if(x+230>rect.width) x=x-250;
    if(y<0) y=y+80;
    tooltip.style.left=x+'px';
    tooltip.style.top=y+'px';
  }});
  a.addEventListener('mouseleave',function(){{
    tooltip.classList.remove('show');
  }});
  canvas.appendChild(a);
}});

// Filters
(function(){{
  var filtersEl=document.getElementById('filters');
  var counts={{}};
  DATA.forEach(function(fw){{counts[fw.c]=(counts[fw.c]||0)+1}});
  var html='<button class="filter-btn active" onclick="filterDots(\\'all\\',this)">全部 ('+DATA.length+')</button>';
  Object.keys(CATS).forEach(function(k){{
    html+='<button class="filter-btn" onclick="filterDots(\\''+k+'\\',this)">'+CATS[k].label+' ('+(counts[k]||0)+')</button>';
  }});
  filtersEl.innerHTML=html;
}})();

function filterDots(cat,btn){{
  activeCat=cat;
  document.querySelectorAll('.filter-btn').forEach(function(b){{b.classList.remove('active')}});
  btn.classList.add('active');
  document.querySelectorAll('.dot').forEach(function(d){{
    if(cat==='all'||d.dataset.cat===cat){{
      d.style.display='';d.style.opacity='1';
    }}else{{
      d.style.opacity='0.1';
    }}
  }});
}}
</script>
</body>
</html>'''


def add_toggle_to_index():
    """Add collection toggle to existing index.html."""
    index_path = os.path.join(OUT_DIR, 'index.html')
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if toggle already added
    if 'toggle-nav' in content:
        print("  Toggle already present in index.html")
        return

    # Add toggle CSS
    toggle_css = '''
/* Collection Toggle */
.toggle-nav { display: flex; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
.toggle-nav a { padding: 6px 16px; font-size: 12px; font-family: 'JetBrains Mono', monospace; text-decoration: none; color: var(--text-secondary); transition: all 0.15s; letter-spacing: 0.02em; }
.toggle-nav a.active { background: var(--text); color: var(--bg); }
.toggle-nav a:hover:not(.active) { background: var(--surface2); }
'''

    # Insert CSS before </style>
    content = content.replace('</style>', toggle_css + '</style>', 1)

    # Add toggle HTML after header opening
    toggle_html = '''
  <div class="toggle-nav">
    <a href="index.html" class="active">100 产品框架</a>
    <a href="thinking.html">937 思维模型</a>
  </div>'''

    # Find the header's canvas link and insert toggle before it
    if 'canvas-link' in content:
        content = content.replace(
            '<a class="canvas-link"',
            toggle_html + '\n  <a class="canvas-link"',
            1
        )
    else:
        # Fallback: insert after logo
        content = content.replace('</header>', toggle_html + '\n</header>', 1)

    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("  Added toggle to index.html")


if __name__ == '__main__':
    main()
