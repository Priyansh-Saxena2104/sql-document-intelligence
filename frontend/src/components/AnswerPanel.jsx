import { Bot } from 'lucide-react'

export default function AnswerPanel({ answer }) {
  if (!answer) return null

  // Function to stylize citation markers like [Source: X]
  const formatText = (text) => {
    // A simple regex to find [Source: ...] and make it cyan
    const parts = text.split(/(\[Source:.*?\])/g)
    return parts.map((part, i) => {
      if (part.startsWith('[Source:')) {
        return <span key={i} className="text-cyan-400 bg-cyan-400/10 px-1.5 py-0.5 rounded text-sm font-mono ml-1">{part}</span>
      }
      return <span key={i}>{part}</span>
    })
  }

  return (
    <div className="glass overflow-hidden animate-in slide-in-from-bottom-4 duration-500">
      <div className="h-1 w-full bg-gradient-to-r from-cyan-400 to-violet-500"></div>
      <div className="p-6">
        <div className="flex items-center gap-3 mb-4 border-b border-slate-800 pb-4">
          <div className="p-2 bg-slate-800 rounded-lg">
            <Bot className="w-6 h-6 text-violet-400" />
          </div>
          <h2 className="text-xl font-semibold text-white">Synthesized Answer</h2>
        </div>
        
        <div className="prose prose-invert max-w-none text-slate-300 leading-relaxed whitespace-pre-wrap font-sans text-lg">
          {formatText(answer)}
        </div>
      </div>
    </div>
  )
}
