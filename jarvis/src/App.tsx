import "./App.css";
import "./index.css";
import LiveClock from "./LiveClock";
import DailyBriefing from "./DailyBriefing";
import { useState } from "react";
import ProductivityChart from "./ProductivityChart";



const initialTasks = [
  { id: 1, title: "Complete C programming practice", time: "10:00 AM", done: false, priority: "High" },
  { id: 2, title: "Work on JARVIS project", time: "12:00 PM", done: false, priority: "High" },
  { id: 3, title: "Review mathematics notes", time: "03:00 PM", done: true, priority: "Medium" },
  { id: 4, title: "Evening workout", time: "06:00 PM", done: false, priority: "Low" },
];

const navItems = [
  { name: "Overview", icon: "⌂" },
  { name: "AI Assistant", icon: "✧" },
  { name: "My Schedule", icon: "▦" },
  { name: "Tasks", icon: "✓" },
  { name: "Goals", icon: "◎" },
  { name: "Habits", icon: "↗" },
  { name: "Insights", icon: "◷" },
];

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [tasks, setTasks] = useState(initialTasks);
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hello! I'm JARVIS. I'm ready to help you organize your day. What would you like to accomplish?"
    }
  ]);

  const completed = tasks.filter((task) => task.done).length;
  const progress = tasks.length ? Math.round((completed / tasks.length) * 100) : 0;

  function toggleTask(id: number) {
    setTasks((previous) =>
      previous.map((task) =>
        task.id === id ? { ...task, done: !task.done } : task
      )
    );
  }

  function sendMessage() {
    if (!message.trim()) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", text: message }
    ]);

    setMessage("");

    setTimeout(() => {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: "I'm currently running in demo mode. My AI brain will be connected in our next development phase. For now, we are building my interface!"
        }
      ]);
    }, 600);
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">J</div>
          <div>
            <h2>JARVIS<span>.</span></h2>
            <small>PERSONAL AI SYSTEM</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navItems.map((item) => (
            <button
              key={item.name}
              className={`nav-item ${activePage === item.name ? "active" : ""}`}
              onClick={() => setActivePage(item.name)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.name}
              {item.name === "AI Assistant" && <span className="new-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            ALL SYSTEMS NORMAL
          </div>
          <button className="profile">
            <div className="avatar">K</div>
            <div>
              <strong>My Workspace</strong>
              <small>Personal account</small>
            </div>
            <span className="profile-more">···</span>
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <strong>{activePage}</strong>
          </div>
          <div className="topbar-right">
  <LiveClock />
  <span className="online-label">
    <span className="status-dot" /> JARVIS ONLINE
  </span>
  <div className="avatar">K</div>
</div>
        </header>

        <div className="dashboard">
          {activePage === "Overview" ? (
          <>
          <DailyBriefing />
          <ProductivityChart />
          <section className="welcome-section">
            <div>
              <p className="eyebrow">YOUR PERSONAL INTELLIGENCE SYSTEM</p>
              <h1>Good evening, <span>Commander.</span></h1>
              <p className="welcome-subtitle">
                Your day, your priorities. Let's make it count.
              </p>
            </div>
            <div className="date-display">
              <span>LOCAL DATE</span>
              <strong>{new Date().toLocaleDateString("en-US", {
                weekday: "long", month: "short", day: "numeric"
              })}</strong>
            </div>
          </section>

          <section className="stats-grid">
            <div className="stat-card">
              <div className="stat-top"><span>TOTAL TASKS</span><span>▤</span></div>
              <strong>{tasks.length.toString().padStart(2, "0")}</strong>
              <small>Tasks scheduled today</small>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span>COMPLETED</span><span>✓</span></div>
              <strong>{completed.toString().padStart(2, "0")}</strong>
              <small>Tasks completed today</small>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span>DAILY PROGRESS</span><span>◉</span></div>
              <strong>{progress}%</strong>
              <div className="mini-progress"><span style={{ width: `${progress}%` }} /></div>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span>SYSTEM STATUS</span><span>✧</span></div>
              <strong className="system-ready">Ready</strong>
              <small>Personal assistant interface</small>
            </div>
          </section>

          <section className="content-grid">
            <div className="panel assistant-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">YOUR INTELLIGENT COMPANION</p>
                  <h2>Meet your assistant</h2>
                </div>
                <span className="live-tag">● ONLINE</span>
              </div>

              <div className="orb-area">
                <div className="orb-ring ring-one" />
                <div className="orb-ring ring-two" />
                <div className="orb-core">
                  <div className="orb-inner">J</div>
                </div>
                <div className="orb-caption">J.A.R.V.I.S.</div>
                <small>READY TO ASSIST</small>
              </div>

              <div className="chat-messages">
                {messages.map((msg, index) => (
                  <div key={index} className={`chat-message ${msg.role}`}>
                    {msg.role === "assistant" && <span className="chat-avatar">J</span>}
                    <div className="message-bubble">{msg.text}</div>
                  </div>
                ))}
              </div>

              <form className="chat-input" onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}>
                <input
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Ask JARVIS anything..."
                />
                <button type="button" className="mic-button" title="Voice input coming soon">♩</button>
                <button type="submit" className="send-button">↑</button>
              </form>
              <p className="demo-note">DEMO MODE · REAL AI INTEGRATION COMING SOON</p>
            </div>

            <div className="right-column">
              <div className="panel tasks-panel">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">STAY ON TRACK</p>
                    <h2>Today's priorities</h2>
                  </div>
                  <button className="text-button" onClick={() => setActivePage("Tasks")}>View all ↗</button>
                </div>

                <div className="task-list">
                  {tasks.map((task) => (
                    <div className={`task-row ${task.done ? "task-done" : ""}`} key={task.id}>
                      <button className="task-check" onClick={() => toggleTask(task.id)}>
                        {task.done ? "✓" : ""}
                      </button>
                      <div className="task-info">
                        <strong>{task.title}</strong>
                        <small>{task.time}</small>
                      </div>
                      <span className={`priority ${task.priority.toLowerCase()}`}>
                        {task.priority}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="panel schedule-panel">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">YOUR TIMELINE</p>
                    <h2>Daily schedule</h2>
                  </div>
                  <span className="schedule-icon">▦</span>
                </div>

                <div className="timeline">
                  <div className="timeline-item">
                    <span>09:00</span>
                    <div><strong>Morning routine</strong><small>Personal time</small></div>
                  </div>
                  <div className="timeline-item">
                    <span>10:00</span>
                    <div><strong>C programming</strong><small>Study session</small></div>
                  </div>
                  <div className="timeline-item">
                    <span>12:00</span>
                    <div><strong>JARVIS development</strong><small>Personal project</small></div>
                  </div>
                  <div className="timeline-item">
                    <span>18:00</span>
                    <div><strong>Workout</strong><small>Fitness</small></div>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <footer className="footer">
            <span>J.A.R.V.I.S. PERSONAL OPERATING SYSTEM</span>
            <span>INTERFACE VERSION 0.1.0</span>
          </footer></>
) : (
<section className="panel page-content">
  <p className="eyebrow">J.A.R.V.I.S. SYSTEM</p>
  <h1>{activePage}</h1>

  {activePage === "AI Assistant" && (
    <div className="page-section">
      <h2>Your AI companion</h2>
      <p>Talk to JARVIS, organize your day and manage your priorities.</p>
      <p>AI integration is coming in our next development phase.</p>
    </div>
  )}

  {activePage === "My Schedule" && (
    <div className="page-section">
      <h2>Your daily timeline</h2>
      <p>09:00 AM – Morning routine</p>
      <p>10:00 AM – Study session</p>
      <p>12:00 PM – JARVIS development</p>
      <p>06:00 PM – Workout</p>
    </div>
  )}

  {activePage === "Tasks" && (
    <div className="page-section">
      <h2>Task management</h2>
      {tasks.map(task => (
        <div className="task-row" key={task.id}>
          <button
            className="task-check"
            onClick={() => toggleTask(task.id)}
          >
            {task.done ? "✓" : ""}
          </button>
          <div className="task-info">
            <strong>{task.title}</strong>
            <small>{task.time}</small>
          </div>
        </div>
      ))}
    </div>
  )}

  {activePage === "Goals" && (
    <div className="page-section">
      <h2>Long-term objectives</h2>
      <p>Build JARVIS into a complete AI assistant.</p>
      <p>Improve programming skills.</p>
      <p>Maintain a consistent study routine.</p>
    </div>
  )}

  {activePage === "Habits" && (
    <div className="page-section">
      <h2>Daily habits</h2>
      <p>Exercise regularly</p>
      <p>Study programming</p>
      <p>Review daily goals</p>
    </div>
  )}

  {activePage === "Insights" && (
    <div className="page-section">
      <h2>Productivity overview</h2>
      <h1>{progress}%</h1>
      <p>Today's task completion rate.</p>
    </div>
  )}

  <button
    className="text-button"
    onClick={() => setActivePage("Overview")}
  >
    ← Back to Overview
  </button>
</section>
)}

        </div>
      </main>
    </div>
  );
}

export default App;
