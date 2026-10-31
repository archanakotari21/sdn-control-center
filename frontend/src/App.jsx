
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

const policyRules = [
  {
    number: "01",
    title: "Host Validation",
    description: "Source and destination hosts must be different.",
    condition: "Source host ≠ Destination host",
    icon: "◇",
  },
  {
    number: "02",
    title: "Bandwidth Limit",
    description: "Requested bandwidth must not exceed 1000 Mbps.",
    condition: "Maximum bandwidth: 1000 Mbps",
    icon: "↗",
  },
  {
    number: "03",
    title: "Latency Validation",
    description: "Maximum latency must be a positive value.",
    condition: "Maximum latency > 0 ms",
    icon: "◷",
  },
];

function App() {
  const [request, setRequest] = useState("");
  const [intents, setIntents] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [backendOnline, setBackendOnline] = useState(false);
  const [activePage, setActivePage] = useState("overview");

  async function loadIntents() {
    try {
      const response = await fetch(`${API}/intents`);

      if (!response.ok) {
        throw new Error("Backend unavailable");
      }

      const data = await response.json();
      setIntents(Array.isArray(data) ? data : data.intents || []);
      setBackendOnline(true);
    } catch (err) {
      setBackendOnline(false);
      setError("Could not load intents. Check your backend.");
    }
  }

  useEffect(() => {
    loadIntents();
  }, []);

  async function submitIntent(event) {
    event.preventDefault();

    if (!request.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API}/intents/parse`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ text: request.trim() }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail || "Could not process intent")
        );
      }

      setResult(data);
      setRequest("");
      await loadIntents();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function renderIntentTable() {
    if (intents.length === 0) {
      return (
        <div className="empty-state">
          <div className="empty-icon">≡</div>
          <strong>No intents found</strong>
          <p>Submit a network intent to see it here.</p>
        </div>
      );
    }

    return (
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>TYPE</th>
              <th>SOURCE</th>
              <th>DESTINATION</th>
              <th>BANDWIDTH</th>
              <th>LATENCY</th>
              <th>STATUS</th>
            </tr>
          </thead>

          <tbody>
            {intents
              .slice()
              .reverse()
              .map((intent, index) => (
                <tr key={intent.id ?? index}>
                  <td>#{intent.id ?? "—"}</td>

                  <td>
                    <span className="type-tag">
                      {intent.intent_type ?? "—"}
                    </span>
                  </td>

                  <td>{intent.source_host ?? "—"}</td>
                  <td>{intent.destination_host ?? "—"}</td>

                  <td>
                    {intent.bandwidth_mbps != null
                      ? `${intent.bandwidth_mbps} Mbps`
                      : "—"}
                  </td>

                  <td>
                    {intent.max_latency_ms != null
                      ? `${intent.max_latency_ms} ms`
                      : "—"}
                  </td>

                  <td>
                    <span className="status-tag">
                      <span className="status-dot" />
                      Saved
                    </span>
                  </td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>
    );
  }

  function renderPolicyPage() {
    return (
      <section className="panel">
        <p className="eyebrow">NETWORK SECURITY</p>
        <h2>Policy Engine</h2>

        <p className="panel-description">
          Every network intent is checked against these rules before
          the system sends it to the SDN controller.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
            gap: "18px",
            marginTop: "28px",
          }}
        >
          {policyRules.map((rule) => (
            <article
              key={rule.number}
              style={{
                border: "1px solid var(--border-color, #e2e8f0)",
                borderRadius: "14px",
                padding: "22px",
                background: "var(--card-background, #ffffff)",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "18px",
                }}
              >
                <span
                  style={{
                    fontSize: "13px",
                    fontWeight: "700",
                    color: "#64748b",
                  }}
                >
                  RULE {rule.number}
                </span>

                <span style={{ fontSize: "24px", color: "#0d9488" }}>
                  {rule.icon}
                </span>
              </div>

              <h3 style={{ margin: "0 0 10px", fontSize: "18px" }}>
                {rule.title}
              </h3>

              <p
                style={{
                  color: "#64748b",
                  lineHeight: "1.6",
                  minHeight: "52px",
                  fontSize: "14px",
                }}
              >
                {rule.description}
              </p>

              <div
                style={{
                  marginTop: "18px",
                  padding: "12px",
                  borderRadius: "8px",
                  background: "#f0fdfa",
                  color: "#0f766e",
                  fontSize: "13px",
                  fontWeight: "600",
                }}
              >
                {rule.condition}
              </div>

              <div
                style={{
                  marginTop: "18px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                  color: "#15803d",
                  fontSize: "13px",
                  fontWeight: "600",
                }}
              >
                <span>●</span>
                Active in backend
              </div>
            </article>
          ))}
        </div>

        <div className="pipeline-note" style={{ marginTop: "28px" }}>
          <span>✓</span>
          <p>
            Policy validation is enabled. Intents that fail a policy
            check are rejected before controller execution.
          </p>
        </div>

        <div style={{ marginTop: "22px" }}>
          <h3 style={{ fontSize: "16px" }}>Policy validation flow</h3>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              flexWrap: "wrap",
              gap: "10px",
              marginTop: "14px",
            }}
          >
            {["Network Intent", "Policy Checks", "Decision", "Controller"].map(
              (step, index) => (
                <div
                  key={step}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "10px",
                  }}
                >
                  <span
                    style={{
                      padding: "12px 15px",
                      border: "1px solid #cbd5e1",
                      borderRadius: "9px",
                      background: "#f8fafc",
                      fontSize: "13px",
                      fontWeight: "600",
                    }}
                  >
                    {step}
                  </span>

                  {index !== 3 && (
                    <span style={{ color: "#0d9488" }}>→</span>
                  )}
                </div>
              )
            )}
          </div>

          <p
            style={{
              marginTop: "14px",
              fontSize: "13px",
              color: "#64748b",
            }}
          >
            The controller receives an intent only when all policy checks pass.
          </p>
        </div>
      </section>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">N</div>
          <div>
            <h2>NetIntent</h2>
            <p>SDN CONTROL CENTER</p>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          <button
            className={`nav-item ${activePage === "overview" ? "active" : ""}`}
            onClick={() => setActivePage("overview")}
          >
            <span>◈</span> Overview
          </button>

          <button
            className={`nav-item ${activePage === "intent" ? "active" : ""}`}
            onClick={() => setActivePage("intent")}
          >
            <span>⌘</span> Intent Manager
          </button>

          <button
            className={`nav-item ${activePage === "policies" ? "active" : ""}`}
            onClick={() => setActivePage("policies")}
          >
            <span>◇</span> Policy Engine
          </button>

          <button
            className={`nav-item ${activePage === "controller" ? "active" : ""}`}
            onClick={() => setActivePage("controller")}
          >
            <span>⌁</span> SDN Controller
          </button>

          <button
            className={`nav-item ${activePage === "history" ? "active" : ""}`}
            onClick={() => setActivePage("history")}
          >
            <span>≡</span> Intent History
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="environment">
            <span className="status-dot" />
            <div>
              <strong>Development mode</strong>
              <p>Mock controller enabled</p>
            </div>
          </div>

          <p className="version">SDN CONTROL CENTER · v1.0</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">
              NETWORK AUTOMATION / {activePage.toUpperCase()}
            </p>

            <h1>
              {activePage === "overview"
                ? "Control Center"
                : activePage === "intent"
                ? "Intent Manager"
                : activePage === "policies"
                ? "Policy Engine"
                : activePage === "controller"
                ? "SDN Controller"
                : "Intent History"}
            </h1>

            <p className="subtitle">
              Manage and monitor your network intents.
            </p>
          </div>

          <div className="connection-pill">
            <span
              className={`status-dot ${backendOnline ? "" : "offline"}`}
            />
            API {backendOnline ? "Connected" : "Not connected"}
          </div>
        </header>

        {activePage === "overview" && (
          <>
            <section className="welcome-banner">
              <div className="banner-copy">
                <span className="banner-tag">
                  INTENT-BASED NETWORKING
                </span>

                <h2>Make your network understand you.</h2>

                <p>
                  Describe what you need in plain English. The system
                  parses your intent, validates network policies, and
                  simulates controller execution.
                </p>

                <button
                  className="primary-link"
                  onClick={() => setActivePage("intent")}
                >
                  Create an intent <span>↗</span>
                </button>
              </div>

              <div className="network-art" aria-hidden="true">
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="network-node node-top">AI</div>
                <div className="network-node node-left">H1</div>
                <div className="network-node node-center">SDN</div>
                <div className="network-node node-right">H2</div>
                <div className="network-node node-bottom">POL</div>
                <div className="network-line line-one" />
                <div className="network-line line-two" />
                <div className="network-line line-three" />
                <div className="network-line line-four" />
              </div>
            </section>

            <section className="stats-grid">
              <article className="stat-card">
                <div className="stat-top">
                  <span>Total intents</span>
                  <span className="stat-icon teal">⌘</span>
                </div>
                <strong>{intents.length}</strong>
                <p>Recorded in the database</p>
              </article>

              <article className="stat-card">
                <div className="stat-top">
                  <span>Policy rules</span>
                  <span className="stat-icon green">✓</span>
                </div>
                <strong>{policyRules.length}</strong>
                <p>Configured validation rules</p>
              </article>

              <article className="stat-card">
                <div className="stat-top">
                  <span>Policy engine</span>
                  <span className="stat-icon purple">◇</span>
                </div>
                <strong className="text-status">Enabled</strong>
                <p>Rules checked before execution</p>
              </article>

              <article className="stat-card">
                <div className="stat-top">
                  <span>Controller</span>
                  <span className="stat-icon orange">⌁</span>
                </div>
                <strong className="text-status">Mock SDN</strong>
                <p>Simulation mode · no live changes</p>
              </article>
            </section>

            <section className="panel history-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">DATABASE</p>
                  <h2>Recent intents</h2>
                </div>

                <button className="refresh-button" onClick={loadIntents}>
                  ↻ Refresh
                </button>
              </div>

              {renderIntentTable()}

              <div className="table-footer">
                <span>{intents.length} record(s) loaded</span>
                <span>Data from FastAPI · SQLite</span>
              </div>
            </section>
          </>
        )}

        {activePage === "intent" && (
          <section className="panel intent-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">NATURAL LANGUAGE</p>
                <h2>Create network intent</h2>
              </div>
              <span className="step-badge">STEP 01</span>
            </div>

            <p className="panel-description">
              Describe the network outcome you want to achieve.
            </p>

            <form onSubmit={submitIntent}>
              <label htmlFor="intent-request">Your intent</label>

              <textarea
                id="intent-request"
                value={request}
                onChange={(event) => setRequest(event.target.value)}
                placeholder="Example: Connect host1 to host2 with 100 Mbps bandwidth"
                rows={4}
              />

              <div className="input-hint">
                <span>Be specific about hosts and requirements.</span>
                <span>{request.length} characters</span>
              </div>

              <button
                className="submit-button"
                type="submit"
                disabled={loading}
              >
                {loading ? "Processing intent..." : "Parse and validate intent"}
                <span>→</span>
              </button>
            </form>

            {error && (
              <div className="feedback error-feedback" role="alert">
                <strong>Request failed</strong>
                <p>{error}</p>
              </div>
            )}

            {result && (
              <div className="feedback success-feedback" aria-live="polite">
                <strong>Intent processed successfully</strong>
                <p>Review the details below.</p>
                <pre>{JSON.stringify(result, null, 2)}</pre>
              </div>
            )}

            <div className="example-box">
              <span className="example-icon">✦</span>
              <div>
                <strong>Try an example</strong>
                <p>Connect host1 to host2 with 100 Mbps bandwidth</p>
              </div>

              <button
                type="button"
                className="use-example"
                onClick={() =>
                  setRequest(
                    "Connect host1 to host2 with 100 Mbps bandwidth"
                  )
                }
              >
                Use
              </button>
            </div>
          </section>
        )}

        {activePage === "history" && (
          <section className="panel history-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">DATABASE</p>
                <h2>Intent History</h2>
              </div>

              <button className="refresh-button" onClick={loadIntents}>
                ↻ Refresh
              </button>
            </div>

            {renderIntentTable()}

            <div className="table-footer">
              <span>{intents.length} record(s) loaded</span>
              <span>Data from FastAPI · SQLite</span>
            </div>
          </section>
        )}

        {activePage === "policies" && renderPolicyPage()}

        {activePage === "controller" && (
          <section className="panel">
            <p className="eyebrow">NETWORK EXECUTION</p>
            <h2>SDN Controller</h2>

            <p className="panel-description">
              Your project currently uses a mock SDN controller.
            </p>

            <div className="pipeline-note">
              <span>ⓘ</span>
              <p>
                Network actions are simulated. No physical network devices
                are being configured.
              </p>
            </div>
          </section>
        )}

        <footer className="footer">
          <span>NetIntent · AI-Driven SDN Control Center</span>
          <span>Built with React + FastAPI</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
