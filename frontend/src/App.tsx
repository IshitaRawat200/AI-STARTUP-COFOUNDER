import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";

import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./components/AppLayout";

import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";

import Dashboard from "./pages/Dashboard";
import NewProject from "./pages/NewProject";
import Project from "./pages/Project";

function App() {
  return (
    <AuthProvider>

      <BrowserRouter>

        <Routes>

          {/* ================================
              Public
          ================================= */}

          <Route
            path="/login"
            element={<Login />}
          />

          <Route
            path="/register"
            element={<Register />}
          />

          {/* ================================
              Protected
          ================================= */}

          <Route element={<ProtectedRoute />}>

            {/* Shared Sidebar Layout */}
            <Route element={<AppLayout />}>

              <Route
                path="/"
                element={<Dashboard />}
              />

              <Route
                path="/new-project"
                element={<NewProject />}
              />

              <Route
                path="/projects/:projectId"
                element={<Project />}
              />

            </Route>

          </Route>

        </Routes>

      </BrowserRouter>

    </AuthProvider>
  );
}

export default App;