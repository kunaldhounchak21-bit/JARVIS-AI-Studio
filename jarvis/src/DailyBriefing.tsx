
import { Sparkles, Target, Clock, Zap } from "lucide-react";

export default function DailyBriefing() {
  const hour = new Date().getHours();

  const greeting =
    hour < 12
      ? "Good morning"
      : hour < 17
      ? "Good afternoon"
      : "Good evening";

  const date = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  const cards = [
    {
      icon: Target,
      title: "Today's Mission",
      description: "Focus on your most important goals.",
      color: "#55caff",
    },
    {
      icon: Clock,
      title: "Time Management",
      description: "Organize your day one task at a time.",
      color: "#a78bfa",
    },
    {
      icon: Zap,
      title: "Priority",
      description: "Complete your highest-priority task first.",
      color: "#55dca4",
    },
  ];

  return (
    <section
      style={{
        width: "100%",
        boxSizing: "border-box",
        background:
          "linear-gradient(135deg, #10243a 0%, #0b1421 70%, #101c2d 100%)",
        border: "1px solid #24415c",
        borderRadius: "18px",
        padding: "28px",
        marginBottom: "24px",
        color: "#eaf5ff",
        overflow: "hidden",
      }}
    >
      {/* HEADER */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-start",
          flexWrap: "wrap",
          gap: "20px",
        }}
      >
        <div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "9px",
              color: "#62d5ff",
              fontSize: "11px",
              fontWeight: 700,
              letterSpacing: "1.6px",
            }}
          >
            <Sparkles size={16} />
            JARVIS DAILY INTELLIGENCE
          </div>

          <h1
            style={{
              fontSize: "clamp(25px, 3vw, 36px)",
              margin: "18px 0 8px",
              fontWeight: 700,
              color: "#eef7ff",
            }}
          >
            {greeting}, Kunal.
          </h1>

          <p
            style={{
              color: "#91a9c0",
              fontSize: "14px",
              margin: 0,
            }}
          >
            {date}
          </p>
        </div>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "9px",
            color: "#55dca4",
            fontSize: "11px",
            fontWeight: 700,
            letterSpacing: "1px",
            padding: "10px 14px",
            background: "rgba(85,220,164,0.08)",
            border: "1px solid rgba(85,220,164,0.2)",
            borderRadius: "30px",
          }}
        >
          <span
            style={{
              width: "7px",
              height: "7px",
              borderRadius: "50%",
              background: "#55dca4",
              boxShadow: "0 0 10px #55dca4",
            }}
          />
          SYSTEM READY
        </div>
      </div>

      {/* BRIEFING CARDS */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
          gap: "16px",
          marginTop: "30px",
          width: "100%",
        }}
        className="jarvis-briefing-grid"
      >
        {cards.map((card, index) => {
          const Icon = card.icon;

          return (
            <div
              key={index}
              style={{
                background: "rgba(21,43,65,0.8)",
                border: "1px solid #25445f",
                borderRadius: "14px",
                padding: "22px",
                minWidth: 0,
                boxSizing: "border-box",
                transition: "transform 0.2s, border-color 0.2s",
              }}
            >
              <div
                style={{
                  width: "42px",
                  height: "42px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  background: `${card.color}18`,
                  borderRadius: "11px",
                  color: card.color,
                }}
              >
                <Icon size={22} />
              </div>

              <h3
                style={{
                  color: "#eaf5ff",
                  fontSize: "15px",
                  margin: "18px 0 9px",
                }}
              >
                {card.title}
              </h3>

              <p
                style={{
                  color: "#9bb0c4",
                  fontSize: "13px",
                  lineHeight: 1.7,
                  margin: 0,
                }}
              >
                {card.description}
              </p>
            </div>
          );
        })}
      </div>

      {/* FOOTER */}
      <div
        style={{
          marginTop: "23px",
          paddingTop: "17px",
          borderTop: "1px solid #233b52",
          display: "flex",
          alignItems: "center",
          gap: "9px",
          color: "#62d5ff",
          fontSize: "12px",
        }}
      >
        <Sparkles size={14} />
        Your personal operating system is ready.
      </div>

      {/* RESPONSIVE LAYOUT */}
      <style>{`
        @media (max-width: 850px) {
          .jarvis-briefing-grid {
            grid-template-columns: 1fr !important;
          }
        }
      `}</style>
    </section>
  );
}

