import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import SearchBar from '../components/SearchBar'
import ExampleQuestions from '../components/ExampleQuestions'
import DocumentUpload from '../components/DocumentUpload'
import { submitQuery } from '../services/api'
import toast from 'react-hot-toast'
import { ChevronDown, ChevronUp } from 'lucide-react'

export default function HomePage() {
  const navigate = useNavigate()
  const [isSearching, setIsSearching] = useState(false)
  const [showUpload, setShowUpload] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')

  const handleSearch = async (searchData) => {
    try {
      setIsSearching(true)
      const data = await submitQuery(searchData)
      navigate('/results', { state: { resultData: data, queryParams: searchData } })
    } catch (error) {
      console.error(error)
      toast.error('Search failed. Please try again.')
    } finally {
      setIsSearching(false)
    }
  }

  const handleSelectExample = (question) => {
    setSearchQuery(question)
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-100px)] pb-20 relative">
      {isSearching && (
        <div className="absolute inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm rounded-3xl">
          <div className="flex flex-col items-center gap-4">
            <div className="relative w-20 h-20">
              <div className="absolute inset-0 border-4 border-slate-800 rounded-full"></div>
              <div className="absolute inset-0 border-4 border-cyan-400 rounded-full border-t-transparent animate-spin"></div>
            </div>
            <p className="text-xl font-medium bg-gradient-to-r from-cyan-400 to-violet-500 bg-clip-text text-transparent animate-pulse">
              Synthesizing response...
            </p>
          </div>
        </div>
      )}

      <div className="text-center mb-10 w-full max-w-3xl px-4 animate-in slide-in-from-bottom-4 duration-500">
        <h1 className="text-5xl md:text-6xl font-bold mb-6 tracking-tight">
          SQL-Driven <br/>
          <span className="gradient-text">Document Intelligence</span>
        </h1>
        <p className="text-lg text-slate-400 leading-relaxed max-w-2xl mx-auto">
          Experience next-generation hybrid retrieval. By extracting structured constraints from your natural language queries, we filter exact documents before performing semantic search—yielding pinpoint accuracy.
        </p>
      </div>

      <div className="w-full px-4 animate-in slide-in-from-bottom-8 duration-700">
        <SearchBar onSearch={handleSearch} isLoading={isSearching} initialQuery={searchQuery} />
        <ExampleQuestions onSelect={handleSelectExample} />
      </div>

      <div className="mt-20 w-full max-w-4xl px-4 animate-in fade-in duration-1000 delay-300">
        <button 
          onClick={() => setShowUpload(!showUpload)}
          className="mx-auto flex items-center gap-2 text-slate-400 hover:text-cyan-400 transition-colors mb-6 font-medium bg-slate-900/50 px-6 py-2 rounded-full border border-slate-800 hover:border-cyan-500/50"
        >
          {showUpload ? 'Hide Upload Panel' : 'Upload New Documents'} 
          {showUpload ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
        
        {showUpload && (
          <div className="animate-in slide-in-from-top-4 fade-in">
            <DocumentUpload />
          </div>
        )}
      </div>
    </div>
  )
}
