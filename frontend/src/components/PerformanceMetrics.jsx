import { Activity } from 'lucide-react'

export default function PerformanceMetrics({ metrics }) {
  if (!metrics) return null

  const total = metrics.total_time_ms || 1
  
  const stages = [
    { label: 'SQL Filter', value: metrics.sql_time_ms || 0, color: 'bg-amber-400' },
    { label: 'BM25', value: metrics.bm25_time_ms || 0, color: 'bg-cyan-400' },
    { label: 'FAISS', value: metrics.faiss_time_ms || 0, color: 'bg-violet-400' },
    { label: 'RRF', value: metrics.rrf_time_ms || 0, color: 'bg-emerald-400' },
    { label: 'LLM Generation', value: metrics.llm_time_ms || 0, color: 'bg-rose-400' },
  ]

  return (
    <div className="glass-card p-6">
      <div className="flex items-center justify-between mb-6 border-b border-slate-800 pb-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Activity className="w-5 h-5 text-cyan-400" /> Pipeline Latency
        </h3>
        <span className="text-xl font-mono font-bold text-white bg-slate-800 px-3 py-1 rounded-lg border border-slate-700">
          {(total).toFixed(0)} ms
        </span>
      </div>

      <div className="space-y-4">
        {stages.map((stage, i) => {
          const width = Math.max((stage.value / total) * 100, 1) // min 1% for visibility
          return (
            <div key={i} className="flex items-center gap-4">
              <div className="w-32 text-sm text-slate-400 truncate">{stage.label}</div>
              <div className="flex-grow h-3 bg-slate-800 rounded-full overflow-hidden">
                <div 
                  className={`h-full ${stage.color} rounded-full transition-all duration-1000 ease-out`}
                  style={{ width: `${width}%` }}
                ></div>
              </div>
              <div className="w-20 text-right text-sm font-mono text-slate-300">
                {stage.value.toFixed(1)} ms
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
