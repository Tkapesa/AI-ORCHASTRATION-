
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { 
  Brain, 
  Activity, 
  Zap, 
  TrendingUp, 
  Server, 
  Cpu, 
  HardDrive, 
  Network,
  Clock,
  AlertTriangle,
  CheckCircle
} from 'lucide-react'
import { useAppStore } from '@/store'

export function DashboardOverview() {
  const { services, refreshAllServices, loading } = useAppStore()

  const totalServices = Object.keys(services).length
  const onlineServices = Object.values(services).filter(s => s.status === 'online').length
  const offlineServices = Object.values(services).filter(s => s.status === 'offline').length

  const serviceCards = [
    {
      name: 'Stable Diffusion',
      status: services.stableDiffusion.status,
      description: 'Image Generation',
      port: 7860,
      lastChecked: services.stableDiffusion.lastChecked,
      responseTime: services.stableDiffusion.responseTime
    },
    {
      name: 'AnimateDiff',
      status: services.animateDiff.status,
      description: 'Video Generation',
      port: 8083,
      lastChecked: services.animateDiff.lastChecked,
      responseTime: services.animateDiff.responseTime
    },
    {
      name: 'Story AI',
      status: services.storyAI.status,
      description: 'Creative Writing',
      port: 8085,
      lastChecked: services.storyAI.lastChecked,
      responseTime: services.storyAI.responseTime
    },
    {
      name: 'Character Chat',
      status: services.characterChat.status,
      description: 'Conversational AI',
      port: 8086,
      lastChecked: services.characterChat.lastChecked,
      responseTime: services.characterChat.responseTime
    },
    {
      name: 'Voice AI',
      status: services.voiceAI.status,
      description: 'TTS & Voice Cloning',
      port: 8087,
      lastChecked: services.voiceAI.lastChecked,
      responseTime: services.voiceAI.responseTime
    },
    {
      name: 'AI Collab',
      status: services.aiCollab.status,
      description: 'Multi-account Management',
      port: 8084,
      lastChecked: services.aiCollab.lastChecked,
      responseTime: services.aiCollab.responseTime
    }
  ]

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'online':
        return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'offline':
        return <AlertTriangle className="h-4 w-4 text-red-500" />
      case 'loading':
        return <Clock className="h-4 w-4 text-yellow-500 animate-pulse" />
      default:
        return <AlertTriangle className="h-4 w-4 text-gray-500" />
    }
  }

  const formatResponseTime = (time?: number) => {
    if (!time) return 'N/A'
    if (time < 1000) return `${time}ms`
    return `${(time / 1000).toFixed(1)}s`
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">AI Dashboard</h1>
          <p className="text-muted-foreground">Orchestration and monitoring hub for AI services</p>
        </div>
        <Button onClick={refreshAllServices} disabled={loading} variant="ai">
          <Activity className="h-4 w-4 mr-2" />
          {loading ? 'Refreshing...' : 'Refresh All'}
        </Button>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Services</CardTitle>
            <Server className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalServices}</div>
            <p className="text-xs text-muted-foreground">AI microservices running</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Online Services</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">{onlineServices}</div>
            <p className="text-xs text-muted-foreground">Services operational</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Offline Services</CardTitle>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">{offlineServices}</div>
            <p className="text-xs text-muted-foreground">Services down</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">System Health</CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {Math.round((onlineServices / totalServices) * 100)}%
            </div>
            <p className="text-xs text-muted-foreground">Overall uptime</p>
          </CardContent>
        </Card>
      </div>

      {/* Service Grid */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Service Status</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {serviceCards.map((service) => (
            <Card key={service.name} className="relative overflow-hidden">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-lg">{service.name}</CardTitle>
                  {getStatusIcon(service.status)}
                </div>
                <CardDescription>{service.description}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Port:</span>
                  <span className="font-mono">{service.port}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Response Time:</span>
                  <span className="font-mono">{formatResponseTime(service.responseTime)}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Last Checked:</span>
                  <span className="text-xs">{service.lastChecked.toLocaleTimeString()}</span>
                </div>
                
                {/* Status bar */}
                <div className="w-full bg-muted rounded-full h-1 mt-3">
                  <div 
                    className={`h-1 rounded-full transition-all duration-500 ${
                      service.status === 'online' ? 'bg-green-500 w-full' :
                      service.status === 'loading' ? 'bg-yellow-500 w-1/2 animate-pulse' :
                      'bg-red-500 w-1/4'
                    }`}
                  />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Zap className="h-5 w-5" />
            Quick Actions
          </CardTitle>
          <CardDescription>
            Common tasks and shortcuts for managing your AI services
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <Button variant="outline" className="flex flex-col h-auto p-4 space-y-2">
              <Brain className="h-6 w-6" />
              <span className="text-sm">Generate Image</span>
            </Button>
            <Button variant="outline" className="flex flex-col h-auto p-4 space-y-2">
              <Network className="h-6 w-6" />
              <span className="text-sm">Create Workflow</span>
            </Button>
            <Button variant="outline" className="flex flex-col h-auto p-4 space-y-2">
              <Cpu className="h-6 w-6" />
              <span className="text-sm">Monitor Resources</span>
            </Button>
            <Button variant="outline" className="flex flex-col h-auto p-4 space-y-2">
              <HardDrive className="h-6 w-6" />
              <span className="text-sm">View Logs</span>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Recent Activity */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
          <CardDescription>Latest events across all AI services</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[
              { time: '2 minutes ago', event: 'Image generated via Stable Diffusion', status: 'success' },
              { time: '5 minutes ago', event: 'Character chat session started', status: 'info' },
              { time: '12 minutes ago', event: 'Voice AI synthesis completed', status: 'success' },
              { time: '1 hour ago', event: 'Story AI generated new content', status: 'success' },
              { time: '2 hours ago', event: 'Service health check completed', status: 'info' }
            ].map((activity, index) => (
              <div key={index} className="flex items-center justify-between py-2 border-b border-muted/30 last:border-0">
                <div className="flex items-center space-x-3">
                  <div className={`w-2 h-2 rounded-full ${
                    activity.status === 'success' ? 'bg-green-500' : 'bg-blue-500'
                  }`} />
                  <span className="text-sm">{activity.event}</span>
                </div>
                <span className="text-xs text-muted-foreground">{activity.time}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
