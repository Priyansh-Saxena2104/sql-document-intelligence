import { useState, useEffect } from 'react'
import { getDocuments, getDocument } from '../services/api'
import { Search, Filter, FileText, Calendar, User, ShieldAlert, Plus, X, Layers, Hash } from 'lucide-react'
import DocumentUpload from '../components/DocumentUpload'
import toast from 'react-hot-toast'

export default function DocumentsPage() {
  const [documents, setDocuments] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [showUpload, setShowUpload] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedDoc, setSelectedDoc] = useState(null)
  const [isLoadingDetail, setIsLoadingDetail] = useState(false)

  useEffect(() => {
    fetchDocuments()
  }, [])

  const fetchDocuments = async () => {
    try {
      setIsLoading(true)
      const data = await getDocuments()
      const docList = Array.isArray(data) ? data : (data?.documents || [])
      if (docList.length > 0) {
        setDocuments(docList)
      } else {
        setDocuments([])
      }
    } catch (error) {
      console.error(error)
      toast.error("Failed to fetch documents")
    } finally {
      setIsLoading(false)
    }
  }

  const handleOpenDetail = async (doc) => {
    try {
      setIsLoadingDetail(true)
      setSelectedDoc(doc)
      const fullDoc = await getDocument(doc.document_id || doc.id)
      setSelectedDoc(fullDoc)
    } catch (error) {
      console.error(error)
      toast.error("Failed to load document details")
    } finally {
      setIsLoadingDetail(false)
    }
  }

  const getAccessBadge = (level) => {
    const styles = {
      public: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
      internal: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
      confidential: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
      restricted: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    }
    return `px-2 py-0.5 rounded text-xs font-medium border ${styles[level?.toLowerCase()] || styles.public}`
  }

  const filteredDocs = documents.filter(doc => 
    doc.title?.toLowerCase().includes(searchTerm.toLowerCase()) || 
    doc.department?.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <div className="py-8 pb-20">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Document Library</h1>
          <p className="text-slate-400">Manage and browse the knowledge base.</p>
        </div>
        <button
          onClick={() => setShowUpload(!showUpload)}
          className="bg-cyan-600 hover:bg-cyan-500 text-white px-4 py-2 rounded-lg font-medium transition-colors flex items-center gap-2"
        >
          {showUpload ? 'Close Upload' : <><Plus className="w-4 h-4" /> Upload Document</>}
        </button>
      </div>

      {showUpload && (
        <div className="mb-8 animate-in slide-in-from-top-4">
          <DocumentUpload onSuccess={fetchDocuments} />
        </div>
      )}

      <div className="glass p-4 rounded-xl mb-6 flex flex-col md:flex-row gap-4">
        <div className="relative flex-grow">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input 
            type="text" 
            placeholder="Search documents by title or department..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-slate-900 border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-white placeholder:text-slate-500 focus:outline-none focus:border-cyan-500"
          />
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg border border-slate-700 text-slate-300 transition-colors">
          <Filter className="w-4 h-4" /> Filter
        </button>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-20">
          <div className="w-8 h-8 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredDocs.map((doc, i) => (
            <div 
              key={doc.document_id || doc.id || i} 
              onClick={() => handleOpenDetail(doc)}
              className="glass-card p-5 hover:-translate-y-1 transition-transform cursor-pointer group"
            >
              <div className="flex justify-between items-start mb-3">
                <div className="p-2 bg-slate-800 rounded-lg group-hover:bg-cyan-500/20 transition-colors">
                  <FileText className="w-5 h-5 text-cyan-400" />
                </div>
                <span className={getAccessBadge(doc.access_level)}>
                  {doc.access_level?.toUpperCase()}
                </span>
              </div>
              
              <h3 className="text-lg font-semibold text-white mb-2 line-clamp-2" title={doc.title}>
                {doc.title}
              </h3>
              
              <div className="space-y-2 mb-4">
                <div className="flex items-center gap-2 text-sm text-slate-400">
                  <ShieldAlert className="w-4 h-4" /> {doc.department || 'N/A'}
                </div>
                <div className="flex items-center gap-2 text-sm text-slate-400">
                  <User className="w-4 h-4" /> {doc.author || 'Unknown'}
                </div>
                <div className="flex items-center gap-2 text-sm text-slate-400">
                  <Calendar className="w-4 h-4" /> {doc.publication_date || 'N/A'}
                </div>
              </div>

              <div className="pt-4 border-t border-slate-800 flex justify-between items-center text-xs">
                <span className="text-slate-500 bg-slate-900 px-2 py-1 rounded capitalize">
                  {doc.document_type || 'Document'}
                </span>
                <span className="text-cyan-400 group-hover:text-cyan-300 font-medium">
                  View Details &rarr;
                </span>
              </div>
            </div>
          ))}
          {filteredDocs.length === 0 && (
            <div className="col-span-full text-center py-12 text-slate-500">
              No documents found matching your search.
            </div>
          )}
        </div>
      )}

      {/* Document Detail Modal */}
      {selectedDoc && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="glass-card w-full max-w-4xl max-h-[85vh] flex flex-col overflow-hidden shadow-2xl border border-slate-700">
            {/* Header */}
            <div className="p-6 border-b border-slate-800 flex justify-between items-start">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <span className={getAccessBadge(selectedDoc.access_level)}>
                    {selectedDoc.access_level?.toUpperCase()}
                  </span>
                  <span className="text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded capitalize">
                    {selectedDoc.document_type || 'Document'}
                  </span>
                </div>
                <h2 className="text-2xl font-bold text-white">{selectedDoc.title}</h2>
                <div className="flex flex-wrap gap-4 mt-3 text-xs text-slate-400">
                  <span><strong>Dept:</strong> {selectedDoc.department || 'N/A'}</span>
                  <span><strong>Author:</strong> {selectedDoc.author || 'Unknown'}</span>
                  <span><strong>Published:</strong> {selectedDoc.publication_date || 'N/A'}</span>
                  <span><strong>Version:</strong> {selectedDoc.version || '1.0'}</span>
                </div>
              </div>
              <button 
                onClick={() => setSelectedDoc(null)}
                className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Body */}
            <div className="p-6 overflow-y-auto space-y-4 flex-grow">
              <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                <Layers className="w-4 h-4 text-cyan-400" /> Ingested Chunks ({selectedDoc.chunks?.length || 0})
              </h3>

              {isLoadingDetail ? (
                <div className="py-12 flex justify-center">
                  <div className="w-8 h-8 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
                </div>
              ) : selectedDoc.chunks && selectedDoc.chunks.length > 0 ? (
                <div className="space-y-3">
                  {selectedDoc.chunks.map((chunk, idx) => (
                    <div key={chunk.chunk_id || idx} className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 space-y-2">
                      <div className="flex justify-between items-center text-xs text-slate-400">
                        <span className="font-mono text-cyan-400">Chunk #{chunk.chunk_index + 1}</span>
                        <div className="flex gap-2">
                          {chunk.page_number && <span className="bg-slate-800 px-2 py-0.5 rounded">Page {chunk.page_number}</span>}
                          {chunk.section && <span className="bg-slate-800 px-2 py-0.5 rounded flex items-center gap-1"><Hash className="w-3 h-3" /> {chunk.section}</span>}
                        </div>
                      </div>
                      <p className="text-sm text-slate-300 whitespace-pre-wrap leading-relaxed">
                        {chunk.content}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-slate-500 italic py-8 text-center">No chunks indexed for this document.</p>
              )}
            </div>

            {/* Footer */}
            <div className="p-4 border-t border-slate-800 bg-slate-900/40 flex justify-end">
              <button
                onClick={() => setSelectedDoc(null)}
                className="px-5 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-lg text-sm font-medium transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
