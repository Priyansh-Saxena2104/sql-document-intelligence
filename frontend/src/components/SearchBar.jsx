import { useState, useEffect } from 'react'
import { Search, Loader2, SlidersHorizontal } from 'lucide-react'

export default function SearchBar({ onSearch, isLoading, initialQuery = '' }) {
  const [queryText, setQueryText] = useState(initialQuery)
  const [accessLevel, setAccessLevel] = useState('public')
  const [topK, setTopK] = useState(5)
  const [debugMode, setDebugMode] = useState(false)
  const [showOptions, setShowOptions] = useState(false)

  useEffect(() => {
    if (initialQuery) {
      setQueryText(initialQuery)
    }
  }, [initialQuery])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!queryText.trim()) return
    
    onSearch({
      query_text: queryText,
      access_level: accessLevel,
      top_k: parseInt(topK),
      debug_mode: debugMode,
      use_sql_filter: true,
      use_bm25: true,
      use_faiss: true,
      use_rrf: true
    })
  }

  return (
    <div className="w-full max-w-4xl mx-auto flex flex-col gap-4">
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative flex items-center">
          <Search className="absolute left-4 w-6 h-6 text-slate-400" />
          <input
            type="text"
            value={queryText}
            onChange={(e) => setQueryText(e.target.value)}
            placeholder="Ask a question about your documents..."
            className="w-full bg-slate-900/50 border border-slate-700 rounded-2xl py-4 pl-12 pr-32 text-lg text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:border-transparent transition-all shadow-inner backdrop-blur-xl"
          />
          <div className="absolute right-2 flex items-center gap-2">
            <button
              type="button"
              onClick={() => setShowOptions(!showOptions)}
              className="p-2 text-slate-400 hover:text-cyan-400 transition-colors"
              title="Search Options"
            >
              <SlidersHorizontal className="w-5 h-5" />
            </button>
            <button
              type="submit"
              disabled={isLoading || !queryText.trim()}
              className="bg-gradient-to-r from-cyan-500 to-violet-600 hover:from-cyan-400 hover:to-violet-500 text-white px-6 py-2 rounded-xl font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 shadow-lg shadow-cyan-500/20"
            >
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Search'}
            </button>
          </div>
        </div>
      </form>

      {showOptions && (
        <div className="glass p-4 animate-in fade-in slide-in-from-top-2 flex flex-wrap gap-6 items-center justify-center text-sm">
          <div className="flex items-center gap-2">
            <label className="text-slate-400">Access Level:</label>
            <select 
              value={accessLevel} 
              onChange={(e) => setAccessLevel(e.target.value)}
              className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-slate-200 focus:outline-none focus:border-cyan-500"
            >
              <option value="public">Public</option>
              <option value="internal">Internal</option>
              <option value="confidential">Confidential</option>
              <option value="restricted">Restricted</option>
            </select>
          </div>
          
          <div className="flex items-center gap-2">
            <label className="text-slate-400">Results (Top-K):</label>
            <select 
              value={topK} 
              onChange={(e) => setTopK(e.target.value)}
              className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-slate-200 focus:outline-none focus:border-cyan-500"
            >
              <option value="3">3</option>
              <option value="5">5</option>
              <option value="10">10</option>
            </select>
          </div>

          <label className="flex items-center gap-2 cursor-pointer group">
            <div className="relative">
              <input 
                type="checkbox" 
                checked={debugMode} 
                onChange={(e) => setDebugMode(e.target.checked)}
                className="sr-only" 
              />
              <div className={`block w-10 h-6 rounded-full transition-colors ${debugMode ? 'bg-violet-600' : 'bg-slate-700'}`}></div>
              <div className={`dot absolute left-1 top-1 bg-white w-4 h-4 rounded-full transition-transform ${debugMode ? 'transform translate-x-4' : ''}`}></div>
            </div>
            <span className="text-slate-400 group-hover:text-slate-200 transition-colors">Research / Debug Mode</span>
          </label>
        </div>
      )}
    </div>
  )
}
