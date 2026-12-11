import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { UploadCloud, File, X, Loader2 } from 'lucide-react'
import { uploadDocument } from '../services/api'
import toast from 'react-hot-toast'

export default function DocumentUpload({ onSuccess }) {
  const [file, setFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [metadata, setMetadata] = useState({
    title: '',
    document_type: 'policy',
    department: 'IT',
    author: '',
    publication_date: new Date().toISOString().split('T')[0],
    access_level: 'public',
    version: '1.0',
    tags: ''
  })

  const onDrop = useCallback(acceptedFiles => {
    if (acceptedFiles?.length > 0) {
      setFile(acceptedFiles[0])
      if (!metadata.title) {
        setMetadata(prev => ({ ...prev, title: acceptedFiles[0].name }))
      }
    }
  }, [metadata.title])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxFiles: 1
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) return toast.error("Please select a file")

    const formData = new FormData()
    formData.append('file', file)
    
    // Add all metadata as separate string fields to FormData
    Object.entries(metadata).forEach(([key, value]) => {
      formData.append(key, value || '')
    })

    try {
      setIsUploading(true)
      await uploadDocument(formData)
      toast.success("Document uploaded and processed successfully!")
      setFile(null)
      setMetadata({
        title: '',
        document_type: 'policy',
        department: 'IT',
        author: '',
        publication_date: new Date().toISOString().split('T')[0],
        access_level: 'public',
        version: '1.0',
        tags: ''
      })
      if (onSuccess) onSuccess()
    } catch (error) {
      console.error(error)
      const errorMsg = error.response?.data?.detail || error.message || "Failed to upload document"
      toast.error(typeof errorMsg === 'string' ? errorMsg : JSON.stringify(errorMsg))
    } finally {
      setIsUploading(false)
    }
  }

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setMetadata(prev => ({ ...prev, [name]: value }))
  }

  return (
    <div className="glass-card p-6 w-full max-w-2xl mx-auto">
      <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
        <UploadCloud className="text-cyan-400" /> Upload Document
      </h2>

      <form onSubmit={handleSubmit} className="space-y-6">
        {!file ? (
          <div 
            {...getRootProps()} 
            className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-colors ${
              isDragActive ? 'border-cyan-400 bg-cyan-400/10' : 'border-slate-700 hover:border-slate-500 hover:bg-slate-800/50'
            }`}
          >
            <input {...getInputProps()} />
            <UploadCloud className="w-12 h-12 text-slate-400 mx-auto mb-4" />
            <p className="text-slate-300 font-medium">Drag & drop a file here, or click to select</p>
            <p className="text-slate-500 text-sm mt-2">Supports PDF, TXT, DOCX</p>
          </div>
        ) : (
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-4 flex items-center justify-between">
            <div className="flex items-center gap-3 overflow-hidden">
              <File className="text-cyan-400 shrink-0" />
              <span className="text-slate-200 truncate">{file.name}</span>
            </div>
            <button 
              type="button" 
              onClick={() => setFile(null)}
              className="text-slate-400 hover:text-red-400 p-1 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Title</label>
            <input required type="text" name="title" value={metadata.title} onChange={handleInputChange} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none" />
          </div>
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Document Type</label>
            <select name="document_type" value={metadata.document_type} onChange={handleInputChange} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none">
              <option value="policy">Policy</option>
              <option value="report">Report</option>
              <option value="memo">Memo</option>
              <option value="manual">Manual</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Department</label>
            <input type="text" name="department" value={metadata.department} onChange={handleInputChange} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none" />
          </div>
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Author</label>
            <input type="text" name="author" value={metadata.author} onChange={handleInputChange} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none" />
          </div>
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Access Level</label>
            <select name="access_level" value={metadata.access_level} onChange={handleInputChange} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none">
              <option value="public">Public</option>
              <option value="internal">Internal</option>
              <option value="confidential">Confidential</option>
              <option value="restricted">Restricted</option>
            </select>
          </div>
          <div className="space-y-1">
            <label className="text-sm text-slate-400">Tags (comma separated)</label>
            <input type="text" name="tags" value={metadata.tags} onChange={handleInputChange} placeholder="security, hr, remote" className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:border-cyan-500 focus:outline-none" />
          </div>
        </div>

        <button
          type="submit"
          disabled={!file || isUploading}
          className="w-full bg-gradient-to-r from-cyan-500 to-violet-600 hover:from-cyan-400 hover:to-violet-500 text-white py-3 rounded-xl font-medium transition-all flex justify-center items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isUploading ? <><Loader2 className="w-5 h-5 animate-spin" /> Processing...</> : 'Upload & Process'}
        </button>
      </form>
    </div>
  )
}
