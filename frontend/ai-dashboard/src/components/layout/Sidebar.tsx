import React from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { 
  Brain, 
  ImageIcon, 
  Video, 
  BookOpen, 
  MessageSquare, 
  Mic, 
  Network, 
  BarChart3, 
  Workflow,
  Menu,
  X,
  Moon,
  Sun,
  Zap
} from 'lucide-react'
import { Button } from '../ui/button'
import { cn } from '@/lib/utils'
import { useAppStore } from '@/store'

interface NavigationItem {
  id: string
  label: string
  icon: React.ComponentType<{ className?: string }>
  path: string
  description: string
  status?: 'online' | 'offline' | 'loading'
}

const navigationItems: NavigationItem[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    icon: BarChart3,
    path: '/dashboard',
    description: 'Overview of all AI services',
    status: 'online'
  },
  {
    id: 'stable-diffusion',
    label: 'Image Generation',
    icon: ImageIcon,
    path: '/stable-diffusion',
    description: 'Stable Diffusion image synthesis',
    status: 'online'
  },
  {
    id: 'animatediff',
    label: 'Video Generation',
    icon: Video,
    path: '/animatediff',
    description: 'AnimateDiff video creation',
    status: 'online'
  },
  {
    id: 'story-ai',
    label: 'Story Generation',
    icon: BookOpen,
    path: '/story-ai',
    description: 'AI-powered creative writing',
    status: 'online'
  },
  {
    id: 'character-chat',
    label: 'Character Chat',
    icon: MessageSquare,
    path: '/character-chat',
    description: 'Conversational AI with personas',
    status: 'online'
  },
  {
    id: 'voice-ai',
    label: 'Voice Synthesis',
    icon: Mic,
    path: '/voice-ai',
    description: 'Text-to-speech and voice cloning',
    status: 'online'
  },
  {
    id: 'ai-collab',
    label: 'AI Collaboration',
    icon: Network,
    path: '/ai-collab',
    description: 'Multi-account management',
    status: 'online'
  },
  {
    id: 'workflows',
    label: 'Workflow Builder',
    icon: Workflow,
    path: '/workflows',
    description: 'Visual automation designer',
    status: 'online'
  },
  {
    id: 'monitoring',
    label: 'Monitoring',
    icon: BarChart3,
    path: '/monitoring',
    description: 'System health and metrics',
    status: 'online'
  }
]

export function Sidebar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { sidebarCollapsed, toggleSidebar, theme, setTheme, services } = useAppStore()

  const isActive = (path: string) => location.pathname === path

  const getServiceStatus = (itemId: string) => {
    const serviceMap: Record<string, keyof typeof services> = {
      'stable-diffusion': 'stableDiffusion',
      'animatediff': 'animateDiff',
      'story-ai': 'storyAI',
      'character-chat': 'characterChat',
      'voice-ai': 'voiceAI',
      'ai-collab': 'aiCollab'
    }
    
    const serviceKey = serviceMap[itemId]
    return serviceKey ? services[serviceKey].status : 'online'
  }

  return (
    <>
      {/* Mobile overlay */}
      {!sidebarCollapsed && (
        <div 
          className="fixed inset-0 bg-black/20 backdrop-blur-sm md:hidden z-40"
          onClick={toggleSidebar}
        />
      )}
      
      {/* Sidebar */}
      <div className={cn(
        "fixed left-0 top-0 z-50 h-full w-64 transform bg-card border-r border-border transition-transform duration-300 ease-in-out md:relative md:translate-x-0",
        sidebarCollapsed ? "-translate-x-full" : "translate-x-0"
      )}>
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-border">
          <div className="flex items-center space-x-2">
            <div className="p-2 rounded-lg bg-gradient-to-br from-purple-500 to-blue-500">
              <Brain className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold gradient-text">AI Dashboard</h1>
              <p className="text-xs text-muted-foreground">Orchestration Hub</p>
            </div>
          </div>
          
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleSidebar}
            className="md:hidden"
          >
            <X className="h-4 w-4" />
          </Button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {navigationItems.map((item) => {
            const status = getServiceStatus(item.id)
            const Icon = item.icon
            
            return (
              <button
                key={item.id}
                onClick={() => {
                  navigate(item.path)
                  if (window.innerWidth < 768) {
                    toggleSidebar()
                  }
                }}
                className={cn(
                  "w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg text-left transition-all duration-200 group hover:bg-accent/50",
                  isActive(item.path) 
                    ? "bg-primary/10 text-primary border border-primary/20" 
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                <div className="relative">
                  <Icon className={cn(
                    "h-5 w-5 transition-colors",
                    isActive(item.path) ? "text-primary" : "text-muted-foreground group-hover:text-foreground"
                  )} />
                  
                  {/* Status indicator */}
                  <div className={cn(
                    "absolute -top-1 -right-1 w-2 h-2 rounded-full status-indicator",
                    status === 'online' && "status-online",
                    status === 'offline' && "status-offline",
                    status === 'loading' && "status-loading"
                  )} />
                </div>
                
                <div className="flex-1 min-w-0">
                  <div className={cn(
                    "font-medium truncate transition-colors",
                    isActive(item.path) ? "text-primary" : "text-foreground"
                  )}>
                    {item.label}
                  </div>
                  <div className="text-xs text-muted-foreground truncate">
                    {item.description}
                  </div>
                </div>
                
                {isActive(item.path) && (
                  <div className="w-1 h-8 bg-primary rounded-full" />
                )}
              </button>
            )
          })}
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-border space-y-2">
          {/* Theme toggle */}
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="w-full justify-start"
          >
            {theme === 'dark' ? (
              <Sun className="h-4 w-4 mr-2" />
            ) : (
              <Moon className="h-4 w-4 mr-2" />
            )}
            {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
          </Button>
          
          {/* Quick actions */}
          <div className="flex space-x-1">
            <Button variant="ghost" size="icon" className="flex-1">
              <Zap className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" className="flex-1">
              <BarChart3 className="h-4 w-4" />
            </Button>
          </div>
          
          {/* Status summary */}
          <div className="text-xs text-muted-foreground text-center">
            <div className="flex items-center justify-center space-x-2">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-green-500 rounded-full" />
                <span>6 Online</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-red-500 rounded-full" />
                <span>0 Offline</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}

// Mobile menu button
export function MobileMenuButton() {
  const { toggleSidebar } = useAppStore()
  
  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggleSidebar}
      className="md:hidden fixed top-4 left-4 z-40"
    >
      <Menu className="h-5 w-5" />
    </Button>
  )
}
