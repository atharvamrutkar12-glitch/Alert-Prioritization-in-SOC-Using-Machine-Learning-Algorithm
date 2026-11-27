import { useEffect, useMemo, useState } from "react";
import axios from "axios";

import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

const API_BASE = "http://127.0.0.1:5000/api";

/**
 * SOC UI Design Tokens (Glassmorphism)
 */
const UI = {
  bg: "#070B14",
  panel: "rgba(15, 23, 42, 0.55)", // glass
  panelSolid: "#0b1220",
  border: "rgba(148, 163, 184, 0.18)",
  text: "#E5E7EB",
  muted: "#A7B0C0",
  soft: "rgba(148, 163, 184, 0.10)",
  accent: "#60A5FA",
};

function priorityRank(p) {
  if (p === "High") return 1;
  if (p === "Medium") return 2;
  if (p === "Low") return 3;
  return 4;
}

function clamp01(x) {
  const n = Number(x);
  if (Number.isNaN(n)) return 0;
  return Math.max(0, Math.min(1, n));
}

function riskBadge(score) {
  if (score === null || score === undefined) return { text: "N/A", cls: "na", v: 0 };
  const v = clamp01(score);
  if (v >= 0.75) return { text: v.toFixed(2), cls: "high", v };
  if (v >= 0.4) return { text: v.toFixed(2), cls: "medium", v };
  return { text: v.toFixed(2), cls: "low", v };
}

function fmtTime(ts) {
  if (!ts) return "-";
  // Keep it lightweight & safe (no Date parsing failures)
  // Display only the main readable part
  return String(ts).replace("T", " ").split(".")[0];
}

function priorityPill(priority) {
  const p = priority || "Unknown";
  const styles =
    p === "High"
      ? { background: "rgba(239, 68, 68, 0.15)", border: "1px solid rgba(239, 68, 68, 0.35)", color: "#fecaca" }
      : p === "Medium"
      ? { background: "rgba(245, 158, 11, 0.15)", border: "1px solid rgba(245, 158, 11, 0.35)", color: "#fde68a" }
      : p === "Low"
      ? { background: "rgba(34, 197, 94, 0.15)", border: "1px solid rgba(34, 197, 94, 0.35)", color: "#bbf7d0" }
      : { background: "rgba(148, 163, 184, 0.12)", border: `1px solid ${UI.border}`, color: "#e5e7eb" };

  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 8,
        padding: "4px 10px",
        borderRadius: 999,
        fontSize: 12,
        fontWeight: 800,
        letterSpacing: 0.2,
        ...styles,
      }}
    >
      {p}
    </span>
  );
}

function Card({ title, subtitle, right, children, style }) {
  return (
    <section
  style={{
    background: UI.panel,
    border: `1px solid ${UI.border}`,
    borderRadius: 18,
    padding: 16,
    backdropFilter: "blur(10px)",
    transition: "all 0.25s ease",
    ...style,
  }}
  onMouseEnter={(e) => {
    e.currentTarget.style.transform = "translateY(-4px)";
    e.currentTarget.style.boxShadow = "0 18px 45px rgba(0,0,0,0.35)";
  }}
  onMouseLeave={(e) => {
    e.currentTarget.style.transform = "none";
    e.currentTarget.style.boxShadow = "none";
  }}
>
      {(title || right) && (
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12 }}>
          <div>
            <div style={{ fontSize: 13, color: UI.muted, fontWeight: 700 }}>{subtitle || ""}</div>
            <div style={{ fontSize: 16, fontWeight: 900, color: UI.text, marginTop: 2 }}>{title}</div>
          </div>
          {right}
        </div>
      )}
      {children && <div style={{ marginTop: title ? 12 : 0 }}>{children}</div>}
    </section>
  );
}

function KPI({ label, value, hint }) {
  return (
    <div
      style={{
        background: "rgba(2, 6, 23, 0.55)",
        border: `1px solid ${UI.border}`,
        borderRadius: 16,
        padding: 14,
        minHeight: 78,
      }}
    >
      <div style={{ color: UI.muted, fontSize: 12, fontWeight: 700 }}>{label}</div>
      <div style={{ color: UI.text, fontSize: 22, fontWeight: 900, marginTop: 6 }}>{value}</div>
      {hint && <div style={{ color: "rgba(167, 176, 192, 0.9)", fontSize: 12, marginTop: 4 }}>{hint}</div>}
    </div>
  );
}

export default function App() {
  // Core data
  const [alerts, setAlerts] = useState([]);
  const [alertGroups, setAlertGroups] = useState([]);
  const [topSources, setTopSources] = useState([]);

  // Dashboard state
  const [loading, setLoading] = useState(false);
  const [priorityFilter, setPriorityFilter] = useState("All");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");

  // Evaluation
  const [evaluation, setEvaluation] = useState(null);
  const [evalLoading, setEvalLoading] = useState(false);

  // Feedback
  const [feedbackStats, setFeedbackStats] = useState(null);
  const [feedbackMetrics, setFeedbackMetrics] = useState(null);

  // Explainability drilldown
  const [selectedExplanation, setSelectedExplanation] = useState(null);

  // Live mode
  const [liveMode, setLiveMode] = useState(true);

  async function loadAlerts() {
    try {
      setError("");
      setLoading(true);
      const res = await axios.get(`${API_BASE}/alerts`);
      setAlerts(res.data.alerts || []);
    } catch (e) {
      setError("Failed to load alerts. Ensure Flask backend is running on port 5000 and CORS is enabled.");
    } finally {
      setLoading(false);
    }
  }

  async function loadEvaluation() {
    try {
      setEvalLoading(true);
      const res = await axios.get(`${API_BASE}/evaluation`);
      setEvaluation(res.data);
    } catch (e) {
      setEvaluation(null);
    } finally {
      setEvalLoading(false);
    }
  }

  async function loadTopSources() {
    try {
      const res = await axios.get(`${API_BASE}/top-risky-sources`);
      setTopSources(res.data.sources || []);
    } catch (e) {
      setTopSources([]);
    }
  }

  async function loadAlertGroups() {
    try {
      const res = await axios.get(`${API_BASE}/alert-groups`);
      setAlertGroups(res.data.groups || []);
    } catch (e) {
      setAlertGroups([]);
    }
  }

  async function loadFeedbackStats() {
    try {
      const res = await axios.get(`${API_BASE}/feedback-stats`);
      setFeedbackStats(res.data);
    } catch (e) {
      setFeedbackStats(null);
    }
  }

  async function loadFeedbackMetrics() {
    try {
      const res = await axios.get(`${API_BASE}/feedback-metrics`);
      setFeedbackMetrics(res.data);
    } catch (e) {
      setFeedbackMetrics(null);
    }
  }

  async function refreshAll() {
    await loadAlerts();
    await loadEvaluation();
    await loadTopSources();
    await loadAlertGroups();
    await loadFeedbackStats();
    await loadFeedbackMetrics();
  }

  async function refreshPredictions() {
    try {
      setError("");
      setLoading(true);
      await axios.post(`${API_BASE}/predict-all`);
      await refreshAll();
    } catch (e) {
      setError("Failed to refresh predictions. Check backend logs.");
    } finally {
      setLoading(false);
    }
  }

  async function sendFeedback(alertId, verdict) {
    try {
      const comment = prompt(
        `Add comment for ${verdict === "TP" ? "Confirmed Threat (TP)" : "False Positive (FP)"}:`,
        ""
      );

      await axios.post(`${API_BASE}/feedback/${alertId}`, {
        verdict,
        comment: comment || "",
      });

      await loadAlerts();
      await loadFeedbackStats();
      await loadFeedbackMetrics();
    } catch (e) {
      alert("Failed to save feedback. Check backend.");
    }
  }

  // First load
  useEffect(() => {
    refreshAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Live mode refresh loop (single interval only)
  useEffect(() => {
    if (!liveMode) return;

    const interval = setInterval(() => {
      refreshAll();
    }, 10000);

    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [liveMode]);

  const filteredAlerts = useMemo(() => {
    let data = [...alerts];

    data.sort((a, b) => {
      const pr = priorityRank(a.predicted_priority) - priorityRank(b.predicted_priority);
      if (pr !== 0) return pr;
      return (b.risk_score || 0) - (a.risk_score || 0);
    });

    if (priorityFilter !== "All") {
      data = data.filter((a) => a.predicted_priority === priorityFilter);
    }

    if (search.trim()) {
      const q = search.toLowerCase();
      data = data.filter((a) => {
        return (
          (a.alert_id || "").toLowerCase().includes(q) ||
          (a.source_ip || "").toLowerCase().includes(q) ||
          (a.destination_ip || "").toLowerCase().includes(q) ||
          (a.alert_type || "").toLowerCase().includes(q) ||
          (a.sensor || "").toLowerCase().includes(q)
        );
      });
    }

    return data;
  }, [alerts, priorityFilter, search]);

  const priorityCounts = useMemo(() => {
    const counts = { High: 0, Medium: 0, Low: 0, Unknown: 0 };
    for (const a of alerts) {
      const p = a.predicted_priority || "Unknown";
      if (!counts[p]) counts[p] = 0;
      counts[p]++;
    }
    return counts;
  }, [alerts]);

  const priorityChartData = useMemo(() => {
    return {
      labels: ["High", "Medium", "Low", "Unknown"],
      datasets: [
        {
          label: "Alerts",
          data: [
            priorityCounts.High || 0,
            priorityCounts.Medium || 0,
            priorityCounts.Low || 0,
            priorityCounts.Unknown || 0,
          ],
          backgroundColor: [
            "rgba(239, 68, 68, 0.85)", // High
            "rgba(245, 158, 11, 0.85)", // Medium
            "rgba(34, 197, 94, 0.85)", // Low
            "rgba(148, 163, 184, 0.65)", // Unknown
          ],
          borderColor: [
            "rgba(239, 68, 68, 1)",
            "rgba(245, 158, 11, 1)",
            "rgba(34, 197, 94, 1)",
            "rgba(148, 163, 184, 1)",
          ],
          borderWidth: 2,
        },
      ],
    };
  }, [priorityCounts]);

  const alertTypeChartData = useMemo(() => {
    const map = {};
    for (const a of alerts) {
      const t = a.alert_type || "unknown";
      map[t] = (map[t] || 0) + 1;
    }
    const entries = Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, 7);

    return {
      labels: entries.map((e) => e[0]),
      datasets: [
        {
          label: "Count",
          data: entries.map((e) => e[1]),
          backgroundColor: "rgba(59, 130, 246, 0.8)",
          borderColor: "rgba(59, 130, 246, 1)",
          borderWidth: 2,
          borderRadius: 8,
        },
      ],
    };
  }, [alerts]);

  // Mini "event stream" view (latest 12)
  const eventStream = useMemo(() => {
    return [...alerts]
      .sort((a, b) => (b.id || 0) - (a.id || 0))
      .slice(0, 12)
      .map((a) => ({
        id: a.id,
        p: a.predicted_priority || "Unknown",
        type: a.alert_type || "-",
        ip: a.source_ip || "-",
        risk: a.risk_score,
        ts: a.timestamp,
      }));
  }, [alerts]);

  const totalAlerts = alerts.length;
  const totalGroups = alertGroups.length;
  const fpRate = feedbackMetrics?.false_positive_rate_percent ?? "N/A";

  return (
    <div
      style={{
        width: "100vw",
        minHeight: "100vh",
        background: UI.bg,
        color: UI.text,
        fontFamily: "Inter, system-ui, Arial, sans-serif",
        padding: 18,
        boxSizing: "border-box",
      }}
    >
      <div style={{ width: "100%", maxWidth: 1700, margin: "0 auto" }}>
        {/* Header */}
        <header
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 14,
            marginBottom: 16,
            padding: 16,
            borderRadius: 18,
            background: UI.panel,
            border: `1px solid ${UI.border}`,
            backdropFilter: "blur(10px)",
            boxShadow: "0 10px 35px rgba(0,0,0,0.25)",
          }}
        >
          <div style={{ minWidth: 260 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div
                style={{
                  width: 12,
                  height: 12,
                  borderRadius: 999,
                  background: liveMode ? "#22c55e" : "#f59e0b",
                  boxShadow: liveMode ? "0 0 18px rgba(34,197,94,0.45)" : "0 0 18px rgba(245,158,11,0.35)",
                }}
              />
              <h1 style={{ margin: 0, fontSize: 20, fontWeight: 950, letterSpacing: 0.3 }}>
                IntelliTriage • SOC Command Center
              </h1>
            </div>

            <p style={{ margin: "8px 0 0 0", color: UI.muted, fontSize: 13 }}>
              AI Prioritization • Risk Scoring • Noise Reduction • Analyst Feedback
            </p>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 10, justifyContent: "flex-end" }}>
            <button
              onClick={() => setLiveMode((prev) => !prev)}
              style={{
                padding: "10px 14px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: liveMode ? "rgba(34,197,94,0.15)" : "rgba(245,158,11,0.15)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 900,
              }}
            >
              Live Mode: {liveMode ? "ON" : "OFF"}
            </button>

            <button
              onClick={refreshAll}
              style={{
                padding: "10px 14px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: "rgba(96, 165, 250, 0.12)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 900,
              }}
            >
              Refresh
            </button>

            <button
              onClick={() => window.open(`${API_BASE}/export/alerts.csv`, "_blank")}
              style={{
                padding: "10px 14px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: "rgba(148, 163, 184, 0.10)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 900,
              }}
            >
              Export Alerts
            </button>

            <button
              onClick={() => window.open(`${API_BASE}/export/groups.csv`, "_blank")}
              style={{
                padding: "10px 14px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: "rgba(148, 163, 184, 0.10)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 900,
              }}
            >
              Export Groups
            </button>

            <button
              onClick={refreshPredictions}
              style={{
                padding: "10px 14px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: "rgba(59, 130, 246, 0.18)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 950,
              }}
            >
              Refresh Predictions
            </button>
          </div>
        </header>

        {error && (
          <div
            style={{
              background: "rgba(239,68,68,0.12)",
              border: "1px solid rgba(239,68,68,0.35)",
              color: "#fecaca",
              padding: 12,
              borderRadius: 16,
              marginBottom: 14,
            }}
          >
            {error}
          </div>
        )}

        {/* KPI Overview */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
            gap: 12,
            marginBottom: 14,
          }}
        >
          <KPI label="Total Alerts (Loaded)" value={totalAlerts} hint="Optimized via backend limit" />
          <KPI label="High Priority" value={priorityCounts.High || 0} hint="Immediate analyst action" />
          <KPI label="Medium Priority" value={priorityCounts.Medium || 0} hint="Investigate soon" />
          <KPI label="Low Priority" value={priorityCounts.Low || 0} hint="Deprioritized noise" />
          <KPI label="Groups (Dedup)" value={totalGroups} hint="Alert grouping reduces fatigue" />
          <KPI label="False Positive Rate" value={`${fpRate}%`} hint="Based on reviewed alerts" />
        </div>

        {/* ===== FIXED SOC MAIN GRID ===== */}
<div
  style={{
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gridTemplateRows: "auto auto",
    gap: 14,
    marginBottom: 14,
  }}
>
  {/* Row 1 - Charts */}
  <Card title="Priority Distribution" subtitle="Triage Overview">
    <div style={{ height: 260 }}>
      <Doughnut
        data={priorityChartData}
        options={{
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: "top",
              labels: { color: "#e2e8f0", boxWidth: 14 },
            },
          },
        }}
      />
    </div>
  </Card>

  <Card title="Top Alert Types" subtitle="Signal Breakdown">
    <div style={{ height: 260 }}>
      <Bar
        data={alertTypeChartData}
        options={{
          maintainAspectRatio: false,
          plugins: { legend: { labels: { color: "#e2e8f0" } } },
          scales: {
            x: { ticks: { color: "#cbd5e1" }, grid: { color: UI.soft } },
            y: { ticks: { color: "#cbd5e1" }, grid: { color: UI.soft } },
          },
        }}
      />
    </div>
  </Card>

  {/* Row 2 - Live + Risk */}
  <Card
    title="Live Event Stream"
    subtitle="Latest SOC Signals"
    right={
      <span style={{ color: UI.muted, fontSize: 12, fontWeight: 800 }}>
        {liveMode ? "Auto-updating" : "Paused"}
      </span>
    }
  >
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {eventStream.map((e) => {
        const rb = riskBadge(e.risk);
        return (
          <div
            key={e.id}
            style={{
              display: "flex",
              justifyContent: "space-between",
              gap: 12,
              padding: 10,
              borderRadius: 14,
              border: `1px solid ${UI.border}`,
              background: "rgba(2, 6, 23, 0.55)",
            }}
          >
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                {priorityPill(e.p)}
                <b>{e.type}</b>
              </div>
              <div style={{ color: UI.muted, fontSize: 12 }}>
                Src: <b>{e.ip}</b> • {fmtTime(e.ts)}
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ color: UI.muted, fontSize: 12 }}>Risk</div>
              <div style={{ fontWeight: 900 }}>{rb.text}</div>
            </div>
          </div>
        );
      })}
    </div>
  </Card>

  <Card title="Top Risky Sources" subtitle="Threat Concentration (Top 10)">
    {topSources.length === 0 ? (
      <div style={{ color: UI.muted }}>No source IP data found.</div>
    ) : (
      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ textAlign: "left", color: "#cbd5e1" }}>
              <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Source IP</th>
              <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Alerts</th>
              <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>High</th>
              <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Max Risk</th>
            </tr>
          </thead>
          <tbody>
            {topSources.map((s) => (
              <tr key={s.source_ip}>
                <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, fontWeight: 800 }}>
                  {s.source_ip}
                </td>
                <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{s.total_alerts}</td>
                <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{s.high_alerts}</td>
                <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>
                  {Number(s.max_risk).toFixed(2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )}
  </Card>
</div>

        {/* Model Evaluation */}
        {evaluation && evaluation.fatigue_reduction && (
          <Card title="Model Evaluation" subtitle="Performance Snapshot (Stage 7)">
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                gap: 12,
              }}
            >
              <KPI label="Accuracy" value={evaluation.accuracy ?? "N/A"} />
              <KPI
                label="Fatigue Reduction"
                value={`${evaluation.fatigue_reduction.fatigue_reduction_percent}%`}
                hint="Estimated reduction in manual review workload"
              />
              <KPI label="Reviews (Before)" value={evaluation.fatigue_reduction.reviewed_before_triage} />
              <KPI label="Reviews (After)" value={evaluation.fatigue_reduction.reviewed_after_triage} />
            </div>

            <div style={{ marginTop: 12, color: "#cbd5e1", fontSize: 13 }}>
              <b>Priority Counts:</b> High: {evaluation.fatigue_reduction.high} • Medium: {evaluation.fatigue_reduction.medium} • Low:{" "}
              {evaluation.fatigue_reduction.low}
            </div>

            <div style={{ marginTop: 12 }}>
              <div style={{ color: UI.muted, marginBottom: 8, fontWeight: 800 }}>Confusion Matrix (High/Medium/Low)</div>

              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", color: "white" }}>
                  <thead>
                    <tr>
                      <th style={{ padding: 8, borderBottom: `1px solid ${UI.border}` }}>True \ Pred</th>
                      <th style={{ padding: 8, borderBottom: `1px solid ${UI.border}` }}>High</th>
                      <th style={{ padding: 8, borderBottom: `1px solid ${UI.border}` }}>Medium</th>
                      <th style={{ padding: 8, borderBottom: `1px solid ${UI.border}` }}>Low</th>
                    </tr>
                  </thead>
                  <tbody>
                    {evaluation.confusion_matrix?.map((row, idx) => (
                      <tr key={idx}>
                        <td style={{ padding: 8, borderBottom: `1px solid ${UI.soft}`, fontWeight: 900 }}>
                          {idx === 0 ? "High" : idx === 1 ? "Medium" : "Low"}
                        </td>
                        {row.map((val, j) => (
                          <td key={j} style={{ padding: 8, borderBottom: `1px solid ${UI.soft}` }}>
                            {val}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {evalLoading && <div style={{ marginTop: 10, color: UI.muted }}>Updating evaluation...</div>}
            </div>
          </Card>
        )}

        {/* Feedback Overview */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 14,
            marginTop: 14,
            marginBottom: 14,
          }}
        >
          {feedbackStats && (
            <Card title="Analyst Feedback Summary" subtitle="Human-in-the-loop triage">
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 12 }}>
                <KPI label="Total Alerts" value={feedbackStats.total_alerts} />
                <KPI label="Confirmed Threat (TP)" value={feedbackStats.tp_confirmed} />
                <KPI label="False Positives (FP)" value={feedbackStats.fp_marked} />
                <KPI label="Unreviewed" value={feedbackStats.unreviewed} />
              </div>
            </Card>
          )}

          {feedbackMetrics && (
            <Card title="Feedback KPI Metrics" subtitle="SOC quality indicators">
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 12 }}>
                <KPI label="Reviewed Alerts" value={feedbackMetrics.reviewed_total} />
                <KPI label="False Positive Rate" value={`${feedbackMetrics.false_positive_rate_percent}%`} />
                <KPI label="High Priority FP Rate" value={`${feedbackMetrics.high_priority_fp_rate_percent}%`} />
                <KPI label="FP Marked" value={feedbackMetrics.fp_total} />
              </div>
            </Card>
          )}
        </div>

        {/* Grouped Alerts */}
        <Card
          title="Alert Groups (Deduplicated)"
          subtitle="Noise suppression via grouping"
          right={
            <button
              onClick={async () => {
                await axios.post(`${API_BASE}/group-alerts`, { window_minutes: 15 });
                await loadAlertGroups();
              }}
              style={{
                padding: "9px 12px",
                borderRadius: 12,
                border: `1px solid ${UI.border}`,
                background: "rgba(59,130,246,0.18)",
                color: UI.text,
                cursor: "pointer",
                fontWeight: 900,
              }}
            >
              Rebuild Groups
            </button>
          }
        >
          <div style={{ color: UI.muted, fontSize: 13, marginBottom: 10 }}>
            Similar alerts are grouped by source IP + type + priority within a 15-minute window.
          </div>

          {alertGroups.length === 0 ? (
            <div style={{ color: UI.muted }}>No grouped alerts found. Click “Rebuild Groups”.</div>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ textAlign: "left", color: "#cbd5e1" }}>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Priority</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Source IP</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Alert Type</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Total</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Max Risk</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Avg Risk</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>First Seen</th>
                    <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Last Seen</th>
                  </tr>
                </thead>
                <tbody>
                  {alertGroups.slice(0, 30).map((g) => (
                    <tr key={g.group_id} style={{ color: "white" }}>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{priorityPill(g.predicted_priority)}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, fontWeight: 900 }}>{g.source_ip}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{g.alert_type}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, fontWeight: 900 }}>{g.total_alerts}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{Number(g.max_risk).toFixed(2)}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{Number(g.avg_risk).toFixed(2)}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{fmtTime(g.first_seen)}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{fmtTime(g.last_seen)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {/* Alerts Table */}
        <Card
          title="Prioritized Alert Queue"
          subtitle="Analyst triage view (latest alerts)"
          style={{ marginTop: 14 }}
          right={
            <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                style={{
                  padding: 10,
                  borderRadius: 12,
                  border: `1px solid ${UI.border}`,
                  background: "rgba(2,6,23,0.55)",
                  color: UI.text,
                  fontWeight: 800,
                }}
              >
                <option value="All">All Priorities</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>

              <input
                placeholder="Search by id / IP / type / sensor..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                style={{
                  width: 340,
                  maxWidth: "100%",
                  padding: 10,
                  borderRadius: 12,
                  border: `1px solid ${UI.border}`,
                  background: "rgba(2,6,23,0.55)",
                  color: UI.text,
                  fontWeight: 700,
                }}
              />
            </div>
          }
        >
          <div style={{ marginTop: 8, color: UI.muted, fontSize: 13 }}>
            {loading ? "Loading..." : `Showing ${filteredAlerts.length} alerts`}
          </div>

          <div style={{ overflowX: "auto", marginTop: 10 }}>
            <table style={{ width: "100%", borderCollapse: "collapse", marginTop: 8 }}>
              <thead>
                <tr style={{ textAlign: "left", color: "#cbd5e1" }}>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Priority</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Risk</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Alert</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Type</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Sev</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Source</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Destination</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Sensor</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Time</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Comment</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Feedback</th>
                  <th style={{ padding: 10, borderBottom: `1px solid ${UI.border}` }}>Explain</th>
                </tr>
              </thead>

              <tbody>
                {filteredAlerts.map((a, idx) => {
                  const rb = riskBadge(a.risk_score);

                  const riskStyle =
                    rb.cls === "high"
                      ? { background: "rgba(239,68,68,0.20)", border: "1px solid rgba(239,68,68,0.35)", color: "#fecaca" }
                      : rb.cls === "medium"
                      ? { background: "rgba(245,158,11,0.18)", border: "1px solid rgba(245,158,11,0.35)", color: "#fde68a" }
                      : rb.cls === "low"
                      ? { background: "rgba(34,197,94,0.18)", border: "1px solid rgba(34,197,94,0.35)", color: "#bbf7d0" }
                      : { background: "rgba(148,163,184,0.12)", border: `1px solid ${UI.border}`, color: "#e5e7eb" };

                  return (
                    <tr
                      key={a.id}
                      style={{
                        color: "white",
                        background: idx % 2 === 0 ? "rgba(2,6,23,0.35)" : "transparent",
                      }}
                    >
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>
                        {priorityPill(a.predicted_priority)}
                      </td>

                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>
                        <span
                          style={{
                            display: "inline-flex",
                            alignItems: "center",
                            gap: 8,
                            padding: "4px 10px",
                            borderRadius: 999,
                            fontSize: 12,
                            fontWeight: 950,
                            letterSpacing: 0.2,
                            ...riskStyle,
                          }}
                        >
                          {rb.text}
                        </span>
                      </td>

                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, fontWeight: 900 }}>
                        {a.alert_id}
                      </td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{a.alert_type}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{a.severity}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{a.source_ip}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{a.destination_ip}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>{a.sensor}</td>
                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, color: UI.muted }}>
                        {fmtTime(a.timestamp)}
                      </td>

                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}`, color: "#cbd5e1" }}>
                        {a.analyst_comment ? a.analyst_comment : "-"}
                      </td>

                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>
                        {a.analyst_verdict ? (
                          <span
                            style={{
                              padding: "4px 10px",
                              borderRadius: 999,
                              fontSize: 12,
                              fontWeight: 950,
                              background: a.analyst_verdict === "TP" ? "rgba(34,197,94,0.18)" : "rgba(239,68,68,0.20)",
                              border:
                                a.analyst_verdict === "TP"
                                  ? "1px solid rgba(34,197,94,0.35)"
                                  : "1px solid rgba(239,68,68,0.35)",
                              color: a.analyst_verdict === "TP" ? "#bbf7d0" : "#fecaca",
                            }}
                            title={a.analyst_comment || ""}
                          >
                            {a.analyst_verdict === "TP" ? "Confirmed" : "FP"}
                          </span>
                        ) : (
                          <div style={{ display: "flex", gap: 8 }}>
                            <button
                              onClick={() => sendFeedback(a.id, "TP")}
                              style={{
                                padding: "6px 10px",
                                borderRadius: 12,
                                border: `1px solid ${UI.border}`,
                                background: "rgba(34,197,94,0.18)",
                                color: UI.text,
                                cursor: "pointer",
                                fontWeight: 950,
                              }}
                            >
                              TP
                            </button>

                            <button
                              onClick={() => sendFeedback(a.id, "FP")}
                              style={{
                                padding: "6px 10px",
                                borderRadius: 12,
                                border: `1px solid ${UI.border}`,
                                background: "rgba(239,68,68,0.20)",
                                color: UI.text,
                                cursor: "pointer",
                                fontWeight: 950,
                              }}
                            >
                              FP
                            </button>
                          </div>
                        )}
                      </td>

                      <td style={{ padding: 10, borderBottom: `1px solid ${UI.soft}` }}>
                        {a.explanation ? (
                          <button
                            onClick={() => setSelectedExplanation({ alert: a, explanation: a.explanation })}
                            style={{
                              padding: "6px 10px",
                              borderRadius: 12,
                              border: `1px solid ${UI.border}`,
                              background: "rgba(96,165,250,0.15)",
                              color: UI.text,
                              cursor: "pointer",
                              fontWeight: 950,
                            }}
                          >
                            Why?
                          </button>
                        ) : (
                          <span style={{ color: UI.muted }}>-</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </Card>

        {/* Footer */}
        <footer style={{ color: "#94a3b8", marginTop: 18, fontSize: 12 }}>
          Backend: {API_BASE} • Ensure Flask is running on port 5000
        </footer>

        {/* Explainability Modal */}
        {selectedExplanation && (
          <div
            style={{
              position: "fixed",
              top: 0,
              left: 0,
              width: "100vw",
              height: "100vh",
              background: "rgba(0,0,0,0.62)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              padding: 16,
              zIndex: 9999,
            }}
            onClick={() => setSelectedExplanation(null)}
          >
            <div
              style={{
                width: "100%",
                maxWidth: 700,
                background: UI.panelSolid,
                border: `1px solid ${UI.border}`,
                borderRadius: 18,
                padding: 16,
                boxShadow: "0 15px 45px rgba(0,0,0,0.45)",
              }}
              onClick={(e) => e.stopPropagation()}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
                <div>
                  <div style={{ color: UI.muted, fontSize: 12, fontWeight: 800 }}>Explainability</div>
                  <h3 style={{ color: "white", margin: 0, fontSize: 18, fontWeight: 950 }}>
                    Why this alert was prioritized?
                  </h3>
                </div>

                <button
                  onClick={() => setSelectedExplanation(null)}
                  style={{
                    padding: "8px 12px",
                    borderRadius: 12,
                    border: `1px solid ${UI.border}`,
                    background: "rgba(148,163,184,0.10)",
                    color: UI.text,
                    cursor: "pointer",
                    fontWeight: 950,
                  }}
                >
                  Close
                </button>
              </div>

              <div style={{ marginTop: 10, color: "#cbd5e1", lineHeight: 1.5 }}>
                <b>Alert ID:</b> {selectedExplanation.alert.alert_id}
                <br />
                <b>Type:</b> {selectedExplanation.alert.alert_type}
                <br />
                <b>Source IP:</b> {selectedExplanation.alert.source_ip}
              </div>

              <div
                style={{
                  marginTop: 12,
                  background: "rgba(59,130,246,0.12)",
                  border: "1px solid rgba(59,130,246,0.25)",
                  padding: 12,
                  borderRadius: 16,
                  color: UI.text,
                  fontWeight: 900,
                }}
              >
                {selectedExplanation.explanation.summary}
              </div>

              <div style={{ marginTop: 14, color: UI.text, fontWeight: 900 }}>Key Signals</div>
              <ul style={{ color: "#cbd5e1", marginTop: 8 }}>
                {selectedExplanation.explanation.reasons.map((r, idx) => (
                  <li key={idx} style={{ marginBottom: 8 }}>
                    {r}
                  </li>
                ))}
              </ul>

              <div style={{ marginTop: 12, color: UI.muted, fontSize: 13 }}>
                <b>Factors:</b> Severity={selectedExplanation.explanation.factors.severity}, EventCount=
                {selectedExplanation.explanation.factors.event_count}, Confidence=
                {selectedExplanation.explanation.factors.confidence}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}