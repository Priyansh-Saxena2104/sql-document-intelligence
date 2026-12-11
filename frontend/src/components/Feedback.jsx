import { useState } from 'react'
import { Star, MessageSquare, Send, CheckCircle } from 'lucide-react'
import { submitFeedback } from '../services/api'
import toast from 'react-hot-toast'

export default function Feedback({ queryId }) {
  const [rating, setRating] = useState(0)
  const [hover, setHover] = useState(0)
  const [comment, setComment] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!rating) return toast.error("Please provide a rating")

    try {
      setIsSubmitting(true)
      await submitFeedback({ query_id: queryId, rating, comment })
      setSubmitted(true)
      toast.success("Thank you for your feedback!")
    } catch (error) {
      console.error(error)
      toast.error("Failed to submit feedback")
    } finally {
      setIsSubmitting(false)
    }
  }

  if (submitted) {
    return (
      <div className="glass-card p-6 flex flex-col items-center justify-center text-center py-10">
        <div className="w-16 h-16 bg-emerald-500/20 rounded-full flex items-center justify-center mb-4">
          <CheckCircle className="w-8 h-8 text-emerald-400" />
        </div>
        <h3 className="text-xl font-medium text-white mb-2">Feedback Received</h3>
        <p className="text-slate-400 text-sm max-w-sm">Your feedback helps improve the retrieval accuracy and system performance.</p>
      </div>
    )
  }

  return (
    <div className="glass-card p-6">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <MessageSquare className="w-5 h-5 text-violet-400" /> Rate these results
      </h3>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="flex justify-center gap-2 py-4">
          {[1, 2, 3, 4, 5].map((star) => (
            <button
              key={star}
              type="button"
              onClick={() => setRating(star)}
              onMouseEnter={() => setHover(star)}
              onMouseLeave={() => setHover(rating)}
              className="p-1 transition-transform hover:scale-110"
            >
              <Star 
                className={`w-8 h-8 transition-colors ${
                  star <= (hover || rating) 
                    ? 'fill-amber-400 text-amber-400 drop-shadow-[0_0_8px_rgba(251,191,36,0.5)]' 
                    : 'text-slate-600'
                }`} 
              />
            </button>
          ))}
        </div>

        <div>
          <textarea
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Any additional comments? (Optional)"
            className="w-full bg-slate-900/50 border border-slate-700 rounded-xl p-3 text-white placeholder:text-slate-500 focus:outline-none focus:border-violet-500 min-h-[100px] resize-y"
          ></textarea>
        </div>

        <button
          type="submit"
          disabled={!rating || isSubmitting}
          className="w-full bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white py-2.5 rounded-xl font-medium transition-colors flex justify-center items-center gap-2 disabled:opacity-50"
        >
          {isSubmitting ? 'Submitting...' : <><Send className="w-4 h-4" /> Submit Feedback</>}
        </button>
      </form>
    </div>
  )
}
