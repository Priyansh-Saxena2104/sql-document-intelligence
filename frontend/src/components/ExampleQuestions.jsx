import { Lightbulb } from 'lucide-react'

export default function ExampleQuestions({ onSelect }) {
  const questions = [
    "Which documents discuss database security?",
    "What policies were published after 2024?",
    "Which department has the most documents?",
    "Summarize the authentication requirements in the security policy.",
    "Compare the access control recommendations across documents."
  ]

  return (
    <div className="w-full max-w-4xl mx-auto mt-12">
      <div className="flex items-center gap-2 mb-4 text-slate-400">
        <Lightbulb className="w-4 h-4 text-amber-400" />
        <h3 className="text-sm font-medium">Try asking:</h3>
      </div>
      <div className="flex flex-wrap gap-3">
        {questions.map((q, idx) => (
          <button
            key={idx}
            onClick={() => onSelect(q)}
            className="text-sm text-slate-300 bg-slate-800/50 hover:bg-slate-700/50 border border-slate-700/50 hover:border-cyan-500/50 py-2 px-4 rounded-xl transition-all hover:scale-105 hover:shadow-[0_0_15px_rgba(6,182,212,0.15)] text-left"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}
