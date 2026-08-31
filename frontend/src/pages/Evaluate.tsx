import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/api";
import "./Evaluate.css";

interface EvaluationResponse {
  project_id?: number;
  quality_score?: number;
  technical_result?: unknown;
  marketing_result?: unknown;
  risk_assessment_result?: unknown;
  chief_of_staff_result?: unknown;
  final_report?: unknown;
  message?: string;
}

function Evaluate() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<EvaluationResponse | null>(null);
  const [error, setError] = useState("");

  const runEvaluation = async () => {
    if (!projectId) {
      setError("Project ID is missing.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResult(null);

      const response = await api.post<EvaluationResponse>(
        `/projects/${projectId}/evaluate`
      );

      console.log("EVALUATION RESPONSE:", response.data);

      setResult(response.data);
    } catch (err: any) {
      console.error("EVALUATION ERROR:", err);

      if (err.response) {
        setError(
          `Backend returned ${err.response.status}: ${
            err.response.data?.detail || "Evaluation failed"
          }`
        );
      } else {
        setError("Cannot connect to backend.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="evaluate-page">

      <button
        className="back-btn"
        onClick={() =>
          navigate(`/projects/${projectId}`)
        }
      >
        ← Back to Project
      </button>

      <div className="evaluate-header">
        <div>
          <h1>Run Evaluation</h1>
          <p>
            Analyze this startup using the multi-agent workflow.
          </p>
        </div>
      </div>

      <section className="evaluate-card">

        <h2>Evaluation Areas</h2>

        <div className="evaluation-list">

          <div className="evaluation-item">
            <span>⚙️</span>
            <div>
              <strong>Technical Feasibility</strong>
              <p>Analyze technical viability.</p>
            </div>
          </div>

          <div className="evaluation-item">
            <span>📈</span>
            <div>
              <strong>Market Opportunity</strong>
              <p>Analyze the target market and positioning.</p>
            </div>
          </div>

          <div className="evaluation-item">
            <span>⚠️</span>
            <div>
              <strong>Risk Assessment</strong>
              <p>Identify major startup risks.</p>
            </div>
          </div>

          <div className="evaluation-item">
            <span>👔</span>
            <div>
              <strong>Chief of Staff</strong>
              <p>Combine and reconcile agent findings.</p>
            </div>
          </div>

          <div className="evaluation-item">
            <span>🔄</span>
            <div>
              <strong>Self Reflection</strong>
              <p>Review and improve the analysis.</p>
            </div>
          </div>

          <div className="evaluation-item">
            <span>📄</span>
            <div>
              <strong>Final Report</strong>
              <p>Generate the consolidated startup report.</p>
            </div>
          </div>

        </div>

        <button
          className="run-btn"
          onClick={runEvaluation}
          disabled={loading}
        >
          {loading ? "Running Evaluation..." : "▶ Start Evaluation"}
        </button>

      </section>

      {loading && (
        <section className="status-card">
          <div className="spinner" />
          <h3>Evaluation in progress...</h3>
          <p>
            The multi-agent workflow is running. This may take
            some time.
          </p>
        </section>
      )}

      {error && (
        <section className="error-card">
          <h3>Evaluation Failed</h3>
          <p>{error}</p>
        </section>
      )}

      {result && !loading && (
        <section className="success-card">

          <h2>Evaluation Completed</h2>

          {result.quality_score !== undefined && (
            <div className="score-box">
              <span>Quality Score</span>
              <strong>
                {result.quality_score.toFixed(2)}
              </strong>
            </div>
          )}

          <p>
            {result.message ||
              "The startup evaluation has been completed."}
          </p>

          <button
            className="results-btn"
            onClick={() =>
              navigate(`/projects/${projectId}/results`)
            }
          >
            View Evaluation Results
          </button>

        </section>
      )}

    </div>
  );
}

export default Evaluate;