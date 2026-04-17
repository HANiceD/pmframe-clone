/* progress-dots.js — dynamic footer dots with localStorage visit tracking */
(function () {
  'use strict';

  var FRAMEWORKS = [
    { slug: 'design-thinking', name: '设计思维' },
    { slug: 'user-journey-map', name: '用户旅程地图' },
    { slug: 'empathy-map', name: '同理心地图' },
    { slug: 'jtbd', name: 'JTBD（任务驱动）' },
    { slug: 'user-interview-five-questions', name: '用户访谈五问法' },
    { slug: 'kano-model', name: 'Kano 模型' },
    { slug: 'service-blueprint', name: '服务蓝图' },
    { slug: 'contextual-inquiry', name: '情境调查法' },
    { slug: 'affinity-diagram', name: '亲和图（KJ 法）' },
    { slug: 'diary-study', name: '日记研究法' },
    { slug: 'musk-five-steps', name: '马斯克五步法' },
    { slug: 'five-why', name: '5 Why 分析' },
    { slug: 'hmw', name: 'HMW 问题框架' },
    { slug: 'pov-statement', name: 'POV 陈述' },
    { slug: 'issue-tree', name: '问题树（Issue Tree）' },
    { slug: 'iceberg-model', name: '冰山模型' },
    { slug: 'double-diamond', name: 'Double Diamond' },
    { slug: 'rca', name: '根本原因分析（RCA）' },
    { slug: 'cynefin', name: 'Cynefin 框架' },
    { slug: 'jobs-scoping', name: '任务界定法' },
    { slug: 'scamper', name: 'SCAMPER' },
    { slug: 'six-thinking-hats', name: '六顶思考帽' },
    { slug: 'reverse-brainstorming', name: '逆向头脑风暴' },
    { slug: 'crazy-eights', name: 'Crazy 8s' },
    { slug: 'value-proposition-canvas', name: '价值主张画布' },
    { slug: 'analogical-thinking', name: '类比思维' },
    { slug: 'how-now-wow', name: 'How Now Wow 矩阵' },
    { slug: 'opportunity-solution-tree', name: '机会解决方案树' },
    { slug: 'story-spine', name: '故事骨架法' },
    { slug: 'triz', name: 'TRIZ 创新矩阵' },
    { slug: 'pain-solution-matrix', name: '痛苦解决方案矩阵' },
    { slug: 'lean-startup-mvp', name: '精益创业 MVP' },
    { slug: 'mental-models', name: '心智模型' },
    { slug: 'ab-testing', name: 'A/B 测试框架' },
    { slug: 'assumption-validation-board', name: '假设验证板' },
    { slug: 'usability-testing-five-users', name: '用户测试五法则' },
    { slug: 'wizard-of-oz', name: 'Wizard of Oz 测试' },
    { slug: 'north-star-metric', name: '北极星指标框架' },
    { slug: 'validated-learning-loop', name: '验证学习循环' },
    { slug: 'lean-canvas', name: '精益画布' },
    { slug: 'problem-solution-fit', name: '问题-方案契合' },
    { slug: 'task-completion-rate', name: '任务完成率测试' },
    { slug: 'user-story-map', name: '用户故事地图' },
    { slug: 'rice', name: 'RICE 优先级模型' },
    { slug: 'moscow', name: 'MoSCoW 方法' },
    { slug: 'impact-effort-matrix', name: 'Impact Effort 矩阵' },
    { slug: 'sprint', name: 'Sprint 冲刺框架' },
    { slug: 'google-design-sprint', name: 'Google Design Sprint' },
    { slug: 'shape-up', name: 'Shape Up' },
    { slug: 'now-next-later', name: 'NOW-NEXT-LATER 路线图' },
    { slug: 'daci', name: 'DACI 决策框架' },
    { slug: 'ice', name: 'ICE 评分模型' },
    { slug: 'ogsm', name: 'OGSM 战略规划' },
    { slug: 'circles', name: 'CIRCLES 方法' },
    { slug: 'working-backwards', name: '反向工作法' },
    { slug: 'event-storming', name: '事件风暴' },
    { slug: 'aarrr', name: 'AARRR 海盗指标' },
    { slug: 'growth-flywheel', name: '增长飞轮' },
    { slug: 'hook-model', name: 'Hook 上钩模型' },
    { slug: 'pmf', name: 'PMF 框架' },
    { slug: 'competitive-positioning-map', name: '竞争定位地图' },
    { slug: 'blue-ocean-errc', name: '蓝海策略（ERRC）' },
    { slug: 'ltv-cac', name: 'LTV-CAC 框架' },
    { slug: 'gtm', name: 'GTM 上市策略' },
    { slug: 'network-effects', name: '网络效应' },
    { slug: 'storybrand', name: 'StoryBrand 故事品牌' },
    { slug: 'stp', name: 'STP 市场定位' },
    { slug: 'fogg-behavior-model', name: 'Fogg 行为模型' },
    { slug: 'jtbd-growth-matrix', name: 'JTBD 增长矩阵' },
    { slug: 'empathy-driven-roadmap', name: '同理心路线图' },
    { slug: 'first-principles', name: '第一性原理' },
    { slug: 'systems-thinking', name: '系统思维' },
    { slug: 'wardley-mapping', name: 'Wardley 战略地图' },
    { slug: 'three-horizons', name: 'Three Horizons 三视野' },
    { slug: 'platform-ecosystem-canvas', name: '平台生态系统画布' },
    { slug: 'business-model-canvas', name: '商业模式画布' },
    { slug: 'product-lifecycle', name: '产品生命周期管理' },
    { slug: 'antifragile-design', name: '反脆弱设计' },
    { slug: 'theory-of-constraints', name: '约束理论' },
    { slug: 'systems-archetypes', name: '系统基模' },
    { slug: 'jobs-portfolio', name: '创新组合平衡' },
    { slug: 'morphological-chart', name: '形态图法' },
    { slug: 'innovation-diffusion-curve', name: '创新扩散曲线' },
    { slug: 'four-actions-framework', name: '四行动框架' },
    { slug: 'snap', name: 'SNAP 决策框架' },
    { slug: 'feature-priority-pyramid', name: '特性优先级金字塔' },
    { slug: 'threshold-of-viable-ideas', name: '创意可行性门槛' },
    { slug: 'porter-five-forces', name: '波特五力模型' },
    { slug: 'pestle', name: 'PESTLE 分析' },
    { slug: 'swot', name: 'SWOT 分析' },
    { slug: 'persona', name: '用户画像（Persona）' },
    { slug: 'competitive-analysis', name: '竞品分析框架' },
    { slug: 'elevator-pitch', name: '电梯演讲模板' },
    { slug: 'heart', name: 'HEART 框架' },
    { slug: 'pure', name: 'PURE 可用性评估' },
    { slug: 'priority-quadrant', name: '需求优先级四象限' },
    { slug: 'user-feedback-loop', name: '用户反馈闭环' },
    { slug: 'ansoff-matrix', name: 'Ansoff 增长矩阵' },
    { slug: 'value-chain-analysis', name: '价值链分析' },
    { slug: 'lean-ux-canvas', name: 'Lean UX 画布' }
  ];

  var TOTAL = FRAMEWORKS.length;  // 100
  var ANCHOR = 5;
  var WSIZE = 15;
  var STORAGE_KEY = 'pmf_visited';

  /* ── localStorage helpers ── */
  function getVisited() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) { return []; }
  }
  function markVisited(slug) {
    var arr = getVisited();
    if (arr.indexOf(slug) === -1) arr.push(slug);
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(arr)); } catch (e) {}
    return arr;
  }

  /* ── Sliding-window dot positions (always 25 dots + 2 ellipses) ── */
  function dotPositions(n) {
    var WIN_MIN = ANCHOR + 1;          // 6
    var WIN_MAX = TOTAL - ANCHOR;      // 95
    var wstart, wend;

    if (n <= ANCHOR) {
      wstart = WIN_MIN; wend = WIN_MIN + WSIZE - 1;       // 6-20
    } else if (n > WIN_MAX) {
      wend = WIN_MAX; wstart = WIN_MAX - WSIZE + 1;       // 81-95
    } else {
      wstart = Math.max(WIN_MIN, n - Math.floor(WSIZE / 2));
      wend = Math.min(WIN_MAX, wstart + WSIZE - 1);
      if (wend - wstart < WSIZE - 1) wstart = Math.max(WIN_MIN, wend - WSIZE + 1);
    }

    // Build ordered list: 5 leading + ··· + 15 window + ··· + 5 trailing
    var positions = [];
    var i;
    for (i = 1; i <= ANCHOR; i++) positions.push(i);
    positions.push('ell');
    for (i = wstart; i <= wend; i++) positions.push(i);
    positions.push('ell');
    for (i = TOTAL - ANCHOR + 1; i <= TOTAL; i++) positions.push(i);
    return positions;
  }

  /* ── Extract slug from URL ── */
  function currentSlug() {
    var path = window.location.pathname;
    var file = path.split('/').pop() || '';
    // Support both local (.html) and Cloudflare (no extension)
    var m = file.match(/^framework-(.+?)(?:\.html)?$/);
    return m ? m[1] : null;
  }

  /* ── Render ── */
  function init() {
    var slug = currentSlug();
    if (!slug) return;

    var idx = -1;
    for (var i = 0; i < TOTAL; i++) {
      if (FRAMEWORKS[i].slug === slug) { idx = i; break; }
    }
    if (idx === -1) return;

    var n = idx + 1; // 1-based position
    var visitedArr = markVisited(slug);
    var visitedSet = {};
    for (var v = 0; v < visitedArr.length; v++) visitedSet[visitedArr[v]] = true;

    // Generate dots
    var positions = dotPositions(n);
    var dotsRow = document.querySelector('.fc-progress-row');
    if (!dotsRow) return;

    var html = '';
    for (var p = 0; p < positions.length; p++) {
      var pos = positions[p];
      if (pos === 'ell') {
        html += '<span class="fc-ell">\u00b7\u00b7\u00b7</span>';
      } else {
        var fwSlug = FRAMEWORKS[pos - 1].slug;
        var cls = 'fc-dot';
        if (pos === n) cls += ' current';
        else if (visitedSet[fwSlug]) cls += ' visited';
        html += '<div class="' + cls + '"></div>';
      }
    }
    dotsRow.innerHTML = html;

    // Progress label
    var label = document.querySelector('.fc-progress-label');
    if (label) label.textContent = n + ' / ' + TOTAL + ' \u4E2A\u6846\u67B6';

    // Next link
    var nextLink = document.querySelector('.fc-next-link');
    if (nextLink) {
      if (n < TOTAL) {
        var next = FRAMEWORKS[idx + 1];
        nextLink.href = 'framework-' + next.slug + '.html';
        nextLink.querySelector('.fc-nl-title').textContent = next.name + ' #' + String(n + 1).replace(/^(\d)$/, '0$1');
      } else {
        nextLink.href = 'index.html';
        nextLink.querySelector('.fc-nl-label').textContent = '\u8FD4\u56DE\u6846\u67B6\u5217\u8868';
        nextLink.querySelector('.fc-nl-title').textContent = '\u5168\u90E8 100 \u4E2A\u6846\u67B6';
      }
      nextLink.style.display = '';
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
