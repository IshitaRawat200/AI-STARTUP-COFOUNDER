import {
  NavLink,
  Outlet,
  useNavigate,
} from "react-router-dom";

import { useAuth } from "../context/AuthContext";

import "./AppLayout.css";

function AppLayout() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate("/login", {
      replace: true,
    });
  };

  return (
    <div className="app-layout">

      {/* Sidebar */}
      <aside className="sidebar">

        {/* Logo */}
        <div className="logo">
          🚀

          <div>
            <strong>AI Startup</strong>
            <br />
            <strong>Co-Founder</strong>
          </div>
        </div>

        {/* Navigation */}
        <nav className="sidebar-nav">

          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              isActive
                ? "menu-item active"
                : "menu-item"
            }
          >
            Dashboard
          </NavLink>

          <NavLink
            to="/new-project"
            className={({ isActive }) =>
              isActive
                ? "menu-item active"
                : "menu-item"
            }
          >
            New Project
          </NavLink>

        </nav>

        {/* Bottom */}
        <div className="sidebar-bottom">

          <div className="sidebar-user">

            <div className="sidebar-user-avatar">
              {(
                user?.name ||
                user?.username ||
                "U"
              )
                .charAt(0)
                .toUpperCase()}
            </div>

            <div className="sidebar-user-info">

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

          <button
            type="button"
            className="menu-item logout-item"
            onClick={handleLogout}
          >
            Logout
          </button>

        </div>

      </aside>

      {/* Page */}
      <main className="layout-content">
        <Outlet />
      </main>

    </div>
  );
}

export default AppLayout;