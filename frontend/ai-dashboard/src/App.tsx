import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Toaster } from 'react-hot-toast'
import { Sidebar } from './components/layout/Sidebar'
import { MainContent } from './components/layout/MainContent'
import { DashboardOverview } from './components/modules/DashboardOverview'
import { StableDiffusionModule } from './components/modules/StableDiffusionModule'
import { AnimateDiffModule } from './components/modules/AnimateDiffModule'
import { StoryAIModule } from './components/modules/StoryAIModule'
import { CharacterChatModule } from './components/modules/CharacterChatModule'
import { VoiceAIModule } from './components/modules/VoiceAIModule'
import { AICollabModule } from './components/modules/AICollabModule'
import { MonitoringModule } from './components/modules/MonitoringModule'
import { WorkflowBuilder } from './components/workflow/WorkflowBuilder'
import { useAppStore } from './store'
import './globals.css'

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

function App() {
  const { theme, refreshAllServices } = useAppStore()

  React.useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])

  // Auto-refresh service status when app loads
  React.useEffect(() => {
    refreshAllServices()
    // Also refresh every 30 seconds
    const interval = setInterval(refreshAllServices, 30000)
    return () => clearInterval(interval)
  }, [refreshAllServices])

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className={`min-h-screen bg-background text-foreground ${theme}`}>
          <div className="dashboard-grid">
            <Sidebar />
            <MainContent>
              <Routes>
                <Route path="/" element={<DashboardOverview />} />
                <Route path="/dashboard" element={<DashboardOverview />} />
                <Route path="/stable-diffusion" element={<StableDiffusionModule />} />
                <Route path="/animatediff" element={<AnimateDiffModule />} />
                <Route path="/story-ai" element={<StoryAIModule />} />
                <Route path="/character-chat" element={<CharacterChatModule />} />
                <Route path="/voice-ai" element={<VoiceAIModule />} />
                <Route path="/ai-collab" element={<AICollabModule />} />
                <Route path="/monitoring" element={<MonitoringModule />} />
                <Route path="/workflows" element={<WorkflowBuilder />} />
              </Routes>
            </MainContent>
          </div>
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              className: theme === 'dark' ? 'dark' : '',
            }}
          />
        </div>
      </Router>
    </QueryClientProvider>
  )
}

export default App
