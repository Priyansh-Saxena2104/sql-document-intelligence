import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { ArrowLeft, Loader2 } from 'lucide-react'
import AnswerPanel from '../components/AnswerPanel'
import SourceCard from '../components/SourceCard'
import RetrievalDetails from '../components/RetrievalDetails'
import PerformanceMetrics from '../components/PerformanceMetrics'
import DebugPanel from '../components/DebugPanel'
import Feedback from '../components/Feedback'
import SearchBar from '../components/SearchBar'
import { submitQuery } from '../services/api'
import toast from 'react-hot-toast'

export default function ResultsPage() {
  const location = useLocation()
  const navigate = useNavigate()
  
  const initialData = location.state?.resultData || null
  const initialParams = location.state?.queryParams || null

  const [resultData, setResultData] = useState(initialData)
  const [queryParams, setQueryParams] = useState(initialParams)
  const [isSearching, setIsSearching] = useState(false)

  useEffect(() => {
    if (!initialData) {
      navigate('/')
    }
  }, [initialData, navigate])

  const handleNewSearch = async (searchData) => {
    try {
      setIsSearching(true)
      const data = await submitQuery(searchData)
      setResultData(data)
      setQueryParams(searchData)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (error) {
      console.error(error)
      toast.error('Search failed')
    } finally {
      setIsSearching(false)
    }
  }

  if (!resultData) return null

  const hasDebugMode = queryParams?.debug_mode || false

  return (
    <div className="py-8 pb-20 space-y-8 animate-in fade-in duration-500">
      <div className="flex items-center gap-4 mb-4">
        <button 
          onClick={() => navigate('/')}
          className="p-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-full transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex-grow">
          <SearchBar onSearch={handleNewSearch} isLoading={isSearching} initialQuery={queryParams?.query_text || ''} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <AnswerPanel answer={resultData.answer} />
          
          <div>
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <span className="w-8 h-8 rounded-full bg-cyan-500/20 text-cyan-400 flex items-center justify-center text-sm">
                {resultData.sources?.length || 0}
              </span>
              Sources & Evidence
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {resultData.sources?.map((source, idx) => (
                <SourceCard key={idx} source={source} index={idx} />
              ))}
            </div>
            {(!resultData.sources || resultData.sources.length === 0) && (
              <div className="glass p-8 text-center text-slate-400">
                No matching sources found for this query.
              </div>
            )}
          </div>
          
          {hasDebugMode && (
            <DebugPanel debugData={resultData.debug_info} />
          )}
        </div>

        <div className="space-y-6">
          <RetrievalDetails stats={resultData.retrieval_stats} />
          <PerformanceMetrics metrics={resultData.performance_metrics} />
          <Feedback queryId={resultData.query_id || 'test-id'} />
        </div>
      </div>
    </div>
  )
}
