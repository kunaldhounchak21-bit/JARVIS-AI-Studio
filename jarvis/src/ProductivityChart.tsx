
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { TrendingUp, Activity } from "lucide-react";

const weeklyData = [
  { day: "Mon", tasks: 5 },
  { day: "Tue", tasks: 8 },
  { day: "Wed", tasks: 4 },
  { day: "Thu", tasks: 7 },
  { day: "Fri", tasks: 6 },
  { day: "Sat", tasks: 9 },
  { day: "Sun", tasks: 3 },
];

export default function ProductivityChart() {
  const total = weeklyData.reduce(
    (sum, item) => sum + item.tasks, 0
  );

  const average = (total / weeklyData.length).toFixed(1);

  return (
    <section className="analytics-panel">
      <div className="analytics-header">
        <div>
          <span className="analytics-label">
            <Activity size={15} /> PERFORMANCE ANALYTICS
          </span>
          <h2>Weekly Productivity</h2>
          <p>Your activity over the last seven days</p>
        </div>

        <div className="analytics-icon">
          <TrendingUp size={22} />
        </div>
      </div>

      <div className="analytics-stats">
        <div>
          <span>Total completed</span>
          <strong>{total}</strong>
        </div>

        <div>
          <span>Daily average</span>
          <strong>{average}</strong>
        </div>

        <div>
          <span>Tracking period</span>
          <strong>7 days</strong>
        </div>
      </div>

      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={weeklyData}>
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="#203449"
              vertical={false}
            />

            <XAxis
              dataKey="day"
              stroke="#8299ad"
              tickLine={false}
              axisLine={false}
            />

            <YAxis
              stroke="#8299ad"
              tickLine={false}
              axisLine={false}
              allowDecimals={false}
            />

            <Tooltip
              contentStyle={{
                background: "#10243a",
                border: "1px solid #31516e",
                borderRadius: "10px",
                color: "#ffffff",
              }}
              formatter={(value) => [value, "Tasks completed"]}
            />

            <Bar
              dataKey="tasks"
              fill="#55caff"
              radius={[6, 6, 0, 0]}
              maxBarSize={42}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
