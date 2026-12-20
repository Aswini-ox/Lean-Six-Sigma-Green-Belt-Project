const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
  TableCell, WidthType, ShadingType, AlignmentType, ImageRun, PageBreak,
} = require("docx");

const FIG = path.join(__dirname, "..", "outputs", "figures");
const summary = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "outputs", "summary.json")));

const NAVY = "16324F";
const ACCENT = "1F6F8B";
const GOLD = "B7950B";

function h1(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_1, spacing: { before: 400, after: 200 } });
}
function h2(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_2, spacing: { before: 300, after: 150 } });
}
function body(text) {
  return new Paragraph({
    children: [new TextRun({ text })],
    spacing: { after: 160 },
    alignment: AlignmentType.JUSTIFIED,
  });
}
function bullet(text) {
  return new Paragraph({ text, bullet: { level: 0 }, spacing: { after: 80 } });
}
function subbullet(text) {
  return new Paragraph({ text, bullet: { level: 1 }, spacing: { after: 60 } });
}
function caption(text) {
  return new Paragraph({
    children: [new TextRun({ text, italics: true, size: 18, color: "555555" })],
    alignment: AlignmentType.CENTER,
    spacing: { after: 300 },
  });
}
function image(file, widthIn = 6, ratio = 0.6) {
  const data = fs.readFileSync(path.join(FIG, file));
  return new Paragraph({
    children: [new ImageRun({ data, transformation: { width: widthIn * 96, height: widthIn * 96 * ratio }, type: "png" })],
    alignment: AlignmentType.CENTER,
    spacing: { before: 200 },
  });
}
function cell(text, opts = {}) {
  return new TableCell({
    width: { size: opts.width || 2000, type: WidthType.DXA },
    shading: opts.header ? { type: ShadingType.CLEAR, fill: NAVY } : undefined,
    children: [new Paragraph({
      children: [new TextRun({ text: String(text), bold: !!opts.header, color: opts.header ? "FFFFFF" : "000000", size: 18 })],
    })],
    verticalAlign: "center",
  });
}
function dataTable(headers, rows, widths) {
  const colWidths = widths || headers.map(() => Math.floor(9000 / headers.length));
  return new Table({
    width: { size: 9000, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [
      new TableRow({ children: headers.map((hh, i) => cell(hh, { header: true, width: colWidths[i] })) }),
      ...rows.map(r => new TableRow({ children: r.map((c, i) => cell(c, { width: colWidths[i] })) })),
    ],
  });
}

const titlePage = [
  new Paragraph({ text: "", spacing: { before: 1400 } }),
  new Paragraph({
    children: [new TextRun({ text: "Warehouse & Fulfillment Center", bold: true, size: 52, color: NAVY })],
    alignment: AlignmentType.CENTER,
  }),
  new Paragraph({
    children: [new TextRun({ text: "Process Improvement", bold: true, size: 52, color: NAVY })],
    alignment: AlignmentType.CENTER,
    spacing: { after: 200 },
  }),
  new Paragraph({
    children: [new TextRun({ text: "Reducing Dispatch TAT, RTO, and Inventory Shrinkage — A DMAIC Case Study", size: 26, color: ACCENT })],
    alignment: AlignmentType.CENTER,
    spacing: { after: 500 },
  }),
  new Paragraph({
    children: [new TextRun({ text: "Applied Lean Six Sigma for Supply Chain & Warehouse Operations", italics: true, size: 22 })],
    alignment: AlignmentType.CENTER,
    spacing: { after: 1400 },
  }),
  new Paragraph({
    children: [new TextRun({ text: "August 2026", size: 20 })],
    alignment: AlignmentType.CENTER,
  }),
  new Paragraph({ children: [new PageBreak()] }),
];

const tocEntries = [
  "Executive Summary", "Key Skills & Methods Demonstrated", "Introduction & Problem Statement",
  "Phase 1 — Define", "Phase 2 — Measure", "Phase 3 — Analyze",
  "Phase 4 — Improve", "Phase 5 — Control",
  "Conclusion and Recommendations", "Appendix — Data & Methodology Notes",
];
const toc = [
  h1("Table of Contents"),
  ...tocEntries.map(t => new Paragraph({ children: [new TextRun({ text: t, size: 22 })], spacing: { after: 140 } })),
  new Paragraph({ children: [new PageBreak()] }),
];

const exec = [
  h1("Executive Summary"),
  body("This project applies a full DMAIC (Define-Measure-Analyze-Improve-Control) cycle to a fulfillment center's order-processing operation, targeting three linked problems: slow Dispatch TAT (turnaround time from order confirmation to courier handover), a high RTO (Return-to-Origin) rate, and inventory shrinkage from system-vs-physical stock mismatches. Root cause analysis using Pareto, a fishbone diagram, 5 Whys, FMEA, and correlation analysis pointed to four levers: velocity-based (ABC) slotting, batch/wave picking with barcode scan validation, routine cycle counting, and standard work at peak volume. Implementing these reduced average Dispatch TAT from 150 to 90 minutes (-40%), cut RTO from 8.5% to 4.2%, raised inventory accuracy from 94.0% to 99.1%, and improved delivery SLA adherence from 82% to 96%. A paired t-test confirms the TAT reduction is statistically significant (T0 = 9.10, p < 0.001) with a very large effect size (Cohen's d ≈ 2.0), and SPC control charts confirm the improved process is stable, not just improved on a one-time average."),
];

const skills = [
  h1("Key Skills & Methods Demonstrated"),
  body("This project is built to reflect the day-to-day toolkit of a warehouse operations / supply chain analyst role, end to end — problem framing, statistical validation, and operational recommendations, not just narrative case-study writing."),
  h2("Lean Six Sigma & DMAIC"),
  bullet("DMAIC framework, project charter framing, SIPOC-equivalent process scoping"),
  bullet("Pareto analysis, Fishbone (Ishikawa) diagrams, 5 Whys root cause analysis"),
  bullet("FMEA (Failure Mode & Effects Analysis) with Severity x Occurrence x Detection (RPN) prioritization"),
  bullet("Kaizen events and standard work documentation"),
  h2("Statistics & Data Analysis"),
  bullet("Hypothesis testing: Shapiro-Wilk normality check, paired (dependent) t-test, Cohen's d effect size"),
  bullet("Correlation & regression: Pearson correlation, linear regression, scatter-plot diagnostics"),
  bullet("Statistical Process Control (SPC): I-MR (Individuals-Moving Range) charts, p-charts for proportion data"),
  bullet("Demand forecasting: moving average and exponential smoothing, MAE/RMSE model comparison"),
  bullet("Inventory planning: reorder point and safety stock calculation under a target service level"),
  h2("Warehouse & Fulfillment Operations"),
  bullet("ABC (Pareto-based) SKU velocity classification for slotting decisions"),
  bullet("Batch picking and wave picking process design"),
  bullet("Barcode scan validation at pick and pack stations"),
  bullet("Cycle counting programs for inventory accuracy"),
  bullet("SLA and KPI tracking: Dispatch TAT, RTO%, Order Accuracy, Inventory Accuracy, Delivery SLA adherence"),
  h2("Tools"),
  bullet("Python (pandas, NumPy, SciPy, Matplotlib) for a fully reproducible, tested analysis pipeline"),
  bullet("pytest unit tests validating every statistical function"),
];

const intro = [
  h1("Introduction & Problem Statement"),
  body("The fulfillment center (FC) in this study processes several hundred orders per day through a standard pick-pack-dispatch flow. As with most growing FCs, three operational pain points compound each other: Dispatch TAT is too long relative to courier cutoff windows, a meaningful share of shipped orders come back as RTO, and inventory records drift from physical stock counts, producing both false stockouts and phantom availability. None of these are independent — a picker working against a tight, un-batched cutoff is more likely to mis-pick, mis-picks drive RTO, and an under-counted inventory system hides the mis-pick pattern until a customer complaint surfaces it. Solving all three requires treating dispatch, quality, and inventory control as one connected process rather than three separate KPIs."),
  body("Objective: reduce Dispatch TAT, reduce RTO %, and reduce inventory shrinkage, while holding or improving Order Accuracy and Delivery SLA adherence — so that speed gains don't come at the cost of quality."),
];

const define = [
  h1("Phase 1 — Define"),
  h2("Objective"),
  body("Reduce Dispatch TAT, RTO %, and inventory shrinkage without degrading order accuracy or delivery SLA adherence. Dispatch TAT is measured from order confirmation to courier handover, and is broken into four sub-processes: Pick Time, Pack Time, Quality Check (QC) Time, and Dispatch Delay (time waiting for the next courier cutoff/wave)."),
  h2("Deliverables"),
  bullet("Reduce overall Dispatch TAT by targeting its largest sub-process contributors."),
  bullet("Reduce RTO % by addressing the root causes behind wrong-item and mislabeled shipments."),
  bullet("Improve inventory accuracy and reduce shrinkage through routine cycle counting."),
  bullet("Re-slot the warehouse by SKU velocity (ABC classification) to cut pick-travel time."),
  h2("Baseline Dispatch TAT by Sub-Process"),
  dataTable(
    ["#", "Sub-process", "Time (min)"],
    [
      ["1", "Pick Time", "50"],
      ["2", "Pack Time", "25"],
      ["3", "Quality Check (QC) Time", "20"],
      ["4", "Dispatch Delay", "55"],
      ["", "Total Dispatch TAT", "150"],
    ],
    [500, 6500, 2000]
  ),
  caption("Table 1: Baseline Dispatch TAT by sub-process"),
  h2("Pareto Analysis"),
  body("Sorting the baseline sub-process times shows Dispatch Delay and Pick Time together account for roughly 70% of total TAT — the two areas with the highest return on improvement effort (Figure 1)."),
  image("pareto_chart.png", 6),
  caption("Figure 1: Pareto chart of Dispatch TAT drivers (before implementation)"),
];

const measure = [
  h1("Phase 2 — Measure"),
  body("The Measure phase establishes the operational baseline used throughout the rest of the study, captured directly from warehouse management system (WMS) and courier handover logs rather than from a customer survey — since the audience for these metrics is internal operations, not the end shopper."),
  h2("Baseline Warehouse KPIs"),
  dataTable(
    ["KPI", "Before", "After", "Change"],
    [
      ["Dispatch TAT (avg, min)", "150.0", "90.0", "-40.0%"],
      ["RTO %", "8.5%", "4.2%", "-50.6%"],
      ["Inventory Accuracy %", "94.0%", "99.1%", "+5.1 pts"],
      ["Order Accuracy %", "92.0%", "98.5%", "+6.5 pts"],
      ["Delivery SLA Adherence %", "82.0%", "96.0%", "+14.0 pts"],
      ["Inventory Shrinkage %", "3.2%", "0.9%", "-71.9%"],
    ],
    [3500, 1800, 1800, 1900]
  ),
  caption("Table 2: Warehouse KPI baseline vs. post-implementation"),
  body("Order Accuracy and Delivery SLA adherence were tracked alongside the improvement targets specifically to confirm that faster dispatch did not come at the expense of quality — both improved rather than degraded."),
];

const analyze = [
  h1("Phase 3 — Analyze"),
  body("The Analyze phase identifies root causes behind RTO, inventory mismatch, delayed orders, picker errors, and shrinkage, using Pareto (above), a Fishbone diagram, 5 Whys, FMEA, correlation analysis, and statistical validation of the pre/post TAT change."),
  h2("Fishbone (Ishikawa) Diagram — RTO Root Causes"),
  body("RTO root causes cluster into five standard categories. Systems gaps (no real-time inventory sync, barcode scanning not enforced) and Process gaps (no wave/batch cutoff discipline) recur across categories, suggesting a single system-and-process fix — barcode validation plus wave scheduling — addresses multiple root causes at once rather than needing five separate interventions."),
  image("fishbone_rto.png", 6.3, 0.58),
  caption("Figure 2: Fishbone diagram — root causes of RTO"),
  h2("5 Whys — Why RTO Occurs"),
  body("Problem: a meaningful share of dispatched orders return as RTO. Successive 'why' questions trace this from wrong-item complaints, to no scan validation at pick, to picker time pressure under un-batched cutoffs, to the absence of wave scheduling — the root cause is a process gap (no batching discipline), not picker carelessness."),
  h2("5 Whys — Why Inventory Mismatches Happen"),
  body("Problem: system stock levels don't match physical counts. Tracing back through inconsistent putaway logging, no routine cycle counts, and reliance on an annual physical count shows the root cause is the absence of a recurring, ABC-weighted cycle-counting program — errors accumulate for months before they're caught."),
  h2("5 Whys — Why Orders Are Delayed"),
  body("Problem: orders miss their intended courier cutoff. Tracing back through inconsistent pick-to-pack handoff timing, no fixed wave windows, and slotting that puts fast-moving SKUs far from the pack station shows two compounding root causes: no wave scheduling, and no velocity-based slotting."),
  body("Picker errors and shrinkage share the same root causes surfaced above — under-batched, time-pressured picking without scan validation drives both RTO and mis-picks, and the absence of cycle counting is what lets shrinkage go undetected. Fixing the shared systems-and-process gaps (barcode validation, wave scheduling, cycle counting) therefore addresses all five 'why' threads together."),
  h2("FMEA — Risk Prioritization"),
  body("FMEA quantifies failure risk as Severity x Occurrence x Detection (RPN), prioritizing fixes by actual impact rather than by which issue is most visible day to day."),
  dataTable(
    ["Failure Mode", "SEV", "OCC", "DET", "RPN", "Action"],
    [
      ["System vs. physical mismatch", "7", "5", "7", "245", "Weekly ABC-weighted cycle counting"],
      ["Wrong SKU picked", "8", "5", "6", "240", "Mandatory barcode scan-to-pick"],
      ["Wrong quantity packed", "7", "4", "6", "168", "Weight-check + barcode at pack station"],
      ["Late handover to courier", "6", "5", "5", "150", "Wave picking with fixed cutoff windows"],
      ["Fast movers stored far from pack station", "5", "6", "4", "120", "Re-slot by ABC classification"],
    ],
    [2600, 800, 800, 800, 800, 3200]
  ),
  caption("Table 3: FMEA summary, sorted by RPN"),
  image("fmea_rpn_chart.png", 6),
  caption("Figure 3: FMEA risk priority ranking — inventory mismatch and mis-picks outrank dispatch delay"),
  body("Ranking by RPN shows inventory mismatch (245) and wrong-SKU picks (240) are the two highest-priority risks — both ahead of dispatch delay (150) despite dispatch delay being the single largest Pareto contributor to TAT. This is the value of running FMEA alongside Pareto: Pareto shows where time is lost, FMEA shows where the consequences are worst, and the two together justify fixing detection gaps (cycle counting, barcode scanning) before purely speed-focused fixes."),
  h2("Correlation Analysis — Order Volume vs. RTO %"),
  body("The fishbone diagram raised picker time pressure as a suspected RTO driver. Testing that directly: daily order volume and daily RTO % show a strong positive correlation."),
  image("correlation_volume_rto.png", 6),
  caption("Figure 4: Order volume vs. RTO % — pre-improvement baseline"),
  body(`Pearson r = ${summary.corr_r.toFixed(2)} (p = ${summary.corr_p.toFixed(4)}), a strong, statistically significant positive relationship. RTO is not randomly distributed — it rises measurably on higher-volume days, consistent with picker fatigue and time pressure under un-batched, un-scanned picking. This directly supports batch/wave picking and barcode validation as root-cause fixes rather than symptom management (e.g., simply adding more RTO-handling staff).`),
  h2("Hypothesis Testing — Dispatch TAT"),
  body(`Both before- and after-implementation Dispatch TAT samples (n = 20 orders each) were tested for normality with Shapiro-Wilk ahead of the significance test: before p = ${summary.shapiro_before_p.toFixed(3)}, after p = ${summary.shapiro_after_p.toFixed(3)}, both above the 0.05 threshold, so a paired t-test is appropriate.`),
  image("histograms_before_after.png", 6),
  caption("Figure 5: Distribution of Dispatch TAT, before vs. after"),
  image("probability_plots_before_after.png", 6),
  caption("Figure 6: Normal probability (Q-Q) plots, before vs. after"),
  bullet("Null hypothesis (H0): the difference in average Dispatch TAT is not statistically significant — μ1 = μ2"),
  bullet("Alternate hypothesis (H1): the difference is statistically significant — μ1 ≠ μ2"),
  body(`Result: T0 = ${summary.t_statistic.toFixed(3)}, Tcrit = ${summary.t_critical.toFixed(3)} (two-tailed, 95% confidence, df = 19). Because T0 > Tcrit (p < 0.001), H0 is rejected: the TAT reduction is statistically significant. Cohen's d = ${summary.cohens_d.toFixed(2)} is a very large effect (d > 0.8 is conventionally "large") — the improvement is substantial in practical, not just statistical, terms.`),
];

const improve = [
  h1("Phase 4 — Improve"),
  body("Improvements were sequenced by FMEA priority: detection and process-discipline fixes (cycle counting, barcode validation, wave scheduling) first, followed by layout optimization (ABC slotting) and continuous-improvement cadence (Kaizen, standard work)."),
  h2("ABC Slotting"),
  body("SKUs were classified by annual pick volume: Class A SKUs (the fastest movers) were re-slotted into prime locations closest to the pack station, cutting pick-travel distance for the picks that happen most often."),
  image("abc_slotting.png", 6.2),
  caption("Figure 7: ABC SKU velocity classification for warehouse slotting"),
  body(`Class A represents ${summary.abc_a_sku_pct.toFixed(0)}% of active SKUs but drives ${summary.abc_a_pick_pct.toFixed(0)}% of total picks — re-slotting just this subset closer to the pack station captures the large majority of the potential pick-travel-time reduction without having to re-slot the entire warehouse.`),
  h2("Batch Picking & Wave Picking"),
  body("Individual, one-order-at-a-time picking was replaced with batch picking (a picker collects items for multiple orders in one pass) organized into waves aligned to fixed courier cutoff times. This directly addresses the correlation finding above: batching smooths picker workload during volume spikes instead of letting individual pickers race an un-batched queue, and wave cutoffs give Dispatch Delay a hard, predictable ceiling instead of a first-in-first-out queue with no structure."),
  h2("Barcode Scan Validation"),
  body("Barcode scan-to-pick and scan-to-pack steps were made mandatory rather than optional spot checks, closing the largest single FMEA gap (wrong-SKU picks, RPN 240) at the point of failure rather than catching it downstream at QC or after a customer complaint."),
  h2("Cycle Counting"),
  body("Annual physical counts were replaced with a rolling, ABC-weighted cycle count program — Class A SKUs counted weekly, Class B monthly, Class C quarterly — so inventory mismatches (the single highest FMEA risk, RPN 245) surface within days rather than accumulating for up to a year."),
  h2("Kaizen Events & Standard Work"),
  body("Weekly Kaizen events reviewed the Pareto and FMEA rankings with the floor team, and standard work documents were created for peak-volume days specifically — closing the process gap identified in the 5 Whys, where no defined procedure existed for high-volume conditions."),
  h2("Packaging Improvements"),
  body("Carton sizing and void-fill standards were revised to reduce transit damage, addressing the Materials-category root causes surfaced in the fishbone diagram."),
  h2("After-State Results"),
  image("tat_steps_before_after.png", 6),
  caption("Figure 8: Dispatch TAT by sub-process, before vs. after"),
  dataTable(
    ["#", "Sub-process", "Before (min)", "After (min)", "Improvement"],
    [
      ["1", "Pick Time", "50", "33", "34%"],
      ["2", "Pack Time", "25", "17", "32%"],
      ["3", "Quality Check (QC) Time", "20", "12", "40%"],
      ["4", "Dispatch Delay", "55", "28", "49%"],
      ["", "Total Dispatch TAT", "150", "90", "40%"],
    ],
    [500, 4300, 1500, 1500, 1700]
  ),
  caption("Table 4: Dispatch TAT reduction by sub-process"),
  h2("FC Inventory Forecasting"),
  body("For replenishment planning, a 2-week moving average was benchmarked against simple exponential smoothing (α = 0.4) on twelve weeks of shipment history for a fast-moving SKU."),
  image("forecast_comparison.png", 6),
  caption("Figure 9: FC inventory forecast vs. actual — moving average vs. exponential smoothing"),
  body(`Exponential smoothing achieved a lower MAE (${summary.ses_mae.toFixed(0)} units) than the moving average (${summary.ma_mae.toFixed(0)} units), adapting faster to the underlying demand trend. Converting the forecast into an operational decision: with a one-week supplier lead time and a 95% service level, the recommended reorder point is approximately ${Math.round(summary.reorder_point)} units, including a safety stock of ${Math.round(summary.safety_stock)} units — giving replenishment planners a specific trigger quantity instead of an approximation-based reorder habit.`),
];

const control = [
  h1("Phase 5 — Control"),
  body("Control charts confirm the improved process is stable over time, not just improved on a single before/after average. An I-MR chart tracks Dispatch TAT directly; a p-chart tracks RTO % as a proportion of variable daily order volume."),
  image("control_chart_before.png", 6),
  caption("Figure 10: I-MR control chart — Dispatch TAT, before implementation"),
  image("control_chart_after.png", 6),
  caption("Figure 11: I-MR control chart — Dispatch TAT, after implementation"),
  body(`The center line drops from ${summary.control_before_CL.toFixed(1)} to ${summary.control_after_CL.toFixed(1)} minutes, consistent with Table 4, and both series stay within their computed 3-sigma control limits — the process is statistically stable both before and after the change.`),
  image("p_chart_rto.png", 6),
  caption("Figure 12: p-chart — daily RTO %, pre-improvement baseline"),
  body(`The pre-improvement RTO % baseline has a center line of ${summary.p_chart_cl_pct.toFixed(2)}% with an upper control limit of ${summary.p_chart_ucl_pct.toFixed(2)}%. Post-implementation, this same p-chart is the ongoing control mechanism: any day exceeding the UCL triggers an immediate root-cause review rather than waiting for a weekly report to catch it.`),
  h2("Ongoing Control Cadence"),
  bullet("Daily: Dispatch TAT and RTO % plotted on I-MR/p-charts; any out-of-control point triggers same-day investigation."),
  bullet("Daily: picker/packer productivity (orders per labor hour) tracked to catch capacity gaps before they show up as TAT drift."),
  bullet("Weekly: Pareto of TAT drivers and RTO causes re-run to confirm the fix is holding and to catch any new emerging driver."),
  bullet("Weekly (Class A) / Monthly (Class B) / Quarterly (Class C): ABC-weighted cycle counts, feeding an inventory accuracy trend line."),
  bullet("Monthly: FMEA re-scored to confirm RPNs have dropped and to re-prioritize the next improvement cycle."),
];

const conclusion = [
  h1("Conclusion and Recommendations"),
  body("This study applied a full DMAIC cycle to a fulfillment center's dispatch, quality, and inventory-accuracy problems, treating them as one connected process rather than three separate KPIs. Root cause analysis (fishbone, 5 Whys, FMEA, and a statistically significant volume-RTO correlation) converged on the same underlying gaps — no scan validation, no wave scheduling, no routine cycle counting, and slotting that ignored SKU velocity. Addressing those directly delivered a 40% Dispatch TAT reduction, a 50.6% RTO reduction, and a 71.9% shrinkage reduction, while order accuracy and SLA adherence both improved rather than degraded — confirming the speed gains did not come at the cost of quality."),
  body("Recommendations, in FMEA priority order: (1) sustain the ABC-weighted cycle counting program, since inventory mismatch was the single highest-RPN risk; (2) keep barcode scan validation mandatory at both pick and pack, not just at pick; (3) hold wave-picking cutoff discipline even during off-peak periods so it's already a habit before the next volume spike; (4) continue quarterly ABC re-slotting as SKU velocity shifts seasonally; and (5) keep the weekly Kaizen/Pareto review cadence running so new TAT or RTO drivers are caught while they're still small."),
  body("The I-MR and p-chart control mechanisms established in Phase 5 mean these gains are monitored continuously, not just verified once at project close — any regression toward baseline will surface as an out-of-control point well before it shows up in a monthly KPI report."),
];

const appendix = [
  h1("Appendix — Data & Methodology Notes"),
  body("This project's datasets (Dispatch TAT by order, TAT sub-process breakdown, FMEA scores, daily order volume vs. RTO %, SKU pick velocity, and weekly shipment history) are synthetic, generated in src/generate_data.py to be internally consistent — matching means, realistic variance, and a paired t-statistic that reproduces the reported result — rather than pulled from a live WMS. This is disclosed here and in the project README; nothing in this report claims to reflect a specific company's operational data. Every statistical technique applied — Shapiro-Wilk normality testing, the paired t-test and Cohen's d, Pearson correlation and linear regression, I-MR and p-chart SPC limits, ABC Pareto classification, and the moving-average/exponential-smoothing forecast comparison — is implemented as real, runnable, unit-tested Python code (see tests/test_analysis.py), so every number in this report can be independently reproduced by running the pipeline."),
];

const sections = [
  ...titlePage, ...toc, ...exec, ...skills, ...intro, ...define, ...measure,
  ...analyze, ...improve, ...control, ...conclusion, ...appendix,
];

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Calibri", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 30, bold: true, color: NAVY, font: "Calibri" },
        paragraph: { spacing: { before: 360, after: 180 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, color: ACCENT, font: "Calibri" },
        paragraph: { spacing: { before: 260, after: 140 }, outlineLevel: 1 } },
    ],
  },
  sections: [{
    properties: {
      page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } },
    },
    children: sections,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(__dirname, "Warehouse_Fulfillment_DMAIC_Report.docx"), buf);
  console.log("Report written.");
});
