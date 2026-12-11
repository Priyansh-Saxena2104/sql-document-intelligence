import { useState } from 'react'
import { Terminal, ChevronDown, ChevronRight, Bug, List, FileCode, CheckCircle2 } from 'lucide-react'

const Section = ({ title, icon: Icon, defaultOpen = false, children }) => {
  const [isOpen, setIsOpen] = useState(defaultOpen)
  
  return (
    <div className="border-l-2 border-slate-700 ml-4 relative pl-6 pb-6">
      <div className="absolute -left-[17px] top-0 bg-slate-900 border-2 border-slate-700 w-8 h-8 rounded-full flex items-center justify-center">
        <Icon className="w-4 h-4 text-cyan-400" />
      </div>
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 text-lg font-medium text-white hover:text-cyan-400 transition-colors w-full text-left"
      >
        {title}
        {isOpen ? <ChevronDown className="w-4 h-4 text-slate-500" /> : <ChevronRight className="w-4 h-4 text-slate-500" />}
      </button>
      
      {isOpen && (
        <div className="mt-4 animate-in fade-in slide-in-from-top-2">
          {children}
        </div>
      )}
    </div>
  )
}

export default function DebugPanel({ debugData }) {
  if (!debugData) return null

  return (
    <div className="bg-slate-900 border border-slate-700 rounded-2xl overflow-hidden shadow-2xl mt-8">
      <div className="bg-slate-800 px-6 py-4 flex items-center gap-3 border-b border-slate-700">
        <Bug className="w-5 h-5 text-rose-400" />
        <h2 className="text-xl font-bold text-white">Research & Debug Mode</h2>
      </div>
      
      <div className="p-6">
        <Section title="1. User Query & Extraction" icon={Terminal} defaultOpen={true}>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h4 className="text-xs font-mono text-slate-500 mb-2 uppercase">Original Query</h4>
              <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl text-slate-300 font-mono text-sm">
                {debugData.original_query}
              </div>
            </div>
            <div>
              <h4 className="text-xs font-mono text-slate-500 mb-2 uppercase">Extracted Filters</h4>
              <pre className="bg-slate-950 border border-slate-800 p-4 rounded-xl text-emerald-400 font-mono text-sm overflow-x-auto">
                {JSON.stringify(debugData.extracted_filters, null, 2)}
              </pre>
            </div>
          </div>
        </Section>

        <Section title="2. SQL Generation" icon={FileCode}>
          <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl">
            <pre className="text-amber-300 font-mono text-sm whitespace-pre-wrap overflow-x-auto">
              {debugData.generated_sql || '-- No SQL generated or used'}
            </pre>
          </div>
          <div className="mt-2 text-sm text-slate-400">
            Candidates found: <span className="font-mono text-white">{debugData.sql_candidate_count || 0}</span>
          </div>
        </Section>

        <Section title="3. BM25 Search Results" icon={List}>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 text-xs uppercase bg-slate-950/50">
                  <th className="p-3">Rank</th>
                  <th className="p-3">Chunk ID</th>
                  <th className="p-3">Score</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {debugData.bm25_results?.map((res, i) => (
                  <tr key={i} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                    <td className="p-3 font-mono text-slate-400">{i + 1}</td>
                    <td className="p-3 font-mono text-cyan-400">{res.chunk_id}</td>
                    <td className="p-3 font-mono">{res.score?.toFixed(4) || res.score}</td>
                  </tr>
                ))}
                {!debugData.bm25_results?.length && <tr><td colSpan="3" className="p-4 text-center text-slate-500">No BM25 results</td></tr>}
              </tbody>
            </table>
          </div>
        </Section>

        <Section title="4. FAISS Search Results" icon={List}>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 text-xs uppercase bg-slate-950/50">
                  <th className="p-3">Rank</th>
                  <th className="p-3">Chunk ID</th>
                  <th className="p-3">Score (Distance)</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {debugData.faiss_results?.map((res, i) => (
                  <tr key={i} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                    <td className="p-3 font-mono text-slate-400">{i + 1}</td>
                    <td className="p-3 font-mono text-violet-400">{res.chunk_id}</td>
                    <td className="p-3 font-mono">{res.score?.toFixed(4) || res.score}</td>
                  </tr>
                ))}
                {!debugData.faiss_results?.length && <tr><td colSpan="3" className="p-4 text-center text-slate-500">No FAISS results</td></tr>}
              </tbody>
            </table>
          </div>
        </Section>

        <Section title="5. RRF Fusion Ranking" icon={GitMerge}>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 text-xs uppercase bg-slate-950/50">
                  <th className="p-3">Final Rank</th>
                  <th className="p-3">Chunk ID</th>
                  <th className="p-3 text-cyan-400/70">BM25 Rank</th>
                  <th className="p-3 text-violet-400/70">FAISS Rank</th>
                  <th className="p-3 text-emerald-400">RRF Score</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {debugData.rrf_results?.map((res, i) => (
                  <tr key={i} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                    <td className="p-3 font-mono text-slate-400">{i + 1}</td>
                    <td className="p-3 font-mono text-white">{res.chunk_id}</td>
                    <td className="p-3 font-mono text-cyan-400">{res.bm25_rank || '-'}</td>
                    <td className="p-3 font-mono text-violet-400">{res.faiss_rank || '-'}</td>
                    <td className="p-3 font-mono text-emerald-400">{res.rrf_score?.toFixed(4) || res.rrf_score}</td>
                  </tr>
                ))}
                {!debugData.rrf_results?.length && <tr><td colSpan="5" className="p-4 text-center text-slate-500">No RRF results</td></tr>}
              </tbody>
            </table>
          </div>
        </Section>

        <Section title="6. Final LLM Context" icon={CheckCircle2}>
          <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl max-h-96 overflow-y-auto">
            <pre className="text-slate-300 font-mono text-xs whitespace-pre-wrap">
              {debugData.llm_context || 'No context provided to LLM'}
            </pre>
          </div>
        </Section>
      </div>
    </div>
  )
}
