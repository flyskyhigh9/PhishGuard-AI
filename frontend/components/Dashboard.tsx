"use client";

import {
  Activity,
  BrainCircuit,
  Database,
  Eye,
  FileSearch,
  Gauge,
  Globe2,
  KeyRound,
  Lock,
  Network,
  Radar,
  ShieldAlert,
  ShieldCheck,
  Timer,
} from "lucide-react";
import { useEffect, useState } from "react";

type HealthResponse = {
  status: string;
  app_name: string;
  app_env: string;
  demo_mode: boolean;
  api_version: string;
};

type ModelInfoResponse = {
  model_version: string;
  model_available: boolean;
  model_type: string;
  artifact_path: string | null;
  status: string;
};

type AIProviderResponse = {
  provider: string;
  base_url: string;
  model: string;
  enabled: boolean;
  configured: boolean;
  sdk_available: boolean;
  risk_scoring_enabled: boolean;
  status: string;
  usage: string;
};

type AIProbeResponse = {
  provider: string;
  model: string;
  enabled: boolean;
  configured: boolean;
  ready: boolean;
  status: string;
  duration_ms: number | null;
  response_preview: string | null;
  reasoning_received: boolean;
};

type AnalyzeResponse = {
  analysis_id: string;
  url: string;
  normalized_url: string;
  hostname: string;
  risk_score: number;
  classification: string;
  target_brand: string | null;
  analysis_duration_ms: number;
  signals: {
    lexical?: {
      lexical_score?: number;
      suspicious_keywords?: string[];
    };
    brand?: {
      brand_similarity_score?: number;
      brand_domain_mismatch?: boolean;
      authorized_domain?: boolean;
    };
    credential?: {
      credential_intention_score?: number;
      credential_terms?: string[];
    };
    threat_intelligence?: {
      threat_feed_match?: boolean;
      status?: string;
    };
    visual?: {
      status?: string;
      visual_similarity_score?: number | null;
    };
    ml?: {
      status?: string;
      ml_score?: number | null;
    };
    ai_explanation?: {
      status?: string;
      provider?: string;
      model?: string;
      content?: string | null;
      duration_ms?: number | null;
      reasoning_received?: boolean;
      risk_scoring_enabled?: boolean;
      error?: string;
    };
    timing?: {
      total_ms?: number;
    };
  };
  evidence: string[];
  screenshot_url: string | null;
  model_version: string;
  timestamp: string;
};

type ApiState<T> = {
  loading: boolean;
  data: T | null;
  error: string | null;
};

const initialState = { loading: true, data: null, error: null };

function statusClass(value: boolean | undefined) {
  if (value === true) return "good";
  if (value === false) return "warn";
  return "bad";
}

async function loadJson<T>(path: string): Promise<T> {
  const response = await fetch(path, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

async function loadState<T>(path: string): Promise<ApiState<T>> {
  try {
    return {
      loading: false,
      data: await loadJson<T>(path),
      error: null,
    };
  } catch (error) {
    return {
      loading: false,
      data: null,
      error: error instanceof Error ? error.message : "Unknown error",
    };
  }
}

export default function Dashboard() {
  const [url, setUrl] = useState(
    "http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/?session=secure-login&verify=account-update",
  );
  const [health, setHealth] = useState<ApiState<HealthResponse>>(initialState);
  const [model, setModel] = useState<ApiState<ModelInfoResponse>>(initialState);
  const [ai, setAi] = useState<ApiState<AIProviderResponse>>(initialState);
  const [aiProbe, setAiProbe] = useState<ApiState<AIProbeResponse>>(initialState);
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [analyzeError, setAnalyzeError] = useState<string | null>(null);
  const [currentTime, setCurrentTime] = useState("Local time syncing");

  useEffect(() => {
    let cancelled = false;

    async function refresh() {
      const [healthState, modelState, aiState, aiProbeState] = await Promise.all([
        loadState<HealthResponse>("/api/backend/health"),
        loadState<ModelInfoResponse>("/api/backend/model"),
        loadState<AIProviderResponse>("/api/backend/ai-provider"),
        loadState<AIProbeResponse>("/api/backend/ai-probe"),
      ]);
      if (cancelled) return;

      setHealth(healthState);
      setModel(modelState);
      setAi(aiState);
      setAiProbe(aiProbeState);
    }

    refresh();
    const interval = window.setInterval(refresh, 12000);
    return () => {
      cancelled = true;
      window.clearInterval(interval);
    };
  }, []);

  const backendOnline = health.data?.status === "ok";
  useEffect(() => {
    function refreshTime() {
      setCurrentTime(
        new Intl.DateTimeFormat("en-IN", {
          dateStyle: "medium",
          timeStyle: "medium",
          timeZone: "Asia/Kolkata",
        }).format(new Date()),
      );
    }

    refreshTime();
    const interval = window.setInterval(refreshTime, 1000);
    return () => window.clearInterval(interval);
  }, []);
  const lexicalScore = analysis?.signals.lexical?.lexical_score;
  const brandScore = analysis?.signals.brand?.brand_similarity_score;
  const credentialScore = analysis?.signals.credential?.credential_intention_score;
  const keywordFindings =
    analysis?.signals.lexical?.suspicious_keywords?.length
      ? analysis.signals.lexical.suspicious_keywords
      : ["No suspicious terms reported"];
  const credentialFindings =
    analysis?.signals.credential?.credential_terms?.length
      ? analysis.signals.credential.credential_terms
      : ["DOM credential form detection pending"];
  const aiExplanation = analysis?.signals.ai_explanation;

  async function handleAnalyze() {
    setAnalyzing(true);
    setAnalyzeError(null);
    try {
      const response = await fetch("/api/backend/analyze", {
        method: "POST",
        headers: {
          "content-type": "application/json",
        },
        body: JSON.stringify({ url }),
      });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail ?? "Analysis failed");
      }
      setAnalysis(payload as AnalyzeResponse);
    } catch (error) {
      setAnalysis(null);
      setAnalyzeError(error instanceof Error ? error.message : "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <div className="brand-lockup">
          <div className="mark" aria-hidden="true">
            <ShieldCheck size={21} />
          </div>
          <div>
            <h1 className="brand-title">PhishGuard AI</h1>
            <p className="brand-subtitle">
              SIH1454 · Quantum Spark · Cybersecurity MVP
            </p>
          </div>
        </div>

        <div className="status-strip">
          <span className={`pill ${backendOnline ? "good" : "warn"}`}>
            <Activity size={14} />
            Backend {backendOnline ? "Online" : "Unavailable"}
          </span>
          <span className="pill warn">
            <BrainCircuit size={14} />
            ML {model.data?.model_available ? "Ready" : "Not evaluated"}
          </span>
          <span className={`pill ${aiProbe.data?.ready ? "good" : "warn"}`}>
            <BrainCircuit size={14} />
            AI {aiProbe.data?.ready ? "Live" : "Probe pending"}
          </span>
          <span className="pill">
            <Timer size={14} />
            {currentTime}
          </span>
        </div>
      </header>

      <section className="main-grid">
        <div className="section">
          <div className="section-header">
            <div>
              <div className="section-kicker">URL Analysis Console</div>
              <h2 className="section-title">Phishing Domain Intelligence</h2>
              <p className="section-copy">
                Submit a URL to run live heuristic URL intelligence. ML,
                metadata, and visual signals stay clearly marked until their
                engines are implemented.
              </p>
            </div>
            <span className="pill warn">
              <ShieldAlert size={14} />
              Live MVP Slice
            </span>
          </div>

          <div className="analyze-panel">
            <div className="url-row">
              <input
                className="url-input"
                value={url}
                onChange={(event) => setUrl(event.target.value)}
                aria-label="URL to analyze"
              />
              <button
                className="primary-button"
                disabled={analyzing || !url.trim() || !backendOnline}
                onClick={handleAnalyze}
              >
                <Radar size={17} />
                {analyzing ? "Analyzing" : "Analyze"}
              </button>
            </div>

            {analyzeError ? (
              <div className="analysis-alert bad">{analyzeError}</div>
            ) : null}

            <div className="verdict-grid">
              <div className="metric">
                <div className="metric-label">
                  <Gauge size={15} />
                  Risk Score
                </div>
                <div className="metric-value">
                  {analysis ? analysis.risk_score.toFixed(1) : "--"}
                </div>
                <div className="metric-note">
                  {analysis
                    ? `${analysis.analysis_duration_ms} ms total`
                    : "Waiting for analysis"}
                </div>
              </div>
              <div className="metric">
                <div className="metric-label">
                  <ShieldAlert size={15} />
                  Classification
                </div>
                <div className="metric-value">
                  {analysis ? analysis.classification.replaceAll("_", " ") : "Pending"}
                </div>
                <div className="metric-note">BENIGN · SUSPICIOUS · HIGH RISK</div>
              </div>
              <div className="metric">
                <div className="metric-label">
                  <Globe2 size={15} />
                  Target Brand
                </div>
                <div className="metric-value">{analysis?.target_brand ?? "--"}</div>
                <div className="metric-note">
                  {analysis ? analysis.hostname : "Brand matching not evaluated"}
                </div>
              </div>
            </div>

            <div className="evidence-grid">
              <EvidenceCard
                icon={<FileSearch size={16} />}
                title="URL Intelligence"
                status={
                  lexicalScore === undefined ? "Pending" : `Score ${lexicalScore}`
                }
                findings={keywordFindings}
              />
              <EvidenceCard
                icon={<Database size={16} />}
                title="Domain Intelligence"
                status="Not evaluated"
                findings={["DNS pending", "SSL pending", "WHOIS pending"]}
              />
              <EvidenceCard
                icon={<Eye size={16} />}
                title="Visual Intelligence"
                status={analysis?.signals.visual?.status ?? "Pending"}
                findings={[
                  "Screenshot pending",
                  brandScore === undefined ? "Brand score pending" : `Brand score ${brandScore}`,
                  analysis?.signals.brand?.brand_domain_mismatch
                    ? "Authorized domain mismatch"
                    : "No mismatch reported",
                ]}
              />
              <EvidenceCard
                icon={<KeyRound size={16} />}
                title="Credential Analysis"
                status={
                  credentialScore === undefined
                    ? "Pending"
                    : `Intent ${credentialScore}`
                }
                findings={credentialFindings}
              />
            </div>

            {analysis ? (
              <div className="evidence-feed">
                <div className="side-title">
                  <FileSearch size={16} />
                  Why This Verdict
                </div>
                <ul className="finding-list">
                  {analysis.evidence.slice(0, 9).map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            ) : null}

            {aiExplanation?.status === "generated" && aiExplanation.content ? (
              <div className="evidence-feed">
                <div className="side-title">
                  <BrainCircuit size={16} />
                  AI Explanation Output
                </div>
                <p className="ai-output">{aiExplanation.content}</p>
                <div className="metric-note">
                  {aiExplanation.model} · {aiExplanation.duration_ms} ms · risk
                  scoring disabled
                </div>
              </div>
            ) : aiExplanation?.status === "failed" ? (
              <div className="analysis-alert bad">
                AI explanation failed: {aiExplanation.error}
              </div>
            ) : null}
          </div>
        </div>

        <aside className="side-stack">
          <section className="side-section">
            <h3 className="side-title">
              <Network size={16} />
              Runtime Status
            </h3>
            <div className="status-list">
              <StatusRow
                name="Backend API"
                value={
                  health.loading
                    ? "Checking"
                    : health.error ?? health.data?.status ?? "Unknown"
                }
                tone={health.error ? "bad" : backendOnline ? "good" : "warn"}
              />
              <StatusRow
                name="Environment"
                value={health.data?.app_env ?? "--"}
                tone={health.data ? "good" : "warn"}
              />
              <StatusRow
                name="Demo Mode"
                value={health.data?.demo_mode ? "Enabled" : "Disabled"}
                tone={statusClass(health.data?.demo_mode)}
              />
              <StatusRow
                name="API Version"
                value={health.data?.api_version ?? "--"}
                tone={health.data ? "good" : "warn"}
              />
            </div>
          </section>

          <section className="side-section">
            <h3 className="side-title">
              <BrainCircuit size={16} />
              Model and AI
            </h3>
            <div className="status-list">
              <StatusRow
                name="Structured ML"
                value={
                  analysis?.signals.ml?.status ??
                  model.data?.model_type ??
                  model.error ??
                  "--"
                }
                tone={model.data?.model_available ? "good" : "warn"}
              />
              <StatusRow
                name="Model Version"
                value={analysis?.model_version ?? model.data?.model_version ?? "--"}
                tone="warn"
              />
              <StatusRow
                name="NVIDIA Provider"
                value={ai.data?.status ?? ai.error ?? "--"}
                tone={ai.data?.status === "Ready." ? "good" : "warn"}
              />
              <StatusRow
                name="AI Model"
                value={ai.data?.model ?? "--"}
                tone={ai.data?.configured ? "good" : "warn"}
              />
              <StatusRow
                name="Live AI Probe"
                value={aiProbe.data?.status ?? aiProbe.error ?? "--"}
                tone={aiProbe.data?.ready ? "good" : "warn"}
              />
              <StatusRow
                name="AI Latency"
                value={
                  aiProbe.data?.duration_ms === null ||
                  aiProbe.data?.duration_ms === undefined
                    ? "--"
                    : `${aiProbe.data.duration_ms} ms`
                }
                tone={aiProbe.data?.ready ? "good" : "warn"}
              />
              <StatusRow
                name="AI Risk Scoring"
                value={ai.data?.risk_scoring_enabled ? "Enabled" : "Disabled"}
                tone="warn"
              />
              <StatusRow
                name="Last Analysis"
                value={analysis ? analysis.classification.replaceAll("_", " ") : "--"}
                tone={
                  analysis?.classification === "HIGH_RISK_PHISHING"
                    ? "bad"
                    : analysis?.classification === "SUSPICIOUS"
                      ? "warn"
                      : analysis
                        ? "good"
                        : "warn"
                }
              />
            </div>
          </section>

          <section className="side-section">
            <h3 className="side-title">
              <Eye size={16} />
              Visual Comparison
            </h3>
            <div className="visual-placeholder">
              <div className="screen-frame">
                <div className="screen-label">Submitted page</div>
                <div className="screen-state">
                  {analysis ? "Screenshot pending" : "No screenshot"}
                </div>
              </div>
              <div className="vs">VS</div>
              <div className="screen-frame">
                <div className="screen-label">Reference brand</div>
                <div className="screen-state">
                  {analysis?.target_brand ?? "No reference"}
                </div>
              </div>
            </div>
          </section>

          <section className="side-section">
            <h3 className="side-title">
              <Lock size={16} />
              Evidence Timeline
            </h3>
            <ol className="timeline">
              {(analysis?.evidence.slice(0, 4) ?? [
                "Backend service verified",
                "Model status confirmed as not evaluated",
                "AI provider exposed as optional status only",
                "Submit a URL to run heuristic URL intelligence",
              ]).map((item, index) => (
                <li key={`${index}-${item}`}>
                  <span className="timeline-index">{index + 1}</span>
                  {item}
                </li>
              ))}
            </ol>
          </section>
        </aside>
      </section>

      <p className="footer-note">
        Risk score is an analytical estimate, not proof of malicious intent.
        The LLM is used only for explanation output when configured; risk
        scoring remains local heuristic logic until a trained ML artifact exists.
      </p>
    </main>
  );
}

function EvidenceCard({
  icon,
  title,
  status,
  findings,
}: {
  icon: React.ReactNode;
  title: string;
  status: string;
  findings: string[];
}) {
  return (
    <article className="evidence-card">
      <div className="evidence-top">
        <div className="evidence-title">
          {icon}
          {title}
        </div>
        <span className="score">{status}</span>
      </div>
      <ul className="finding-list">
        {findings.map((finding) => (
          <li key={finding}>{finding}</li>
        ))}
      </ul>
    </article>
  );
}

function StatusRow({
  name,
  value,
  tone,
}: {
  name: string;
  value: string;
  tone: "good" | "warn" | "bad";
}) {
  return (
    <div className="status-row">
      <span className="status-name">{name}</span>
      <span className={`status-value ${tone}`}>{value}</span>
    </div>
  );
}
