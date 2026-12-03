import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.get("/dashboard/stats"), api.get("/projects"), api.get("/tasks", { params: { limit: 5 } })])
      .then(([statsRes, projectsRes, tasksRes]) => {
        setStats(statsRes.data.data);
        setProjects(projectsRes.data.data);
        setTasks(tasksRes.data.data.tasks);
      })
      .catch((err) => setError(err.response?.data?.message || "Unable to load dashboard"));
  }, []);

  if (error) return <div className="alert">{error}</div>;
  if (!stats) return <div className="loading">Loading dashboard...</div>;

  const cards = [
    ["Total Projects", stats.total_projects],
    ["Active Projects", stats.active_projects],
    ["Total Tasks", stats.total_tasks],
    ["Completed Tasks", stats.completed_tasks],
    ["Pending Tasks", stats.pending_tasks],
  ];
  return (
    <>
      <h1>Dashboard</h1>
      <div className="stats-grid">{cards.map(([label, value]) => <div className="stat-card" key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>
      <div className="dashboard-grid">
        <section><h2>Recent Projects</h2>{projects.length ? projects.slice(0, 5).map((project) => <Link className="list-item" to={`/projects/${project.id}`} key={project.id}><span>{project.name}</span><small>{project.task_count} tasks</small></Link>) : <p className="empty">No projects yet</p>}</section>
        <section><h2>Recent Tasks</h2>{tasks.length ? tasks.map((task) => <div className="list-item" key={task.id}><span>{task.title}</span><small>{task.status}</small></div>) : <p className="empty">No tasks yet</p>}</section>
      </div>
    </>
  );
}
