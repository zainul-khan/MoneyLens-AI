import React from 'react'
import {
  PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip as RechartsTooltip,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
} from 'recharts'
import { CHART_COLORS } from '../constants'

function getPieData(report) {
  if (!report?.spending_summary) return []
  return Object.entries(report.spending_summary)
    .filter(([cat]) => cat !== 'Salary/Income')
    .map(([cat, val]) => ({ name: cat, value: parseFloat(val) }))
}

export function SpendingPieChart({ report }) {
  const data = getPieData(report)

  return (
    <div className="glass-panel">
      <h3 className="chart-title">Category Breakdown</h3>
      {data.length === 0 ? (
        <p className="text-muted chart-empty">No spending categories to show yet.</p>
      ) : (
        <div className="chart-box chart-box-pie">
          <ResponsiveContainer>
            <PieChart>
              <Pie data={data} innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                {data.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                ))}
              </Pie>
              <RechartsTooltip formatter={(value) => `$${value.toLocaleString()}`} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

export function BudgetBarChart({ report }) {
  const items = report?.budget_recommendations?.items || []

  return (
    <div className="glass-panel">
      <h3 className="chart-title">Recommended Budget Caps</h3>
      {items.length === 0 ? (
        <p className="text-muted chart-empty">No budget recommendations to show yet.</p>
      ) : (
        <div className="chart-box chart-box-bar">
          <ResponsiveContainer>
            <BarChart data={items} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
              <XAxis dataKey="category" stroke="var(--text-muted)" fontSize={11} />
              <YAxis stroke="var(--text-muted)" fontSize={11} />
              <RechartsTooltip formatter={(value) => `$${value.toLocaleString()}`} />
              <Bar dataKey="current_amount" name="Current" fill="var(--color-danger)" radius={[4, 4, 0, 0]} />
              <Bar dataKey="recommended_cap" name="Recommended Limit" fill="var(--color-success)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
