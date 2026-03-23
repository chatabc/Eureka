from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_report_payload(result: dict[str, Any], provider: str, model: str) -> dict[str, Any]:
    return {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "provider": provider,
            "model": model,
        },
        **result,
    }


def write_json_report(payload: dict[str, Any], path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def write_markdown_report(payload: dict[str, Any], path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_markdown_report(payload), encoding="utf-8")
    return output_path


def write_html_viewer(payload: dict[str, Any], path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html_viewer(payload), encoding="utf-8")
    return output_path


def render_markdown_report(payload: dict[str, Any]) -> str:
    metadata = payload.get("metadata", {})
    lines = [
        "# Eureka Benchmark Report",
        "",
        f"- Generated at: `{metadata.get('generated_at', 'unknown')}`",
        f"- Provider: `{metadata.get('provider', 'unknown')}`",
        f"- Model: `{metadata.get('model', 'unknown')}`",
        f"- Task count: `{payload.get('task_count', 0)}`",
        "",
    ]

    summary = payload.get("summary", {})
    if summary:
        lines.extend([
            "## Aggregate Summary",
            "",
            "**Direct Prompt Average Scores**",
            "",
            _render_score_list(summary.get("direct_prompt", {})),
            "",
        ])
        for variant_name, scores in summary.get("variants", {}).items():
            lines.extend([
                f"**Variant: `{variant_name}`**",
                "",
                _render_score_list(scores),
                "",
            ])

    for index, item in enumerate(payload.get("results", []), start=1):
        task = item.get("task", {})
        direct = item.get("direct_prompt", {})
        variants = item.get("variants", {})
        lines.extend([
            f"## Task {index}",
            "",
            f"**Type**: `{task.get('task_type', 'unknown')}`",
            "",
            task.get("prompt", ""),
            "",
            "**Direct Prompt Scores**",
            "",
            _render_score_list(direct.get("scores", {})),
            "",
        ])
        for variant_name, variant in variants.items():
            plan = variant.get("selected_candidate", {}).get("plan", {})
            lines.extend([
                f"### Variant: `{variant_name}`",
                "",
                variant.get("selected_candidate", {}).get("proposal", ""),
                "",
                _render_score_list(variant.get("scores", {})),
                "",
            ])
            if plan:
                lines.extend([
                    "**Execution Path**",
                    "",
                    "\n".join(f"- {item}" for item in plan.get("execution_path", [])) or "- No execution path",
                    "",
                    "**Validation Plan**",
                    "",
                    "\n".join(f"- {item}" for item in plan.get("validation_plan", [])) or "- No validation plan",
                    "",
                ])
            workflow_steps = variant.get("workflow_steps", [])
            if workflow_steps:
                lines.extend([
                    "**Workflow Steps**",
                    "",
                    "\n".join(
                        f"- `{step.get('step_type', '')}`: {step.get('output_summary', '')}" for step in workflow_steps
                    ),
                    "",
                ])

    return "\n".join(lines).rstrip() + "\n"


def render_html_viewer(payload: dict[str, Any]) -> str:
    json_blob = json.dumps(payload, ensure_ascii=False)
    html = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Eureka Research Console</title>
  <style>
    :root {
      --bg: #f7f4ec;
      --panel: #fffdf8;
      --ink: #1f2430;
      --muted: #6d7485;
      --line: #d8d0c1;
      --accent: #1d6b57;
      --accent-soft: #e3f1ec;
      --warm: #d98f3d;
      --shadow: 0 12px 30px rgba(31, 36, 48, 0.08);
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: Georgia, "Times New Roman", serif; background: linear-gradient(180deg, #f0eadb 0%, var(--bg) 40%, #f6f1e8 100%); color: var(--ink); }
    .shell { max-width: 1380px; margin: 0 auto; padding: 32px 20px 64px; }
    .hero, .toolbar, .task, .summary-panel { border: 1px solid var(--line); background: rgba(255,255,255,0.78); box-shadow: var(--shadow); border-radius: 24px; }
    .hero { padding: 24px 28px; }
    .hero h1 { margin: 0 0 8px; font-size: 42px; }
    .hero p { margin: 0; color: var(--muted); font-size: 17px; }
    .meta, .summary-grid, .scores, .variants, .trace-grid { display: grid; gap: 12px; }
    .meta { grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); margin-top: 20px; }
    .meta-card, .summary-card, .score, .trace-card { background: var(--panel); border: 1px solid var(--line); border-radius: 18px; padding: 14px 16px; }
    .meta-label, .eyebrow { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; }
    .meta-value { margin-top: 6px; font-size: 18px; }
    .toolbar { margin-top: 18px; padding: 18px 20px; display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
    .toolbar label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 6px; }
    .toolbar select { width: 100%; padding: 10px 12px; border-radius: 14px; border: 1px solid var(--line); background: #fffdfa; }
    .summary-panel { margin-top: 20px; padding: 20px; }
    .summary-panel h2 { margin: 0 0 14px; }
    .summary-grid { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
    .summary-card h3 { margin: 0 0 8px; font-size: 16px; }
    .summary-card ul { margin: 0; padding-left: 18px; }
    .summary-card li { margin: 4px 0; }
    .task { margin-top: 22px; padding: 22px; }
    .task h2 { margin: 0 0 10px; font-size: 28px; }
    .task-type { display: inline-block; padding: 6px 10px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); font-size: 12px; letter-spacing: 0.06em; text-transform: uppercase; }
    .prompt { margin-top: 14px; padding: 16px; border-left: 4px solid var(--warm); background: #fbf7ef; border-radius: 14px; }
    .top-grid { display: grid; grid-template-columns: 1fr; gap: 18px; margin-top: 18px; }
    .panel { border: 1px solid var(--line); border-radius: 18px; padding: 16px; background: #fffdfa; }
    .panel h3 { margin: 0 0 10px; font-size: 18px; }
    .scores { grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); margin-top: 12px; }
    .score strong { display: block; font-size: 18px; color: var(--accent); }
    .variants { margin-top: 18px; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }
    .variant { border: 1px solid var(--line); border-radius: 18px; padding: 16px; background: linear-gradient(180deg, #fffdf8, #faf5ea); }
    .variant.selected { outline: 2px solid var(--accent); }
    .variant h4 { margin: 0 0 10px; font-size: 16px; }
    .trace-grid { margin-top: 12px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
    .trace-card strong { display: block; margin-bottom: 4px; }
    details { margin-top: 10px; border-top: 1px dashed var(--line); padding-top: 10px; }
    summary { cursor: pointer; color: var(--accent); font-weight: bold; }
    ul { margin: 8px 0 0 18px; padding: 0; }
    li { margin: 4px 0; }
    code { font-family: Consolas, monospace; }
    @media (max-width: 900px) { .hero h1 { font-size: 32px; } }
  </style>
</head>
<body>
  <div class="shell">
    <section class="hero">
      <h1>Eureka Research Console</h1>
      <p>Transparent benchmark, research grounding, and process visibility for creativity-agent experiments.</p>
      <div class="meta" id="meta"></div>
    </section>

    <section class="toolbar">
      <div>
        <label for="taskType">Task Type</label>
        <select id="taskType"></select>
      </div>
      <div>
        <label for="variantFocus">Variant Focus</label>
        <select id="variantFocus"></select>
      </div>
      <div>
        <label for="sortBy">Sort Tasks By</label>
        <select id="sortBy">
          <option value="index">Original Order</option>
          <option value="task_type">Task Type</option>
          <option value="direct_usefulness">Direct Usefulness</option>
          <option value="focused_usefulness">Focused Variant Usefulness</option>
          <option value="focused_novelty">Focused Variant Novelty</option>
        </select>
      </div>
    </section>

    <section class="summary-panel">
      <h2>Aggregate Summary</h2>
      <div class="summary-grid" id="summaryGrid"></div>
    </section>

    <section id="tasks"></section>
  </div>

  <script>
    const payload = __PAYLOAD__;
    const state = { taskType: 'all', variantFocus: 'full_eureka', sortBy: 'index' };
    const metaEl = document.getElementById('meta');
    const taskTypeEl = document.getElementById('taskType');
    const variantFocusEl = document.getElementById('variantFocus');
    const sortByEl = document.getElementById('sortBy');
    const summaryGridEl = document.getElementById('summaryGrid');
    const tasksEl = document.getElementById('tasks');

    function scoreCards(scores) {
      return Object.entries(scores || {}).map(([key, value]) => `<div class="score"><span>${key}</span><strong>${value}</strong></div>`).join('');
    }

    function list(items, formatter) {
      if (!items || !items.length) return '<p>None</p>';
      return `<ul>${items.map(item => `<li>${formatter(item)}</li>`).join('')}</ul>`;
    }

    function workflowCards(steps) {
      if (!steps || !steps.length) return '<p>No workflow trace</p>';
      return `<div class="trace-grid">${steps.map(step => `<div class="trace-card"><div class="eyebrow">${step.step_type}</div><strong>${step.summary}</strong><div>${step.output_summary || ''}</div></div>`).join('')}</div>`;
    }

    function buildMeta() {
      metaEl.innerHTML = [
        ['Generated', payload.metadata.generated_at],
        ['Provider', payload.metadata.provider],
        ['Model', payload.metadata.model],
        ['Tasks', payload.task_count],
      ].map(([label, value]) => `<div class="meta-card"><div class="meta-label">${label}</div><div class="meta-value">${value}</div></div>`).join('');
    }

    function buildControls() {
      const taskTypes = ['all', ...(payload.task_types || [])];
      taskTypeEl.innerHTML = taskTypes.map(type => `<option value="${type}">${type}</option>`).join('');
      variantFocusEl.innerHTML = (payload.variant_names || []).map(name => `<option value="${name}">${name}</option>`).join('');
      taskTypeEl.value = state.taskType;
      variantFocusEl.value = state.variantFocus;
      sortByEl.value = state.sortBy;
      taskTypeEl.onchange = () => { state.taskType = taskTypeEl.value; render(); };
      variantFocusEl.onchange = () => { state.variantFocus = variantFocusEl.value; render(); };
      sortByEl.onchange = () => { state.sortBy = sortByEl.value; render(); };
    }

    function buildSummary() {
      const direct = payload.summary?.direct_prompt || {};
      const variants = payload.summary?.variants || {};
      const cards = [`<div class="summary-card"><div class="eyebrow">Baseline</div><h3>direct_prompt</h3><ul>${Object.entries(direct).map(([k,v]) => `<li><code>${k}</code>: ${v}</li>`).join('')}</ul></div>`];
      for (const [name, scores] of Object.entries(variants)) {
        cards.push(`<div class="summary-card"><div class="eyebrow">Variant</div><h3>${name}</h3><ul>${Object.entries(scores).map(([k,v]) => `<li><code>${k}</code>: ${v}</li>`).join('')}</ul></div>`);
      }
      summaryGridEl.innerHTML = cards.join('');
    }

    function sortResults(results) {
      const rows = [...results];
      rows.sort((a, b) => {
        if (state.sortBy === 'task_type') return (a.task.task_type || '').localeCompare(b.task.task_type || '');
        if (state.sortBy === 'direct_usefulness') return (b.direct_prompt.scores.usefulness || 0) - (a.direct_prompt.scores.usefulness || 0);
        if (state.sortBy === 'focused_usefulness') return ((b.variants[state.variantFocus]?.scores.usefulness) || 0) - ((a.variants[state.variantFocus]?.scores.usefulness) || 0);
        if (state.sortBy === 'focused_novelty') return ((b.variants[state.variantFocus]?.scores.novelty_proxy) || 0) - ((a.variants[state.variantFocus]?.scores.novelty_proxy) || 0);
        return 0;
      });
      return rows;
    }

    function renderTasks() {
      let results = payload.results || [];
      if (state.taskType !== 'all') results = results.filter(item => item.task.task_type === state.taskType);
      results = sortResults(results);
      tasksEl.innerHTML = results.map((item, index) => {
        const focused = item.variants[state.variantFocus] || {};
        const focusedPlan = focused.selected_candidate?.plan || {};
        const variantsHtml = Object.entries(item.variants || {}).map(([name, variant]) => {
          const plan = variant.selected_candidate?.plan || {};
          return `<div class="variant ${name === state.variantFocus ? 'selected' : ''}"><h4>${name}</h4><p>${variant.selected_candidate?.proposal || ''}</p><div class="scores">${scoreCards(variant.scores)}</div><details><summary>Transparent process</summary><p><strong>Brief</strong>: ${variant.clarified_brief?.objective || ''}</p><p><strong>Evidence</strong></p>${list(variant.evidence_items, item => `<code>${item.id}</code>: ${item.summary}`)}<p><strong>Relationships</strong></p>${list(variant.relationship_edges, item => `<code>${item.relationship_type}</code>: ${item.source_evidence_id} -> ${item.target_evidence_id} (${item.explanation})`)}<p><strong>Hypotheses</strong></p>${list(variant.hypotheses, item => `<code>${item.id}</code>: ${item.statement}`)}<p><strong>Execution Path</strong></p>${list(plan.execution_path, item => item)}<p><strong>Validation</strong></p>${list(plan.validation_plan, item => item)}${workflowCards(variant.workflow_steps)}</details></div>`;
        }).join('');
        return `<section class="task"><h2>Task ${index + 1}</h2><span class="task-type">${item.task.task_type}</span><div class="prompt">${item.task.prompt}</div><div class="top-grid"><div class="panel"><h3>Direct Prompt Baseline</h3><p>${item.direct_prompt.output_text}</p><div class="scores">${scoreCards(item.direct_prompt.scores)}</div></div><div class="panel"><h3>Focused Variant: ${state.variantFocus}</h3><p>${focused.selected_candidate?.proposal || ''}</p><div class="scores">${scoreCards(focused.scores || {})}</div><p><strong>Novel relationship</strong>: ${focusedPlan.novel_relationship || ''}</p></div></div><div class="variants">${variantsHtml}</div></section>`;
      }).join('');
    }

    function render() { buildSummary(); renderTasks(); }
    buildMeta(); buildControls(); render();
  </script>
</body>
</html>
'''
    return html.replace('__PAYLOAD__', json_blob)


def _render_score_list(scores: dict[str, Any]) -> str:
    if not scores:
        return "- No scores"
    return "\n".join(f"- `{key}`: `{value}`" for key, value in scores.items())
