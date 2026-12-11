import { FileText, Bookmark, Hash } from 'lucide-react'

export default function SourceCard({ source, index }) {
  if (!source) return null
  
  const { document_name, title, page_number, section, content } = source

  return (
    <div className="glass-card p-5 h-full flex flex-col hover:border-cyan-500/50 hover:shadow-[0_0_20px_rgba(6,182,212,0.1)] transition-all group">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2 overflow-hidden">
          <FileText className="w-5 h-5 text-cyan-400 shrink-0" />
          <h3 className="text-sm font-semibold text-slate-200 truncate" title={title || document_name}>
            {title || document_name}
          </h3>
        </div>
        <span className="text-xs font-mono text-slate-500 bg-slate-800 px-2 py-1 rounded-md shrink-0">
          Source {index + 1}
        </span>
      </div>

      <div className="flex flex-wrap gap-2 mb-4">
        {page_number && (
          <span className="flex items-center gap-1 text-xs text-slate-400 bg-slate-800/50 px-2 py-1 rounded-md border border-slate-700">
            <Bookmark className="w-3 h-3" /> p. {page_number}
          </span>
        )}
        {section && (
          <span className="flex items-center gap-1 text-xs text-slate-400 bg-slate-800/50 px-2 py-1 rounded-md border border-slate-700">
            <Hash className="w-3 h-3" /> {section}
          </span>
        )}
      </div>

      <blockquote className="text-sm text-slate-300 border-l-2 border-slate-700 pl-3 italic flex-grow overflow-hidden relative">
        <div className="line-clamp-6 group-hover:line-clamp-none transition-all duration-300">
          {content}
        </div>
      </blockquote>
    </div>
  )
}
