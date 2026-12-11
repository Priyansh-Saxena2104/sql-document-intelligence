import { Database, Search, Cpu, GitMerge } from 'lucide-react'

export default function RetrievalDetails({ stats }) {
  if (!stats) return null

  const items = [
    { label: 'SQL Candidates', value: stats.sql_candidates || 0, icon: Database, color: 'text-amber-400', bg: 'bg-amber-400/10' },
    { label: 'BM25 Results', value: stats.bm25_results || 0, icon: Search, color: 'text-cyan-400', bg: 'bg-cyan-400/10' },
    { label: 'FAISS Results', value: stats.faiss_results || 0, icon: Cpu, color: 'text-violet-400', bg: 'bg-violet-400/10' },
    { label: 'RRF Final', value: stats.rrf_final || 0, icon: GitMerge, color: 'text-emerald-400', bg: 'bg-emerald-400/10' },
  ]

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {items.map((item, i) => {
        const Icon = item.icon
        return (
          <div key={i} className="glass-card p-4 flex flex-col items-center justify-center text-center animate-in zoom-in duration-300" style={{ animationDelay: `${i * 100}ms` }}>
            <div className={`p-3 rounded-xl mb-3 ${item.bg}`}>
              <Icon className={`w-6 h-6 ${item.color}`} />
            </div>
            <div className="text-2xl font-bold text-white mb-1">{item.value}</div>
            <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">{item.label}</div>
          </div>
        )
      })}
    </div>
  )
}
