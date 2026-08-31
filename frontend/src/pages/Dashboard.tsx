import { useEffect, useState } from "react";
import api from "../api/api";
import "./Dashboard.css";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
interface Project {
  project_id: number;
  project_name: string;
  description: string;
  target_market: string;
  budget: string;
  timeline: string;
  created_at: string;
}

interface ProjectsResponse {
  projects: Project[];
  count: number;
}

function Dashboard() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const { logout } = useAuth();
  const { user } = useAuth();
  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get<ProjectsResponse>("/projects");

      console.log("BACKEND PROJECT DATA:", response.data);

      setProjects(response.data.projects);
    } catch (error: any) {
      console.error("PROJECT API ERROR:", error);

      if (error.response) {
        setError(
          `Backend returned ${error.response.status}: ${
            error.response.data?.detail || "Request failed"
          }`,
        );
      } else {
        setError("Cannot connect to backend.");
      }
    } finally {
      setLoading(false);
    }
  };

  const today = new Date();

  const projectsCreatedToday = projects.filter((project) => {
    const createdDate = new Date(project.created_at);

    return (
      createdDate.getFullYear() === today.getFullYear() &&
      createdDate.getMonth() === today.getMonth() &&
      createdDate.getDate() === today.getDate()
    );
  }).length;

  const recentProject = [...projects]
    .filter((project) => project.created_at)
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )[0];
  
  return (
    <div className="dashboard-page">
      {/* Sidebar */}
      {/* <aside className="sidebar">
        <div className="logo">
          🚀
          <div>
            <strong>AI Startup</strong>
            <br />
            <strong>Co-Founder</strong>
          </div>
        </div>

        <nav className="sidebar-nav">
          <button className="menu-item active">Dashboard</button>

          <button className="menu-item">My Projects</button>

          <button
            className="menu-item"
            onClick={() => navigate("/new-project")}
          >
            New Project
          </button>

          <button className="menu-item">Chatbot</button>

          <button className="menu-item">Evaluate</button>

          <button className="menu-item">Results / Reports</button>
        </nav>

        <div className="sidebar-bottom">
          <button className="menu-item">Settings</button>

          <button
            className="menu-item logout-item"
            onClick={handleLogout}
          >
            Logout
          </button>
        </div>
      </aside> */}

      {/* Main Content */}
      <main className="main-content">
        {/* Header */}
<div className="dashboard-header">

  <div>
    <h1>Dashboard</h1>
    <p>Welcome back! 👋</p>
  </div>

  <div className="dashboard-header-right">

    <div className="user-profile">

      <div className="user-avatar">
        {(
          user?.name ||
          user?.username ||
          "U"
        )
          .charAt(0)
          .toUpperCase()}
      </div>

      <div className="user-info">

        <strong>
          {user?.name ||
            user?.username ||
            "User"}
        </strong>

        {user?.email && (
          <span>
            {user.email}
          </span>
        )}

      </div>

    </div>

  </div>

</div>
        {/* Statistics */}
        <section className="stats-grid">
          {/* Total Projects */}
          <div className="stat-card">
            <p>Total Projects</p>
            <h2>{projects.length}</h2>
          </div>

          {/* Projects Created Today */}
          <div className="stat-card">
            <p>Created Today</p>
            <h2>{projectsCreatedToday}</h2>
          </div>

          {/* Recent Project */}
          <div
            className="stat-card recent-project-card"
            onClick={() => {
              if (recentProject) {
                navigate(`/projects/${recentProject.project_id}`);
              }
            }}
          >
            <p>Recent Project</p>

            {recentProject ? (
              <>
                <h3>{recentProject.project_name}</h3>
                <span>
                  {new Date(recentProject.created_at).toLocaleDateString()}
                </span>
              </>
            ) : (
              <h3>—</h3>
            )}
          </div>
        </section>
        {/* Recent Projects */}
        <section className="projects-section">
          <div className="section-header">
            <h2>Recent Projects</h2>

            <button className="view-all">View All</button>
          </div>

          {/* Loading */}
          {loading && <p>Loading projects...</p>}

          {/* Error */}
          {error && (
            <div>
              <p style={{ color: "red" }}>{error}</p>

              <button onClick={loadProjects}>Retry</button>
            </div>
          )}

          {/* Empty */}
          {!loading && !error && projects.length === 0 && (
            <p>No projects found.</p>
          )}

          {/* Projects table */}
          {!loading && !error && projects.length > 0 && (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Project Name</th>
                    <th>Description</th>
                    <th>Target Market</th>
                    <th>Budget</th>
                    <th>Timeline</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {projects.map((project) => (
                    <tr key={project.project_id}>
                      <td>
                        <span className="project-name">
                          {project.project_name || "—"}
                        </span>
                      </td>

                      <td>{project.description || "—"}</td>

                      <td>{project.target_market || "—"}</td>

                      <td>{project.budget || "—"}</td>

                      <td>{project.timeline || "—"}</td>

                      <td>
                        <button
                          className="icon-btn"
                          title="Open Project"
                          onClick={() =>
                            navigate(`/projects/${project.project_id}`)
                          }
                        >
                          📊
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default Dashboard;
