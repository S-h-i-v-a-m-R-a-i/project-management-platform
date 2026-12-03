import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

const TASKS_PER_PAGE = 10;

export default function ProjectDetailsPage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [project, setProject] = useState(null);
  const [members, setMembers] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [taskPage, setTaskPage] = useState(1);
  const [taskPagination, setTaskPagination] = useState({ total: 0, total_pages: 1 });
  const [memberEmail, setMemberEmail] = useState("");
  const [error, setError] = useState("");
  const [editingProject, setEditingProject] = useState(false);
  const [projectForm, setProjectForm] = useState({ name: "", description: "" });
  const [taskForm, setTaskForm] = useState({ title: "", description: "", assignee_id: "", priority: "Medium", due_date: "" });
  const [editingTaskId, setEditingTaskId] = useState(null);
  const [taskEditForm, setTaskEditForm] = useState({ title: "", description: "", assignee_id: "", priority: "Medium", due_date: "" });

  async function load() {
    setError("");
    try {
      const taskParams = { project_id: Number(projectId), page: taskPage, limit: TASKS_PER_PAGE };
      if (search.trim()) taskParams.search = search.trim();
      if (status) taskParams.status = status;
      if (priority) taskParams.priority = priority;
      const [projectRes, memberRes, taskRes] = await Promise.all([
        api.get(`/projects/${projectId}`),
        api.get(`/projects/${projectId}/members`),
        api.get("/tasks", { params: taskParams }),
      ]);
      setProject(projectRes.data.data);
      setMembers(memberRes.data.data);
      setTasks(taskRes.data.data.tasks);
      setTaskPagination({ total: taskRes.data.data.total, total_pages: taskRes.data.data.total_pages });
    } catch (err) {
      setError(err.response?.data?.message || "Unable to load project");
    }
  }

  useEffect(() => { load(); }, [projectId, taskPage, search, status, priority]);

  async function addMember(event) {
    event.preventDefault();
    try {
      await api.post(`/projects/${projectId}/members`, { email: memberEmail });
      setMemberEmail("");
      load();
    } catch (err) { setError(err.response?.data?.message || "Unable to add member"); }
  }

  async function removeMember(memberId) {
    try {
      await api.delete(`/projects/${projectId}/members/${memberId}`);
      load();
    } catch (err) { setError(err.response?.data?.message || "Unable to remove member"); }
  }

  async function createTask(event) {
    event.preventDefault();
    try {
      await api.post(`/projects/${projectId}/tasks`, {
        ...taskForm,
        assignee_id: taskForm.assignee_id ? Number(taskForm.assignee_id) : null,
        due_date: taskForm.due_date || null,
      });
      setTaskForm({ title: "", description: "", assignee_id: "", priority: "Medium", due_date: "" });
      load();
    } catch (err) { setError(err.response?.data?.message || "Unable to create task"); }
  }

  function startTaskEdit(task) {
    const dueDate = task.due_date ? new Date(task.due_date) : null;
    const localDueDate = dueDate
      ? new Date(dueDate.getTime() - dueDate.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
      : "";
    setTaskEditForm({
      title: task.title,
      description: task.description || "",
      assignee_id: task.assignee ? String(task.assignee.id) : "",
      priority: task.priority,
      due_date: localDueDate,
    });
    setEditingTaskId(task.id);
  }

  async function updateTask(event) {
    event.preventDefault();
    setError("");
    try {
      await api.patch(`/tasks/${editingTaskId}`, {
        ...taskEditForm,
        assignee_id: taskEditForm.assignee_id ? Number(taskEditForm.assignee_id) : null,
        due_date: taskEditForm.due_date || null,
      });
      setEditingTaskId(null);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || "Unable to update task");
    }
  }

  async function updateStatus(taskId, nextStatus) {
    try {
      await api.patch(`/tasks/${taskId}`, { status: nextStatus });
      load();
    } catch (err) { setError(err.response?.data?.message || "Unable to update task"); }
  }

  async function deleteTask(taskId) {
    try {
      await api.delete(`/tasks/${taskId}`);
      load();
    } catch (err) { setError(err.response?.data?.message || "Unable to delete task"); }
  }

  async function deleteProject() {
    if (!confirm("Delete this project?")) return;
    try {
      await api.delete(`/projects/${projectId}`);
      navigate("/projects");
    } catch (err) { setError(err.response?.data?.message || "Unable to delete project"); }
  }

  function startProjectEdit() {
    setProjectForm({ name: project.name, description: project.description || "" });
    setEditingProject(true);
  }

  async function updateProject(event) {
    event.preventDefault();
    setError("");
    try {
      await api.put(`/projects/${projectId}`, projectForm);
      setEditingProject(false);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || "Unable to update project");
    }
  }

  if (!project) return error ? <div className="alert">{error}</div> : <div className="loading">Loading project...</div>;
  const isOwner = project.owner.id === user?.id;

  return (
    <>
      <div className="page-heading">
        <div>
          {editingProject ? (
            <form className="inline-form" onSubmit={updateProject}>
              <input
                required
                maxLength={150}
                placeholder="Project name"
                value={projectForm.name}
                onChange={(event) => setProjectForm({ ...projectForm, name: event.target.value })}
              />
              <input
                maxLength={5000}
                placeholder="Description"
                value={projectForm.description}
                onChange={(event) => setProjectForm({ ...projectForm, description: event.target.value })}
              />
              <button type="submit">Save changes</button>
              <button type="button" onClick={() => setEditingProject(false)}>Cancel</button>
            </form>
          ) : (
            <>
              <h1>{project.name}</h1>
              <p>{project.description}</p>
              {isOwner && <button type="button" onClick={startProjectEdit}>Edit project</button>}
            </>
          )}
        </div>
        {isOwner && !editingProject && <button className="danger" onClick={deleteProject}>Delete project</button>}
      </div>
      {error && <div className="alert">{error}</div>}
      <div className="detail-grid">
        <section>
          <h2>Members</h2>
          {isOwner && <form className="inline-form" onSubmit={addMember}><input type="email" required placeholder="Member email" value={memberEmail} onChange={(e) => setMemberEmail(e.target.value)} /><button>Add</button></form>}
          {members.map((member) => <div className="list-item" key={member.id}><span>{member.user.name}<small>{member.user.email}</small></span>{isOwner && member.user.id !== project.owner.id && <button className="text-danger" onClick={() => removeMember(member.user.id)}>Remove</button>}</div>)}
        </section>
        <section>
          <h2>Create task</h2>
          <form className="task-form" onSubmit={createTask}>
            <input required placeholder="Title" value={taskForm.title} onChange={(e) => setTaskForm({ ...taskForm, title: e.target.value })} />
            <textarea placeholder="Description" value={taskForm.description} onChange={(e) => setTaskForm({ ...taskForm, description: e.target.value })} />
            <select value={taskForm.assignee_id} onChange={(e) => setTaskForm({ ...taskForm, assignee_id: e.target.value })}><option value="">Unassigned</option>{members.map((member) => <option key={member.id} value={member.user.id}>{member.user.name}</option>)}</select>
            <select value={taskForm.priority} onChange={(e) => setTaskForm({ ...taskForm, priority: e.target.value })}><option>Low</option><option>Medium</option><option>High</option></select>
            <input type="datetime-local" value={taskForm.due_date} onChange={(e) => setTaskForm({ ...taskForm, due_date: e.target.value })} />
            <button>Create task</button>
          </form>
        </section>
      </div>
      <section className="task-section">
        <h2>Tasks</h2>
        <div className="filters">
          <input placeholder="Search tasks" value={search} onChange={(e) => { setSearch(e.target.value); setTaskPage(1); }} />
          <select value={status} onChange={(e) => { setStatus(e.target.value); setTaskPage(1); }}><option value="">All statuses</option><option>Todo</option><option>In Progress</option><option>Completed</option></select>
          <select value={priority} onChange={(e) => { setPriority(e.target.value); setTaskPage(1); }}><option value="">All priorities</option><option>Low</option><option>Medium</option><option>High</option></select>
        </div>
        {tasks.length ? <div className="task-list">{tasks.map((task) => {
          const canUpdateTask = task.creator.id === user?.id || task.assignee?.id === user?.id;
          return <article className="task-card" key={task.id}>
            {editingTaskId === task.id ? (
              <form className="task-form task-edit-form" onSubmit={updateTask}>
                <input required maxLength={200} placeholder="Title" value={taskEditForm.title} onChange={(event) => setTaskEditForm({ ...taskEditForm, title: event.target.value })} />
                <textarea maxLength={5000} placeholder="Description" value={taskEditForm.description} onChange={(event) => setTaskEditForm({ ...taskEditForm, description: event.target.value })} />
                <select value={taskEditForm.assignee_id} onChange={(event) => setTaskEditForm({ ...taskEditForm, assignee_id: event.target.value })}>
                  <option value="">Unassigned</option>
                  {members.map((member) => <option key={member.id} value={member.user.id}>{member.user.name}</option>)}
                </select>
                <select value={taskEditForm.priority} onChange={(event) => setTaskEditForm({ ...taskEditForm, priority: event.target.value })}>
                  <option>Low</option><option>Medium</option><option>High</option>
                </select>
                <input type="datetime-local" value={taskEditForm.due_date} onChange={(event) => setTaskEditForm({ ...taskEditForm, due_date: event.target.value })} />
                <div className="task-actions">
                  <button type="submit">Save changes</button>
                  <button type="button" onClick={() => setEditingTaskId(null)}>Cancel</button>
                </div>
              </form>
            ) : (
              <>
                <div>
                  <h3><Link to={`/tasks/${task.id}`}>{task.title}</Link></h3>
                  <p>{task.description || "No description"}</p>
                  <small>{task.priority} · {task.assignee?.name || "Unassigned"}</small>
                </div>
                <div className="task-actions">
                  {canUpdateTask ? (
                    <select value={task.status} onChange={(event) => updateStatus(task.id, event.target.value)}><option>Todo</option><option>In Progress</option><option>Completed</option></select>
                  ) : <span>{task.status}</span>}
                  {canUpdateTask && <button type="button" onClick={() => startTaskEdit(task)}>Edit</button>}
                  {isOwner && task.status === "Todo" && <button className="text-danger" onClick={() => deleteTask(task.id)}>Delete</button>}
                </div>
              </>
            )}
          </article>;
        })}</div> : <div className="empty-state">No matching tasks.</div>}
        <div className="pagination">
          <span>{taskPagination.total} tasks · Page {taskPage} of {Math.max(taskPagination.total_pages, 1)}</span>
          <button type="button" disabled={taskPage <= 1} onClick={() => setTaskPage((page) => page - 1)}>Previous</button>
          <button type="button" disabled={taskPagination.total_pages === 0 || taskPage >= taskPagination.total_pages} onClick={() => setTaskPage((page) => page + 1)}>Next</button>
        </div>
      </section>
    </>
  );
}
