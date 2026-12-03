import { Link, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
  const { user, logout } = useAuth();
  const location = useLocation();
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h2>ARTH PM</h2>
        <nav>
          <Link className={location.pathname === "/" ? "active" : ""} to="/">Dashboard</Link>
          <Link className={location.pathname.startsWith("/projects") ? "active" : ""} to="/projects">Projects</Link>
        </nav>
        <button className="logout" onClick={logout}>Logout</button>
      </aside>
      <main>
        <header className="topbar"><span>{user?.name}</span></header>
        <section className="content"><Outlet /></section>
      </main>
    </div>
  );
}
