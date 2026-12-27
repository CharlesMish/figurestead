import { panelContract } from "./figure.js";
import { utcTimeLabel } from "./factual-description.js";

const el = (name, text) => { const node = document.createElement(name); if (text != null) node.textContent = text; return node; };

function appendTable(root, panel, description, { interactive = false } = {}) {
  if (!description?.headers?.length || !Array.isArray(description.rows)) return;
  const table = el("table");
  table.append(el("caption", `${panel.spec.title || panel.renderer} data`));
  const head = el("thead"), body = el("tbody"), headingRow = el("tr");
  // The public description retains numeric coordinates. Show the same UTC
  // instants as the gap summary in both visible and screen-reader tables.
  const showTime = panel.renderer === "line" && panel.xScale?.type === "time"
    && panel.data.series.some((item) => item.y.includes(null));
  description.headers.forEach((value, index) => {
    const utc = showTime && index === 0 && !/\bUTC\b/i.test(value);
    headingRow.append(el("th", utc ? `${value} (UTC)` : value));
  });
  head.append(headingRow);
  description.rows.forEach((row) => {
    const tr = el("tr");
    row.forEach((value, index) => {
      const text = showTime && index === 0 ? utcTimeLabel(value) : String(value);
      const cell = el(index === 0 ? "th" : "td", text);
      if (index === 0) cell.scope = "row";
      tr.append(cell);
    });
    body.append(tr);
  });
  table.append(head, body);
  if (!interactive) { root.append(table); return; }
  const details = el("details"), summary = el("summary", `View ${panel.spec.title || panel.renderer} data`);
  details.append(summary, table); root.append(details);
}

function annotationCoordinates(item, composedPanel, focusIndex) {
  const composed = composedPanel?.composedAnnotations?.[focusIndex];
  if (!item.anchorId) {
    if (composed?.status !== "authored-coordinate") return null;
    // Plot fractions locate an annotation in the panel, not in the data domain.
    return item.space === "plot" ? { space: "plot" } : { x: item.x, y: item.y };
  }
  if (!composed?.boundMarkId) return null;
  const mark = composedPanel.marks?.find((candidate) => candidate.id === composed.boundMarkId);
  if (!mark) return null;
  const x = mark.x ?? mark.group ?? mark.xCategory ?? mark.evidence?.x ?? mark.evidence?.group;
  const y = mark.y ?? mark.yCategory ?? mark.evidence?.y ?? mark.evidence?.yCategory;
  const usable = (value) => (typeof value === "number" && Number.isFinite(value)) || (typeof value === "string" && value.length > 0);
  return usable(x) && usable(y) ? { x, y } : null;
}

export function prepareAccessibilityCompanion(canvas, contract, registry, { visible = false, table = true, composedScene = null, descriptions = null } = {}) {
  const id = `figurestead-${Math.random().toString(36).slice(2)}`, root = el("section");
  root.className = visible ? "figurestead-accessibility" : "figurestead-accessibility figurestead-sr-only";
  if (!visible) Object.assign(root.style, { position: "absolute", width: "1px", height: "1px", padding: "0", margin: "-1px", overflow: "hidden", clip: "rect(0, 0, 0, 0)", whiteSpace: "nowrap", border: "0" });
  const title = el("h2", contract.spec.title); title.id = `${id}-title`; root.append(title);
  if (contract.spec.subtitle) root.append(el("p", contract.spec.subtitle));
  const description = el("p", `${contract.panels.length}-panel scientific figure.`); description.id = `${id}-description`; root.append(description);
  if (contract.spec.description) root.append(el("p", `Authored context: ${contract.spec.description}`));
  if (contract.spec.note) root.append(el("p", `Source note: ${contract.spec.note}`));
  contract.panels.forEach((panel, index) => {
    const section = el("section"), panelTitle = panel.spec.title || `${panel.renderer.replaceAll("_", " ")} panel`, definition = registry.get(panel.renderer), effective = panelContract(contract, panel), described = descriptions?.[index] ?? definition.describe(effective), composedPanel = composedScene?.panels?.[index];
    const repeatsContractTitle = contract.panels.length === 1 && panelTitle.trim() === contract.spec.title.trim();
    if (repeatsContractTitle) section.setAttribute("aria-labelledby", title.id);
    else {
      const heading = el("h3", panelTitle); heading.id = `${id}-panel-${index + 1}`;
      section.setAttribute("aria-labelledby", heading.id); section.append(heading);
    }
    if (described.summary) section.append(el("p", described.summary));
    if (panel.spec.description && panel.spec.description !== contract.spec.description) section.append(el("p", `Authored panel context: ${panel.spec.description}`));
    const notes = composedPanel?.notes ?? [panel.spec.note, ...panel.annotations.filter((item) => item?.type === "scientific_note").map((item) => item.text)];
    for (const note of new Set(notes.filter(Boolean))) if (note !== contract.spec.note) section.append(el("p", `Source note: ${note}`));
    panel.annotations.filter((item) => item?.type === "focus" && typeof item.label === "string" && item.label.trim()).forEach((item, focusIndex) => {
      const coordinates = annotationCoordinates(item, composedPanel, focusIndex);
      const suffix = coordinates?.space === "plot" ? " (plot-relative position)." : coordinates ? ` at x ${coordinates.x}, y ${coordinates.y}.` : ".";
      section.append(el("p", `Focus annotation: ${item.label}${suffix}`));
    });
    const dl = el("dl");
    [["Horizontal axis", effective.spec.xLabel || "Unlabelled"], ["Vertical axis", effective.spec.yLabel || "Unlabelled"], ["Renderer", panel.renderer.replaceAll("_", " ")]].forEach(([term, value]) => dl.append(el("dt", term), el("dd", value)));
    section.append(dl); if (table) appendTable(section, panel, described, { interactive: visible }); root.append(section);
  });
  const labelledBy = `${title.id} ${description.id}`;
  let attached = false;
  return {
    root,
    attach() {
      if (attached) return;
      canvas.setAttribute("role", "img"); canvas.setAttribute("aria-labelledby", labelledBy); canvas.after(root); attached = true;
    },
    destroy() {
      root.remove();
      if (canvas.getAttribute("aria-labelledby") === labelledBy) { canvas.removeAttribute("role"); canvas.removeAttribute("aria-labelledby"); }
      attached = false;
    },
  };
}

export function createAccessibilityCompanion(canvas, contract, registry, options) {
  const companion = prepareAccessibilityCompanion(canvas, contract, registry, options);
  companion.attach();
  return companion;
}
