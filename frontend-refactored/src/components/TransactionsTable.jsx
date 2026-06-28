import React from 'react'

export default function TransactionsTable({ transactions }) {
  return (
    <div className="glass-panel tx-panel">
      <h3 className="chart-title">Sanitized Transactions</h3>
      {transactions.length === 0 ? (
        <p className="text-muted chart-empty">No transactions found in this statement.</p>
      ) : (
        <div className="tx-table-container">
          <table className="tx-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Amount</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((tx) => {
                const amount = Number(tx.amount) || 0
                return (
                  <tr key={tx.id}>
                    <td className="tx-date">{tx.date}</td>
                    <td className="tx-desc">{tx.description}</td>
                    <td>
                      <span className="tx-category">{tx.category}</span>
                    </td>
                    <td className={`tx-amount ${tx.transaction_type === 'credit' ? 'badge-credit' : 'badge-debit'}`}>
                      {tx.transaction_type === 'credit' ? '+' : '-'}${amount.toFixed(2)}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
