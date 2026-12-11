import { Link, useLocation } from 'react-router-dom'
import { Search, FileText, BarChart3, Database } from 'lucide-react'

export default function Header() {
  const location = useLocation()
  
  const navLinks = [
    { name: 'Search', path: '/', icon: Search },
    { name: 'Documents', path: '/documents', icon: FileText },
    { name: 'Analytics', path: '/analytics', icon: BarChart3 },
  ]

  return (
    <header className="fixed top-0 w-full z-50 glass rounded-none border-t-0 border-x-0 border-white/5">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center gap-2">
            <div className="p-2 bg-gradient-to-br from-cyan-500 to-violet-600 rounded-lg">
              <Database className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold gradient-text leading-tight">DocIntel</h1>
              <p className="text-xs text-slate-400">SQL-Driven Document Intelligence</p>
            </div>
          </Link>
          
          <nav className="flex gap-1">
            {navLinks.map((link) => {
              const Icon = link.icon
              const isActive = location.pathname === link.path || (link.path !== '/' && location.pathname.startsWith(link.path))
              return (
                <Link
                  key={link.name}
                  to={link.path}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                    isActive 
                      ? 'bg-white/10 text-cyan-400' 
                      : 'text-slate-300 hover:bg-white/5 hover:text-white'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {link.name}
                </Link>
              )
            })}
          </nav>
        </div>
      </div>
    </header>
  )
}
