import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/api";
import "./Results.css";

interface AgentResult {
  analysis?: string;
  recommendations?: string[];
  risks?: string[];
  next_steps?: string[];
  [key: string]: unknown;
}

interface ProjectData {
  project_name: string;
  description: string;
  target_market: string;
  budget: string;
  timeline: string;
}

interface FinalReport {
  summary?: string;
  key_recommendations?: string[];
  technical_view?: string;
  marketing_view?: string;
  next_steps?: string[];
  [key: string]: unknown;
}

interface ProjectResponse {
  project_id: number;
  project: ProjectData;
  agent_results: AgentResult[];
  final_report: FinalReport | null;
}

function Results() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  const [data, setData] = useState<ProjectResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (projectId) {
      loadResults(projectId);
    }
  }, [projectId]);

  const loadResults = async (id: string) => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get<ProjectResponse>(
        `/projects/${id}`
      );

      console.log("RESULTS DATA:", response.data);

      setData(response.data);
    } catch (err: any) {
      console.error("RESULTS ERROR:", err);

      if (err.response) {
        setError(
          `Backend returned ${err.response.status}: ${
            err.response.data?.detail || "Request failed"
          }`
        );
      } else {
        setError("Cannot connect to backend.");
      }
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="results-page">
        <p>Loading results...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="results-page">
        <button
          className="back-btn"
          onClick={() => navigate("/")}
        >
          ← Back to Dashboard
        </button>

        <p className="error-message">{error}</p>

        <button
          className="retry-btn"
          onClick={() => projectId && loadResults(projectId)}
        >
          Retry
        </button>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="results-page">
        <p>No results found.</p>
      </div>
    );
  }

  const project = data.project;
  const finalReport = data.final_report;
  const agents = data.agent_results || [];

  return (
    <div className="results-page">

      {/* Header */}
      <div className="results-header">

        <div>
          <button
            className="back-btn"
            onClick={() =>
              navigate(`/projects/${data.project_id}`)
            }
          >
            ← Back to Project
          </button>

          <h1>Evaluation Results</h1>

          <p>
            {project.project_name}
          </p>
        </div>

        <div className="results-actions">

          <button
            className="secondary-btn"
            onClick={() =>
              navigate(`/projects/${data.project_id}/chatbot`)
            }
          >
            💬 Chatbot
          </button>

          <button
            className="primary-btn"
            onClick={() =>
              navigate(`/projects/${data.project_id}/evaluate`)
            }
          >
            📊 Run Evaluation
          </button>

        </div>

      </div>

      {/* Project Summary */}
      <section className="results-card">

        <h2>Project Summary</h2>

        <div className="summary-grid">

          <div>
            <span>Project</span>
            <strong>{project.project_name}</strong>
          </div>

          <div>
            <span>Target Market</span>
            <strong>{project.target_market}</strong>
          </div>

          <div>
            <span>Budget</span>
            <strong>{project.budget}</strong>
          </div>

          <div>
            <span>Timeline</span>
            <strong>{project.timeline}</strong>
          </div>

        </div>

      </section>

      {/* Final Report */}
      <section className="results-card">

        <h2>Final Report</h2>

        {!finalReport ? (
          <div className="empty-state">
            <h3>No evaluation completed yet</h3>

            <p>
              Run the evaluation to generate the technical,
              marketing, risk, reflection, and final report
              results.
            </p>

            <button
              className="primary-btn"
              onClick={() =>
                navigate(`/projects/${data.project_id}/evaluate`)
              }
            >
              Run Evaluation
            </button>
          </div>
        ) : (
          <div className="report-content">

            {finalReport.summary && (
              <div className="report-section">
                <h3>Summary</h3>
                <p>{finalReport.summary}</p>
              </div>
            )}

            {Array.isArray(finalReport.key_recommendations) &&
              finalReport.key_recommendations.length > 0 && (
                <div className="report-section">
                  <h3>Key Recommendations</h3>

                  <ul>
                    {finalReport.key_recommendations.map(
                      (item, index) => (
                        <li key={index}>
                          {item}
                        </li>
                      )
                    )}
                  </ul>
                </div>
              )}

            {finalReport.technical_view && (
              <div className="report-section">
                <h3>Technical View</h3>
                <p>{finalReport.technical_view}</p>
              </div>
            )}

            {finalReport.marketing_view && (
              <div className="report-section">
                <h3>Marketing View</h3>
                <p>{finalReport.marketing_view}</p>
              </div>
            )}

            {Array.isArray(finalReport.next_steps) &&
              finalReport.next_steps.length > 0 && (
                <div className="report-section">
                  <h3>Next Steps</h3>

                  <ul>
                    {finalReport.next_steps.map(
                      (item, index) => (
                        <li key={index}>
                          {item}
                        </li>
                      )
                    )}
                  </ul>
                </div>
              )}

          </div>
        )}

      </section>

      {/* Agent Results */}
      <section className="results-card">

        <h2>Agent Results</h2>

        {agents.length === 0 ? (
          <p className="muted">
            No agent results available yet.
          </p>
        ) : (
          <div className="agent-results">

            {agents.map((agent, index) => (

              <div
                className="agent-result-card"
                key={index}
              >

                <h3>
                  Agent {index + 1}
                </h3>

                {agent.analysis && (
                  <div>
                    <h4>Analysis</h4>
                    <p>{agent.analysis}</p>
                  </div>
                )}

                {Array.isArray(agent.recommendations) &&
                  agent.recommendations.length > 0 && (
                    <div>
                      <h4>Recommendations</h4>

                      <ul>
                        {agent.recommendations.map(
                          (item, itemIndex) => (
                            <li key={itemIndex}>
                              {item}
                            </li>
                          )
                        )}
                      </ul>
                    </div>
                  )}

                {Array.isArray(agent.risks) &&
                  agent.risks.length > 0 && (
                    <div>
                      <h4>Risks</h4>

                      <ul>
                        {agent.risks.map(
                          (item, itemIndex) => (
                            <li key={itemIndex}>
                              {item}
                            </li>
                          )
                        )}
                      </ul>
                    </div>
                  )}

                {Array.isArray(agent.next_steps) &&
                  agent.next_steps.length > 0 && (
                    <div>
                      <h4>Next Steps</h4>

                      <ul>
                        {agent.next_steps.map(
                          (item, itemIndex) => (
                            <li key={itemIndex}>
                              {item}
                            </li>
                          )
                        )}
                      </ul>
                    </div>
                  )}

              </div>

            ))}

          </div>
        )}

      </section>

    </div>
  );
}

export default Results;