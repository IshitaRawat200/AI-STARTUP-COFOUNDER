import { useState } from "react";
import api from "../api/api";
import "./NewProject.css";
import { useNavigate } from "react-router-dom";

interface ProjectCreateResponse {
  project_id: number;
  project?: {
    project_name: string;
    description: string;
    target_market: string;
    budget: string;
    timeline: string;
  };
  message?: string;
}

function NewProject() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    project_name: "",
    description: "",
    target_market: "",
    budget: "",
    timeline: "",
  });

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleChange = (
    e: React.ChangeEvent<
      HTMLInputElement | HTMLTextAreaElement
    >
  ) => {
    setForm((previous) => ({
      ...previous,
      [e.target.name]: e.target.value,
    }));
  };

  const handleSubmit = async (
    e: React.FormEvent<HTMLFormElement>
  ) => {
    e.preventDefault();

    setLoading(true);
    setMessage("");
    setError("");

    try {
      const response =
        await api.post<ProjectCreateResponse>(
          "/projects",
          form
        );

      console.log(
        "PROJECT CREATED:",
        response.data
      );

      setMessage(
        "Project created successfully."
      );

      // Open the newly created project
      // after a short moment so the user sees success.
      setTimeout(() => {
        if (response.data.project_id) {
          navigate(
            `/projects/${response.data.project_id}`
          );
        } else {
          navigate("/");
        }
      }, 500);

    } catch (err: any) {
      console.error(
        "CREATE PROJECT ERROR:",
        err
      );

      if (err.response) {
        setError(
          `Backend returned ${err.response.status}: ${
            err.response.data?.detail ||
            "Request failed"
          }`
        );
      } else {
        setError(
          "Cannot connect to backend."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">

      {/* Back Button */}
      <button
        className="back-btn"
        type="button"
        onClick={() => navigate("/")}
      >
        ← Back to Dashboard
      </button>

      {/* Page Header */}
      <div className="page-header">

        <h1>
          Create New Project
        </h1>

        <p>
          Add details about your startup idea.
        </p>

      </div>

      {/* Form */}
      <div className="form-card">

        <form onSubmit={handleSubmit}>

          {/* Project Name */}
          <div className="form-group">

            <label htmlFor="project_name">
              Project Name *
            </label>

            <input
              id="project_name"
              type="text"
              name="project_name"
              value={form.project_name}
              onChange={handleChange}
              placeholder="e.g. FinSmart AI"
              required
            />

          </div>

          {/* Description */}
          <div className="form-group">

            <label htmlFor="description">
              Description *
            </label>

            <textarea
              id="description"
              name="description"
              value={form.description}
              onChange={handleChange}
              placeholder="Describe your startup idea..."
              rows={5}
              required
            />

          </div>

          {/* Target Market */}
          <div className="form-group">

            <label htmlFor="target_market">
              Target Market *
            </label>

            <input
              id="target_market"
              type="text"
              name="target_market"
              value={form.target_market}
              onChange={handleChange}
              placeholder="Who is your target audience?"
              required
            />

          </div>

          {/* Budget */}
          <div className="form-group">

            <label htmlFor="budget">
              Budget *
            </label>

            <input
              id="budget"
              type="text"
              name="budget"
              value={form.budget}
              onChange={handleChange}
              placeholder="e.g. ₹5 lakh"
              required
            />

          </div>

          {/* Timeline */}
          <div className="form-group">

            <label htmlFor="timeline">
              Timeline *
            </label>

            <input
              id="timeline"
              type="text"
              name="timeline"
              value={form.timeline}
              onChange={handleChange}
              placeholder="e.g. 3 months"
              required
            />

          </div>

          {/* Success */}
          {message && (
            <p className="success-message">
              {message}
            </p>
          )}

          {/* Error */}
          {error && (
            <p className="error-message">
              {error}
            </p>
          )}

          {/* Buttons */}
          <div className="form-actions">

            <button
              type="button"
              className="cancel-btn"
              onClick={() => navigate("/")}
              disabled={loading}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="create-btn"
              disabled={loading}
            >
              {loading
                ? "Creating..."
                : "Create Project"}
            </button>

          </div>

        </form>

      </div>

    </div>
  );
}

export default NewProject;