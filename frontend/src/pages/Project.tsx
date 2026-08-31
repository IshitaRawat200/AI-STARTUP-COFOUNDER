import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/api";
import "./Project.css";

type ProjectTab = "overview" | "chatbot" | "evaluate" | "results";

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
  created_at: string;
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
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

interface EvaluationResponse {
  quality_score?: number;
  message?: string;
  [key: string]: unknown;
}

function Project() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  // =========================
  // Main state
  // =========================

  const [activeTab, setActiveTab] = useState<ProjectTab>("overview");

  const [data, setData] = useState<ProjectResponse | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  // =========================
  // Evaluation state
  // =========================

  const [evaluationLoading, setEvaluationLoading] = useState(false);

  const [evaluationError, setEvaluationError] = useState("");

  const [evaluationMessage, setEvaluationMessage] = useState("");

  const [evaluationScore, setEvaluationScore] = useState<number | null>(null);

  // =========================
  // Chat state
  // =========================

  const [chatQuestion, setChatQuestion] = useState("");

  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content: "Hello! How can I assist you with your startup?",
    },
  ]);

  const [chatLoading, setChatLoading] = useState(false);

  // =========================
  // Load project
  // =========================

  useEffect(() => {
    if (projectId) {
      loadProject(projectId);
      loadChatHistory(projectId);
    }
  }, [projectId]);

  const loadProject = async (id: string) => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get<ProjectResponse>(`/projects/${id}`);

      console.log("PROJECT DETAILS:", response.data);

      setData(response.data);

      // Update greeting with actual project name
      setChatMessages((previous) => {
        if (previous.length === 1 && previous[0].role === "assistant") {
          return [
            {
              role: "assistant",
              content: `Hello! How can I assist you with your ${response.data.project.project_name} project?`,
            },
          ];
        }

        return previous;
      });
    } catch (err: any) {
      console.error("PROJECT DETAILS ERROR:", err);

      if (err.response) {
        setError(
          `Backend returned ${err.response.status}: ${
            err.response.data?.detail || "Request failed"
          }`,
        );
      } else {
        setError("Cannot connect to backend.");
      }
    } finally {
      setLoading(false);
    }
  };

  const loadChatHistory = async (id: string) => {
    try {
      const response = await api.get(`/projects/${id}/chat/history`);

      console.log("CHAT HISTORY:", response.data);

      const messages = response.data.messages || [];

      if (messages.length > 0) {
        setChatMessages(
          messages.map((message: { role: string; message: string }) => ({
            role: message.role === "user" ? "user" : "assistant",
            content: message.message,
          })),
        );
      }
    } catch (error) {
      console.error("CHAT HISTORY ERROR:", error);
    }
  };
  // =========================
  // Run evaluation
  // =========================

  const runEvaluation = async () => {
    if (!projectId) {
      return;
    }

    // Prevent accidental re-running
    if (data?.final_report) {
      const confirmed = window.confirm(
        "This project has already been evaluated.\n\n" +
          "Running the evaluation again will execute the AI workflow again " +
          "and may use additional LLM/API resources.\n\n" +
          "Do you want to run it again?",
      );

      if (!confirmed) {
        return;
      }
    }

    try {
      setEvaluationLoading(true);
      setEvaluationError("");
      setEvaluationMessage("");
      setEvaluationScore(null);

      const response = await api.post<EvaluationResponse>(
        `/projects/${projectId}/evaluate`,
      );

      console.log("EVALUATION RESPONSE:", response.data);

      const score =
        typeof response.data.quality_score === "number"
          ? response.data.quality_score
          : null;

      setEvaluationScore(score);

      setEvaluationMessage(
        response.data.message || "Evaluation completed successfully.",
      );

      // Reload saved evaluation data
      await loadProject(projectId);

      // Open results
      setActiveTab("results");
    } catch (err: any) {
      console.error("EVALUATION ERROR:", err);

      if (err.response) {
        setEvaluationError(
          `Backend returned ${err.response.status}: ${
            err.response.data?.detail || "Evaluation failed"
          }`,
        );
      } else {
        setEvaluationError("Cannot connect to backend.");
      }
    } finally {
      setEvaluationLoading(false);
    }
  };
  // =========================
  // Send chatbot message
  // =========================

  const sendChatMessage = async () => {
    if (!projectId || !chatQuestion.trim() || chatLoading) {
      return;
    }

    const question = chatQuestion.trim();

    // Show user message immediately
    setChatMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: question,
      },
    ]);

    // Clear input
    setChatQuestion("");

    try {
      setChatLoading(true);

      const response = await api.post(`/projects/${projectId}/chat`, {
        question,
      });

      console.log("CHAT RESPONSE:", response.data);

      const answer =
        response.data.answer ||
        response.data.response ||
        response.data.message ||
        "No answer returned.";

      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: answer,
        },
      ]);
    } catch (err: any) {
      console.error("CHAT ERROR:", err);

      const errorMessage = err.response
        ? `Backend returned ${err.response.status}: ${
            err.response.data?.detail || "Chat request failed"
          }`
        : "Cannot connect to backend.";

      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: errorMessage,
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  // =========================
  // Loading
  // =========================

  if (loading) {
    return (
      <div className="project-page">
        <p>Loading project...</p>
      </div>
    );
  }

  // =========================
  // Error
  // =========================

  if (error) {
    return (
      <div className="project-page">
        <button className="back-btn" onClick={() => navigate("/")}>
          ← Back to Dashboard
        </button>

        <p className="error-message">{error}</p>

        <button
          className="primary-btn"
          onClick={() => projectId && loadProject(projectId)}
        >
          Retry
        </button>
      </div>
    );
  }

  // =========================
  // No data
  // =========================

  if (!data) {
    return (
      <div className="project-page">
        <p>Project not found.</p>
      </div>
    );
  }

  // =========================
  // Project data
  // =========================

  const project = data.project;

  const technicalAgent = data.agent_results[0];

  const marketingAgent = data.agent_results[1];

  const allRisks = data.agent_results.flatMap((agent) =>
    Array.isArray(agent.risks) ? agent.risks : [],
  );

  const allRecommendations = data.agent_results.flatMap((agent) =>
    Array.isArray(agent.recommendations) ? agent.recommendations : [],
  );

  // =========================
  // Render
  // =========================

  return (
    <div className="project-page">
      {/* =========================================
          HEADER
      ========================================= */}

      <div className="project-header">
        <div>
          <button className="back-btn" onClick={() => navigate("/")}>
            ← Back to Dashboard
          </button>

          <h1>{project.project_name}</h1>

          <p>Startup Project #{data.project_id}</p>
        </div>
      </div>

      {/* =========================================
          TABS
      ========================================= */}

      <div className="project-tabs">
        <button
          className={activeTab === "overview" ? "tab active" : "tab"}
          onClick={() => setActiveTab("overview")}
        >
          Overview
        </button>

        <button
          className={activeTab === "chatbot" ? "tab active" : "tab"}
          onClick={() => setActiveTab("chatbot")}
        >
          Chatbot
        </button>

        <button
          className={activeTab === "evaluate" ? "tab active" : "tab"}
          onClick={() => setActiveTab("evaluate")}
        >
          Evaluate
        </button>

        <button
          className={activeTab === "results" ? "tab active" : "tab"}
          onClick={() => setActiveTab("results")}
        >
          Results
        </button>
      </div>

      {/* =========================================
          OVERVIEW
      ========================================= */}

      {activeTab === "overview" && (
        <>
          <section className="project-card">
            <h2>Project Information</h2>

            <div className="info-grid">
              <div className="info-item">
                <span>Project Name</span>

                <strong>{project.project_name}</strong>
              </div>

              <div className="info-item">
                <span>Target Market</span>

                <strong>{project.target_market}</strong>
              </div>

              <div className="info-item">
                <span>Budget</span>

                <strong>{project.budget}</strong>
              </div>

              <div className="info-item">
                <span>Timeline</span>

                <strong>{project.timeline}</strong>
              </div>
              <div className="project-created">
                <span>created on: </span>
                <strong>
                  {project.created_at
                    ? new Date(project.created_at).toLocaleString()
                    : "—"}
                </strong>
              </div>
            </div>

            <div className="description-box">
              <h3>Description</h3>

              <p>{project.description}</p>
            </div>
          </section>

          <section className="project-card">
            <h2>Quick Actions</h2>

            <div className="quick-actions">
              <button
                className="action-card"
                onClick={() => setActiveTab("chatbot")}
              >
                <span className="action-icon">💬</span>

                <strong>Ask AI Co-Founder</strong>

                <small>Ask questions about your startup.</small>
              </button>

              <button
                className="action-card"
                onClick={() => setActiveTab("evaluate")}
              >
                <span className="action-icon">📊</span>

                <strong>Run Evaluation</strong>

                <small>Analyze your startup with the AI workflow.</small>
              </button>

              <button
                className="action-card"
                onClick={() => setActiveTab("results")}
              >
                <span className="action-icon">📄</span>

                <strong>View Results</strong>

                <small>See your evaluation and recommendations.</small>
              </button>
            </div>
          </section>
        </>
      )}

      {/* =========================================
          CHATBOT
      ========================================= */}

      {activeTab === "chatbot" && (
        <section className="project-card">
          <div className="tab-heading">
            <div>
              <h2>AI Co-Founder Chatbot</h2>

              <p>Ask questions about your startup.</p>
            </div>

            <button
              className="secondary-btn"
              onClick={() => setActiveTab("overview")}
            >
              ← Overview
            </button>
          </div>

          <div className="chat-container">
            {/* Messages */}

            <div className="chat-messages">
              {chatMessages.map((message, index) => (
                <div
                  key={index}
                  className={
                    message.role === "user"
                      ? "chat-message user-message"
                      : "chat-message assistant-message"
                  }
                >
                  <div className="message-label">
                    {message.role === "user" ? "You" : "AI Co-Founder"}
                  </div>

                  <div className="message-bubble">{message.content}</div>
                </div>
              ))}

              {chatLoading && (
                <div className="chat-message assistant-message">
                  <div className="message-label">AI Co-Founder</div>

                  <div className="message-bubble typing">Thinking...</div>
                </div>
              )}
            </div>

            {/* Input */}

            <div className="chat-input-row">
              <textarea
                value={chatQuestion}
                onChange={(e) => setChatQuestion(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    sendChatMessage();
                  }
                }}
                placeholder="Type your question..."
                rows={2}
                disabled={chatLoading}
              />

              <button
                className="primary-btn send-btn"
                onClick={sendChatMessage}
                disabled={chatLoading || !chatQuestion.trim()}
              >
                {chatLoading ? "..." : "Send"}
              </button>
            </div>
          </div>
        </section>
      )}

      {/* =========================================
          EVALUATE
      ========================================= */}

      {activeTab === "evaluate" && (
        <section className="project-card">
          <div className="tab-heading">
            <div>
              <h2>Evaluate Startup</h2>

              <p>
                Analyze your startup across the key areas that matter before
                launch.
              </p>
            </div>
          </div>

          <div className="evaluation-grid">
            <div className="evaluation-item">
              <span>⚙️</span>

              <div>
                <strong>Technical Analysis</strong>

                <p>
                  Check technical feasibility and implementation challenges.
                </p>
              </div>
            </div>

            <div className="evaluation-item">
              <span>📈</span>

              <div>
                <strong>Market Analysis</strong>

                <p>Analyze target market, positioning, and opportunity.</p>
              </div>
            </div>

            <div className="evaluation-item">
              <span>⚠️</span>

              <div>
                <strong>Risk Analysis</strong>

                <p>Identify important business and technical risks.</p>
              </div>
            </div>

            <div className="evaluation-item">
              <span>🎯</span>

              <div>
                <strong>Overall Assessment</strong>

                <p>Combine the analysis into an overall startup assessment.</p>
              </div>
            </div>

            <div className="evaluation-item">
              <span>💡</span>

              <div>
                <strong>Recommendations</strong>

                <p>Get practical actions to improve your startup.</p>
              </div>
            </div>

            <div className="evaluation-item">
              <span>📄</span>

              <div>
                <strong>Final Report</strong>

                <p>Generate a consolidated startup evaluation.</p>
              </div>
            </div>
          </div>

          {data.final_report ? (
            <div className="evaluation-completed-box">
              <div className="evaluation-completed-header">
                <div>
                  <span className="evaluation-check">✓</span>

                  <div>
                    <strong>Evaluation Completed</strong>

                    <p>This project already has evaluation results.</p>
                  </div>
                </div>
              </div>

              <div className="evaluation-completed-actions">
                <button
                  className="primary-btn"
                  onClick={() => setActiveTab("results")}
                >
                  View Results
                </button>

                <button
                  className="secondary-btn"
                  onClick={runEvaluation}
                  disabled={evaluationLoading}
                >
                  {evaluationLoading ? "Running Again..." : "↻ Run Again"}
                </button>
              </div>
            </div>
          ) : (
            <button
              className="run-evaluation-btn"
              onClick={runEvaluation}
              disabled={evaluationLoading}
            >
              {evaluationLoading
                ? "Running Evaluation..."
                : "▶ Start Evaluation"}
            </button>
          )}

          {evaluationError && (
            <div className="error-box">{evaluationError}</div>
          )}

          {evaluationMessage && (
            <div className="success-box">
              <strong>Evaluation Completed</strong>

              <p>{evaluationMessage}</p>

              {evaluationScore !== null && (
                <div className="score-display">
                  <span>Quality Score</span>

                  <strong>{evaluationScore.toFixed(2)}</strong>
                </div>
              )}

              <button
                className="primary-btn"
                onClick={() => setActiveTab("results")}
              >
                View Results
              </button>
            </div>
          )}

          <details className="architecture-details">
            <summary>How the AI analysis works</summary>

            <div className="architecture-content">
              <div className="architecture-step">
                <strong>Technical Agent</strong>

                <span>Evaluates technical feasibility.</span>
              </div>

              <div className="architecture-step">
                <strong>Marketing Agent</strong>

                <span>Evaluates market opportunity.</span>
              </div>

              <div className="architecture-step">
                <strong>Risk Assessment</strong>

                <span>Identifies important startup risks.</span>
              </div>

              <div className="architecture-step">
                <strong>Chief of Staff</strong>

                <span>Combines and reconciles the analyses.</span>
              </div>

              <div className="architecture-step">
                <strong>Self Reflection</strong>

                <span>Reviews and improves the analysis.</span>
              </div>

              <div className="architecture-step">
                <strong>Final Report</strong>

                <span>Produces the consolidated result.</span>
              </div>
            </div>
          </details>
        </section>
      )}

      {/* =========================================
          RESULTS
      ========================================= */}

      {activeTab === "results" && (
        <>
          <section className="project-card">
            <div className="results-title-row">
              <div>
                <h2>Evaluation Results</h2>

                <p>
                  AI-powered assessment for{" "}
                  <strong>{project.project_name}</strong>
                </p>
              </div>

              <div className="results-status">
                {data.final_report ? "Completed" : "Not Evaluated"}
              </div>
            </div>

            <div className="results-summary-grid">
              <div className="result-summary-card">
                <span>Overall Assessment</span>

                <strong>{data.final_report ? "Ready" : "Pending"}</strong>
              </div>

              <div className="result-summary-card">
                <span>Quality Score</span>

                <strong>
                  {evaluationScore !== null ? evaluationScore.toFixed(2) : "—"}
                </strong>
              </div>

              <div className="result-summary-card">
                <span>Status</span>

                <strong>{data.final_report ? "Completed" : "Pending"}</strong>
              </div>
            </div>
          </section>

          {/* Technical */}

          {technicalAgent && (
            <section className="project-card">
              <div className="result-section-heading">
                <div className="result-icon">⚙️</div>

                <div>
                  <h2>Technical Analysis</h2>

                  <p>
                    Technical feasibility and implementation considerations.
                  </p>
                </div>
              </div>

              {technicalAgent.analysis && (
                <p className="result-text">{technicalAgent.analysis}</p>
              )}

              {Array.isArray(technicalAgent.recommendations) &&
                technicalAgent.recommendations.length > 0 && (
                  <div className="result-subsection">
                    <h3>Technical Recommendations</h3>

                    <ul>
                      {technicalAgent.recommendations.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}
            </section>
          )}

          {/* Market */}

          {marketingAgent && (
            <section className="project-card">
              <div className="result-section-heading">
                <div className="result-icon">📈</div>

                <div>
                  <h2>Market Analysis</h2>

                  <p>
                    Market opportunity, customers, positioning, and go-to-market
                    considerations.
                  </p>
                </div>
              </div>

              {marketingAgent.analysis && (
                <p className="result-text">{marketingAgent.analysis}</p>
              )}

              {Array.isArray(marketingAgent.recommendations) &&
                marketingAgent.recommendations.length > 0 && (
                  <div className="result-subsection">
                    <h3>Market Recommendations</h3>

                    <ul>
                      {marketingAgent.recommendations.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}
            </section>
          )}

          {/* Risks */}

          <section className="project-card">
            <div className="result-section-heading">
              <div className="result-icon">⚠️</div>

              <div>
                <h2>Risk Analysis</h2>

                <p>Important risks identified during evaluation.</p>
              </div>
            </div>

            {allRisks.length > 0 ? (
              <ul className="risk-list">
                {allRisks.map((risk, index) => (
                  <li key={index}>{risk}</li>
                ))}
              </ul>
            ) : (
              <p className="muted">No major risks were returned.</p>
            )}
          </section>

          {/* Recommendations */}

          <section className="project-card">
            <div className="result-section-heading">
              <div className="result-icon">💡</div>

              <div>
                <h2>Recommendations</h2>

                <p>Practical actions recommended before moving forward.</p>
              </div>
            </div>

            {allRecommendations.length > 0 ? (
              <ol className="recommendation-list">
                {allRecommendations.map((recommendation, index) => (
                  <li key={index}>{recommendation}</li>
                ))}
              </ol>
            ) : (
              <p className="muted">No recommendations are available yet.</p>
            )}
          </section>

          {/* Final Report */}

          <section className="project-card">
            <div className="result-section-heading">
              <div className="result-icon">📄</div>

              <div>
                <h2>Final Report</h2>

                <p>Consolidated assessment from the AI co-founder team.</p>
              </div>
            </div>

            {!data.final_report ? (
              <div className="empty-state">
                <h3>No evaluation completed yet</h3>

                <p>Run the evaluation to generate the final report.</p>

                <button
                  className="primary-btn"
                  onClick={() => setActiveTab("evaluate")}
                >
                  Run Evaluation
                </button>
              </div>
            ) : (
              <div className="final-report-content">
                {data.final_report.summary && (
                  <div className="result-subsection">
                    <h3>Summary</h3>

                    <p className="result-text">{data.final_report.summary}</p>
                  </div>
                )}

                {Array.isArray(data.final_report.key_recommendations) &&
                  data.final_report.key_recommendations.length > 0 && (
                    <div className="result-subsection">
                      <h3>Key Recommendations</h3>

                      <ul>
                        {data.final_report.key_recommendations.map(
                          (item, index) => (
                            <li key={index}>{item}</li>
                          ),
                        )}
                      </ul>
                    </div>
                  )}

                {Array.isArray(data.final_report.next_steps) &&
                  data.final_report.next_steps.length > 0 && (
                    <div className="result-subsection">
                      <h3>Next Steps</h3>

                      <ul>
                        {data.final_report.next_steps.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  )}
              </div>
            )}
          </section>

          {/* Architecture */}

          <details className="architecture-details">
            <summary>How the AI reached this result</summary>

            <div className="architecture-content">
              <div className="architecture-step">
                <strong>Technical Agent</strong>

                <span>Evaluates technical feasibility.</span>
              </div>

              <div className="architecture-step">
                <strong>Marketing Agent</strong>

                <span>Evaluates market opportunity and positioning.</span>
              </div>

              <div className="architecture-step">
                <strong>Risk Assessment</strong>

                <span>Identifies important business and technical risks.</span>
              </div>

              <div className="architecture-step">
                <strong>Chief of Staff</strong>

                <span>Combines and reconciles the analyses.</span>
              </div>

              <div className="architecture-step">
                <strong>Self Reflection</strong>

                <span>Reviews and improves the analysis.</span>
              </div>

              <div className="architecture-step">
                <strong>Final Report</strong>

                <span>Produces the consolidated result.</span>
              </div>
            </div>
          </details>
        </>
      )}
    </div>
  );
}

export default Project;
