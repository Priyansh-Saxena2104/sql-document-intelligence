import { useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer, Cell } from 'recharts'
import { Play, Loader2, Beaker } from 'lucide-react'
import { runEvaluation } from '../services/api'
import toast from 'react-hot-toast'

export default function EvaluationDashboard() {
  const [results, setResults] = useState(null)
  const [isEvaluating, setIsEvaluating] = useState(false)

  const handleEvaluate = async () => {
    try {
      setIsEvaluating(true)
      const data = await runEvaluation()
      setResults(data)
      toast.success("Evaluation completed!")
    } catch (error) {
      console.error(error)
      toast.error("Failed to run evaluation")
    } finally {
      setIsEvaluating(false)
    }
  }

  if (isEvaluating) {
    return (
      <div className="glass-card p-12 flex flex-col items-center justify-center min-h-[400px]">
        <div className="relative mb-6">
          <div className="absolute inset-0 bg-cyan-500 blur-xl opacity-50 rounded-full animate-pulse"></div>
          <Beaker className="w-16 h-16 text-white relative animate-bounce" />
        </div>
        <h2 className="text-2xl font-bold text-white mb-2">Running Benchmark Evaluation</h2>
        <p className="text-slate-400">Testing multiple retrieval strategies against ground truth queries...</p>
        <Loader2 className="w-8 h-8 text-cyan-400 animate-spin mt-6" />
      </div>
    )
  }

  if (!results) {
    return (
      <div className="glass-card p-12 text-center">
        <Beaker className="w-16 h-16 text-slate-600 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-white mb-2">Evaluation Benchmark</h2>
        <p className="text-slate-400 mb-8 max-w-lg mx-auto">
          Run automated tests to compare pipeline configurations (e.g. BM25 only vs. FAISS vs. RRF + SQL). 
          This will process ground-truth queries and calculate Precision, Recall, MRR, NDCG, and Latency.
        </p>
        <button
          onClick={handleEvaluate}
          className="bg-gradient-to-r from-violet-600 to-cyan-500 hover:from-violet-500 hover:to-cyan-400 text-white px-8 py-3 rounded-xl font-medium transition-all shadow-lg flex items-center gap-2 mx-auto"
        >
          <Play className="w-5 h-5 fill-current" /> Start Evaluation
        </button>
      </div>
    )
  }

  // Parse configurations from backend results
  let data = []
  if (results.configurations) {
    data = Object.entries(results.configurations).map(([key, cfg]) => ({
      name: cfg.name || `Config ${key}`,
      precision: cfg.metrics?.['precision@5'] || 0,
      recall: cfg.metrics?.['recall@5'] || 0,
      mrr: cfg.metrics?.['mrr'] || 0,
      ndcg: cfg.metrics?.['ndcg@5'] || 0,
      latency: (cfg.avg_latency || 0) * 1000
    }))
  } else if (Array.isArray(results.configs)) {
    data = results.configs
  }

  const colors = {
    'BM25 Only': '#f97316',
    'FAISS Only': '#06b6d4',
    'Hybrid (No SQL)': '#8b5cf6',
    'Full System (SQL + Hybrid)': '#22c55e',
  }

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-slate-900 border border-slate-700 p-3 rounded-lg shadow-xl">
          <p className="text-white font-medium mb-2">{label}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }} className="text-sm">
              {entry.name}: {typeof entry.value === 'number' ? entry.value.toFixed(3) : entry.value}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-8 animate-in fade-in">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">Evaluation Results</h2>
        <button onClick={handleEvaluate} className="text-sm text-cyan-400 hover:text-cyan-300 flex items-center gap-1">
          <Play className="w-4 h-4" /> Re-run Test
        </button>
      </div>

      <div className="glass-card overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-slate-900/80 text-slate-300 text-sm uppercase">
              <th className="p-4 border-b border-slate-700">Configuration</th>
              <th className="p-4 border-b border-slate-700">Precision@5</th>
              <th className="p-4 border-b border-slate-700">Recall@5</th>
              <th className="p-4 border-b border-slate-700">MRR</th>
              <th className="p-4 border-b border-slate-700">NDCG@5</th>
              <th className="p-4 border-b border-slate-700">Avg Latency</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, i) => (
              <tr key={i} className="border-b border-slate-800 hover:bg-slate-800/30">
                <td className="p-4 font-medium text-white flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full" style={{ backgroundColor: colors[row.name] || '#94a3b8' }}></div>
                  {row.name}
                </td>
                <td className="p-4 text-slate-300 font-mono">{row.precision?.toFixed(3)}</td>
                <td className="p-4 text-slate-300 font-mono">{row.recall?.toFixed(3)}</td>
                <td className="p-4 text-slate-300 font-mono">{row.mrr?.toFixed(3)}</td>
                <td className="p-4 text-slate-300 font-mono">{row.ndcg?.toFixed(3)}</td>
                <td className="p-4 text-slate-300 font-mono">{row.latency?.toFixed(1)} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="glass-card p-4 h-80">
          <h3 className="text-sm font-semibold text-slate-400 mb-4 text-center">Metric Comparison</h3>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
              <XAxis dataKey="name" stroke="#64748b" tick={{fill: '#94a3b8'}} />
              <YAxis stroke="#64748b" tick={{fill: '#94a3b8'}} domain={[0, 1]} />
              <RechartsTooltip content={<CustomTooltip />} />
              <Legend />
              <Bar dataKey="precision" name="Precision" fill="#0ea5e9" radius={[4, 4, 0, 0]} />
              <Bar dataKey="recall" name="Recall" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="mrr" name="MRR" fill="#f43f5e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-card p-4 h-80">
          <h3 className="text-sm font-semibold text-slate-400 mb-4 text-center">Average Latency (ms)</h3>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
              <XAxis type="number" stroke="#64748b" tick={{fill: '#94a3b8'}} />
              <YAxis dataKey="name" type="category" stroke="#64748b" tick={{fill: '#94a3b8'}} width={100} />
              <RechartsTooltip content={<CustomTooltip />} />
              <Bar dataKey="latency" name="Latency (ms)" fill="#eab308" radius={[0, 4, 4, 0]}>
                {
                  data.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={colors[entry.name] || '#eab308'} />
                  ))
                }
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
