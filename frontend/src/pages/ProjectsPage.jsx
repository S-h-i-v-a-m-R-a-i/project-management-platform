import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

export default function ProjectsPage() {
  const [projects, setProjects] = useState([]);
  const [form, setForm] = useState({ name: "", description: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const { data } = await api.get("/projects");
      setProjects(data.data);
    } catch (err) {
      setError(err.response?.data?.message || "Unable to load projects");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function createProject(event) {
    event.preventEvent?.();
    event.preventDefault();
    setError("");
    try {
      await api.post("/projects", form);
      setForm({ name: "", description: "" });
      load();
    } catch (err) {
      setError(err.response?.data?.message || "Unable to create project");
    }
  }

  return (
    <>
      <div className="page-heading"><h1>Projects</h1></div>
      {error && <div className="alert">{error}</div>}
      <form className="inline-form" onSubmit={createProject}>
        <input required placeholder="Project name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <input placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        <button>Create project</button>
      </form>
      {loading ? <div className="loading">Loading projects...</div> : projects.length ? (
        <div className="project-grid">{projects.map((project) => (
          <Link className="project-card" to={`/projects/${project.id}`} key={project.id}>
            <h3>{project.name}</h3>
            <p>{project.description || "No description"}</p>
            <div className="project-meta">
              <span>Owner: {project.owner?.name || "Unknown"}</span>
              <span>Created: {new Date(project.created_at).toLocaleDateString()}</span>
            </div>
            <footer><span>{project.member_count} members</span><span>{project.task_count} tasks</span></footer>
          </Link>
        ))}</div>
      ) : <div className="empty-state">No projects yet. Create your first project above.</div>}
    </>
  );
}
