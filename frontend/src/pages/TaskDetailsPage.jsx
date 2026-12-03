import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function toLocalDateTime(value) {
  if (!value) return "";
  const date = new Date(value);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

function displayDate(value) {
  return value ? new Date(value).toLocaleString() : "Not set";
}

export default function TaskDetailsPage() {
  const { taskId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [task, setTask] = useState(null);
  const [project, setProject] = useState(null);
  const [members, setMembers] = useState([]);
  const [form, setForm] = useState({ title: "", description: "", assignee_id: "", priority: "Medium", due_date: "" });
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const taskResponse = await api.get(`/tasks/${taskId}`);
      const currentTask = taskResponse.data.data;
      const [projectResponse, membersResponse] = await Promise.all([
        api.get(`/projects/${currentTask.project_id}`),
        api.get(`/projects/${currentTask.project_id}/members`),
      ]);
      setTask(currentTask);
      setProject(projectResponse.data.data);
      setMembers(membersResponse.data.data);
      setForm({
        title: currentTask.title,
        description: currentTask.description || "",
        assignee_id: currentTask.assignee ? String(currentTask.assignee.id) : "",
        priority: currentTask.priority,
        due_date: toLocalDateTime(currentTask.due_date),
      });
    } catch (err) {
      setError(err.response?.data?.message || "Unable to load task");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, [taskId]);

  async function saveTask(event) {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      const response = await api.patch(`/tasks/${taskId}`, {
        ...form,
        assignee_id: form.assignee_id ? Number(form.assignee_id) : null,
        due_date: form.due_date ? new Date(form.due_date).toISOString() : null,
      });
      setTask(response.data.data);
      setEditing(false);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || "Unable to update task");
    } finally {
      setSaving(false);
    }
  }

  async function updateStatus(status) {
    setError("");
    try {
      const response = await api.patch(`/tasks/${taskId}`, { status });
      setTask(response.data.data);
    } catch (err) {
      setError(err.response?.data?.message || "Unable to update task status");
    }
  }

  async function deleteTask() {
    if (!window.confirm("Delete this task?")) return;
    setError("");
    try {
      await api.delete(`/tasks/${taskId}`);
      navigate(`/projects/${task.project_id}`);
    } catch (err) {
      setError(err.response?.data?.message || "Unable to delete task");
    }
  }

  if (loading) return <div className="loading">Loading task...</div>;
  if (!task || !project) return <div className="alert">{error || "Task not found"}</div>;

  const canUpdate = task.creator.id === user?.id || task.assignee?.id === user?.id;
  const canDelete = project.owner.id === user?.id && task.status === "Todo";

  return (
    <>
      <div className="page-heading">
        <div>
          <Link to={`/projects/${task.project_id}`}>Back to {project.name}</Link>
          <h1>{task.title}</h1>
        </div>
        <div className="task-detail-actions">
          {canUpdate && !editing && <button type="button" onClick={() => setEditing(true)}>Edit task</button>}
          {canDelete && <button type="button" className="danger" onClick={deleteTask}>Delete task</button>}
        </div>
      </div>
      {error && <div className="alert">{error}</div>}
      {editing ? (
        <section className="task-section">
          <h2>Edit task</h2>
          <form className="task-form" onSubmit={saveTask}>
            <label>Title<input required maxLength={200} value={form.title} onChange={(event) => setForm({ ...form, title: event.target.value })} /></label>
            <label>Description<textarea maxLength={5000} value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} /></label>
            <label>Assignee
              <select value={form.assignee_id} onChange={(event) => setForm({ ...form, assignee_id: event.target.value })}>
                <option value="">Unassigned</option>
                {members.map((member) => <option key={member.id} value={member.user.id}>{member.user.name}</option>)}
              </select>
            </label>
            <label>Priority
              <select value={form.priority} onChange={(event) => setForm({ ...form, priority: event.target.value })}>
                <option>Low</option><option>Medium</option><option>High</option>
              </select>
            </label>
            <label>Due date<input type="datetime-local" value={form.due_date} onChange={(event) => setForm({ ...form, due_date: event.target.value })} /></label>
            <div className="task-detail-actions">
              <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save changes"}</button>
              <button type="button" onClick={() => setEditing(false)}>Cancel</button>
            </div>
          </form>
        </section>
      ) : (
        <section className="task-section">
          <p>{task.description || "No description"}</p>
          <dl className="task-detail-grid">
            <div><dt>Creator</dt><dd>{task.creator.name} ({task.creator.email})</dd></div>
            <div><dt>Assignee</dt><dd>{task.assignee ? `${task.assignee.name} (${task.assignee.email})` : "Unassigned"}</dd></div>
            <div><dt>Priority</dt><dd>{task.priority}</dd></div>
            <div>
              <dt>Status</dt>
              <dd>{canUpdate ? (
                <select aria-label="Task status" value={task.status} onChange={(event) => updateStatus(event.target.value)}>
                  <option>Todo</option><option>In Progress</option><option>Completed</option>
                </select>
              ) : task.status}</dd>
            </div>
            <div><dt>Due date</dt><dd>{displayDate(task.due_date)}</dd></div>
            <div><dt>Created</dt><dd>{displayDate(task.created_at)}</dd></div>
            <div><dt>Updated</dt><dd>{displayDate(task.updated_at)}</dd></div>
          </dl>
        </section>
      )}
    </>
  );
}
