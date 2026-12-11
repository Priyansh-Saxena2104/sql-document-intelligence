import { useState, useEffect } from 'react'
import EvaluationDashboard from '../components/EvaluationDashboard'
import { FileBarChart2, LineChart, PieChart, Layers, ShieldCheck } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { getAnalytics } from '../services/api'
import toast from 'react-hot-toast'

export default function AnalyticsPage() {
  const [activeTab, setActiveTab] = useState('analytics')
  const [analyticsData, setAnalyticsData] = useState(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    fetchAnalytics()
  }, [])

  const fetchAnalytics = async () => {
    try {
      setIsLoading(true)
      const data = await getAnalytics()
      setAnalyticsData(data)
    } catch (error) {
      console.error(error)
      toast.error("Failed to load analytics")
    } finally {
      setIsLoading(false)
    }
  }

  const deptData = (analyticsData?.document_stats?.by_department || []).map(d => ({
    name: d.department || 'Unspecified',
    count: parseInt(d.document_count || 0)
  }))

  const typeData = (analyticsData?.document_stats?.by_type || []).map(t => ({
    name: t.document_type || 'Other',
    count: parseInt(t.doc_count || 0)
  }))

  const summary = analyticsData?.summary || {
    total_documents: deptData.reduce((acc, curr) => acc + curr.count, 0),
    total_queries: 0,
    avg_latency_ms: 0
  }

  return (
    <div className="py-8 pb-20">
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">System Analytics</h1>
          <p className="text-slate-400">Monitor retrieval performance and document statistics.</p>
        </div>
        
        <div className="glass p-1 rounded-xl flex gap-1">
          <button
            onClick={() => setActiveTab('analytics')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
              activeTab === 'analytics' ? 'bg-slate-800 text-white shadow-sm' : 'text-slate-400 hover:text-white'
            }`}
          >
            <LineChart className="w-4 h-4" /> Overview
          </button>
          <button
            onClick={() => setActiveTab('evaluation')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
              activeTab === 'evaluation' ? 'bg-slate-800 text-white shadow-sm' : 'text-slate-400 hover:text-white'
            }`}
          >
            <FileBarChart2 className="w-4 h-4" /> Evaluation Benchmark
          </button>
        </div>
      </div>

      {activeTab === 'analytics' ? (
        <div className="space-y-6 animate-in fade-in">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="glass-card p-6">
              <h3 className="text-sm font-medium text-slate-400 mb-1">Total Documents</h3>
              <div className="text-4xl font-bold text-white">{summary.total_documents}</div>
            </div>
            <div className="glass-card p-6">
              <h3 className="text-sm font-medium text-slate-400 mb-1">Total Queries</h3>
              <div className="text-4xl font-bold text-white">{summary.total_queries}</div>
            </div>
            <div className="glass-card p-6">
              <h3 className="text-sm font-medium text-slate-400 mb-1">Avg. Retrieval Latency</h3>
              <div className="text-4xl font-bold text-white">{summary.avg_latency_ms} <span className="text-lg text-slate-500">ms</span></div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="glass-card p-6 h-[380px]">
              <h3 className="text-lg font-medium text-white mb-6 flex items-center gap-2">
                <PieChart className="w-5 h-5 text-cyan-400" /> Documents by Department
              </h3>
              <ResponsiveContainer width="100%" height="80%">
                <BarChart data={deptData} margin={{ top: 0, right: 0, left: -20, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                  <XAxis dataKey="name" stroke="#64748b" tick={{fill: '#94a3b8'}} />
                  <YAxis stroke="#64748b" tick={{fill: '#94a3b8'}} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.5rem' }}
                    itemStyle={{ color: '#38bdf8' }}
                  />
                  <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="glass-card p-6 h-[380px]">
              <h3 className="text-lg font-medium text-white mb-6 flex items-center gap-2">
                <Layers className="w-5 h-5 text-cyan-400" /> Documents by Type
              </h3>
              <ResponsiveContainer width="100%" height="80%">
                <BarChart data={typeData} margin={{ top: 0, right: 0, left: -20, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                  <XAxis dataKey="name" stroke="#64748b" tick={{fill: '#94a3b8'}} />
                  <YAxis stroke="#64748b" tick={{fill: '#94a3b8'}} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.5rem' }}
                    itemStyle={{ color: '#38bdf8' }}
                  />
                  <Bar dataKey="count" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      ) : (
        <EvaluationDashboard />
      )}
    </div>
  )
}
