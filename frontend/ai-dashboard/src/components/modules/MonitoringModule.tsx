import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { 
  Activity, 
  Server, 
  Cpu, 
  HardDrive, 
  Wifi, 
  AlertTriangle,
  CheckCircle,
  RefreshCw,
  Settings,
  TrendingUp,
  TrendingDown,
  Clock,
  Zap
} from 'lucide-react'
import { useAppStore } from '@/store'

interface SystemMetrics {
  cpu: number
  memory: number
  disk: number
  network: number
  uptime: number
}

interface ServiceMetrics {
  name: string
  status: 'online' | 'offline' | 'error' | 'loading'
  responseTime: number
  requestCount: number
  errorRate: number
  lastCheck: Date
}

export function MonitoringModule() {
  const { services, refreshAllServices } = useAppStore()
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics>({
    cpu: 0,
    memory: 0,
    disk: 0,
    network: 0,
    uptime: 0
  })
  const [serviceMetrics, setServiceMetrics] = useState<ServiceMetrics[]>([])
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [alerts, setAlerts] = useState<any[]>([])

  // Simulate real-time metrics updates
  useEffect(() => {
    const interval = setInterval(() => {
      setSystemMetrics({
        cpu: Math.random() * 100,
        memory: 60 + Math.random() * 30,
        disk: 45 + Math.random() * 20,
        network: Math.random() * 50,
        uptime: Date.now() - (7 * 24 * 60 * 60 * 1000) // 7 days
      })

      // Update service metrics based on current service status
      const metrics: ServiceMetrics[] = [
        {
          name: 'Stable Diffusion',
          status: services.stableDiffusion.status,
          responseTime: services.stableDiffusion.responseTime || 0,
          requestCount: Math.floor(Math.random() * 1000),
          errorRate: Math.random() * 5,
          lastCheck: services.stableDiffusion.lastChecked
        },
        {
          name: 'AnimateDiff',
          status: services.animateDiff.status,
          responseTime: services.animateDiff.responseTime || 0,
          requestCount: Math.floor(Math.random() * 500),
          errorRate: Math.random() * 3,
          lastCheck: services.animateDiff.lastChecked
        },
        {
          name: 'Story AI',
          status: services.storyAI.status,
          responseTime: services.storyAI.responseTime || 0,
          requestCount: Math.floor(Math.random() * 800),
          errorRate: Math.random() * 4,
          lastCheck: services.storyAI.lastChecked
        },
        {
          name: 'Character Chat',
          status: services.characterChat.status,
          responseTime: services.characterChat.responseTime || 0,
          requestCount: Math.floor(Math.random() * 1200),
          errorRate: Math.random() * 2,
          lastCheck: services.characterChat.lastChecked
        },
        {
          name: 'Voice AI',
          status: services.voiceAI.status,
          responseTime: services.voiceAI.responseTime || 0,
          requestCount: Math.floor(Math.random() * 600),
          errorRate: Math.random() * 6,
          lastCheck: services.voiceAI.lastChecked
        },
        {
          name: 'AI Collab',
          status: services.aiCollab.status,
          responseTime: services.aiCollab.responseTime || 0,
          requestCount: Math.floor(Math.random() * 300),
          errorRate: Math.random() * 1,
          lastCheck: services.aiCollab.lastChecked
        }
      ]
      
      setServiceMetrics(metrics)

      // Generate alerts for high error rates or response times
      const newAlerts = metrics
        .filter(m => m.errorRate > 4 || m.responseTime > 5000)
        .map(m => ({
          id: `${m.name}-${Date.now()}`,
          type: m.errorRate > 4 ? 'error-rate' : 'response-time',
          service: m.name,
          message: m.errorRate > 4 
            ? `High error rate: ${m.errorRate.toFixed(1)}%`
            : `High response time: ${m.responseTime}ms`,
          timestamp: new Date(),
          severity: m.errorRate > 4 ? 'critical' : 'warning'
        }))
      
      setAlerts(prev => [...newAlerts, ...prev.slice(0, 10)])
    }, 5000) // Update every 5 seconds

    return () => clearInterval(interval)
  }, [services])

  const handleRefresh = async () => {
    setIsRefreshing(true)
    await refreshAllServices()
    setIsRefreshing(false)
  }

  const formatUptime = (ms: number) => {
    const days = Math.floor(ms / (24 * 60 * 60 * 1000))
    const hours = Math.floor((ms % (24 * 60 * 60 * 1000)) / (60 * 60 * 1000))
    return `${days}d ${hours}h`
  }

  const getMetricColor = (value: number, thresholds: [number, number]) => {
    if (value < thresholds[0]) return 'text-green-600'
    if (value < thresholds[1]) return 'text-yellow-600' 
    return 'text-red-600'
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'online': return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'offline': return <AlertTriangle className="h-4 w-4 text-red-500" />
      case 'error': return <AlertTriangle className="h-4 w-4 text-orange-500" />
      default: return <Clock className="h-4 w-4 text-gray-500" />
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'border-red-500 bg-red-50'
      case 'warning': return 'border-yellow-500 bg-yellow-50'
      case 'info': return 'border-blue-500 bg-blue-50'
      default: return 'border-gray-500 bg-gray-50'
    }
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">System Monitoring</h1>
          <p className="text-muted-foreground">
            Real-time monitoring and health metrics for AI services
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button 
            onClick={handleRefresh} 
            disabled={isRefreshing}
            variant="outline" 
            size="sm"
          >
            <RefreshCw className={`h-4 w-4 ${isRefreshing ? 'animate-spin' : ''}`} />
          </Button>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* System Metrics */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Server className="h-5 w-5" />
            System Resources
          </CardTitle>
          <CardDescription>Real-time system performance metrics</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-blue-500" />
                <span className="text-sm font-medium">CPU Usage</span>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between">
                  <span className={`text-lg font-bold ${getMetricColor(systemMetrics.cpu, [70, 90])}`}>
                    {systemMetrics.cpu.toFixed(1)}%
                  </span>
                  {systemMetrics.cpu > 80 ? 
                    <TrendingUp className="h-4 w-4 text-red-500" /> : 
                    <TrendingDown className="h-4 w-4 text-green-500" />
                  }
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full transition-all duration-500 ${
                      systemMetrics.cpu > 90 ? 'bg-red-500' :
                      systemMetrics.cpu > 70 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${Math.min(systemMetrics.cpu, 100)}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <HardDrive className="h-4 w-4 text-green-500" />
                <span className="text-sm font-medium">Memory</span>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between">
                  <span className={`text-lg font-bold ${getMetricColor(systemMetrics.memory, [70, 85])}`}>
                    {systemMetrics.memory.toFixed(1)}%
                  </span>
                  <span className="text-sm text-muted-foreground">16 GB</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full transition-all duration-500 ${
                      systemMetrics.memory > 85 ? 'bg-red-500' :
                      systemMetrics.memory > 70 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${Math.min(systemMetrics.memory, 100)}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <HardDrive className="h-4 w-4 text-purple-500" />
                <span className="text-sm font-medium">Disk Usage</span>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between">
                  <span className={`text-lg font-bold ${getMetricColor(systemMetrics.disk, [80, 90])}`}>
                    {systemMetrics.disk.toFixed(1)}%
                  </span>
                  <span className="text-sm text-muted-foreground">500 GB</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full transition-all duration-500 ${
                      systemMetrics.disk > 90 ? 'bg-red-500' :
                      systemMetrics.disk > 80 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${Math.min(systemMetrics.disk, 100)}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <Wifi className="h-4 w-4 text-orange-500" />
                <span className="text-sm font-medium">Network I/O</span>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between">
                  <span className="text-lg font-bold text-blue-600">
                    {systemMetrics.network.toFixed(1)} MB/s
                  </span>
                  <span className="text-sm text-muted-foreground">1 Gbps</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div 
                    className="bg-blue-500 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${Math.min(systemMetrics.network * 2, 100)}%` }}
                  />
                </div>
              </div>
            </div>
          </div>
          
          <div className="mt-6 pt-6 border-t flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Clock className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">
                System Uptime: {formatUptime(systemMetrics.uptime)}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <Zap className="h-4 w-4 text-green-500" />
              <span className="text-sm text-green-600 font-medium">System Healthy</span>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Service Status */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Service Health
            </CardTitle>
            <CardDescription>Current status and performance of AI services</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {serviceMetrics.map((service) => (
                <div key={service.name} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    {getStatusIcon(service.status)}
                    <div>
                      <h4 className="font-medium">{service.name}</h4>
                      <p className="text-xs text-muted-foreground">
                        Last check: {service.lastCheck.toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="flex items-center gap-4 text-sm">
                      <div>
                        <span className="text-muted-foreground">Response:</span>
                        <span className={`ml-1 font-medium ${
                          service.responseTime > 5000 ? 'text-red-600' :
                          service.responseTime > 2000 ? 'text-yellow-600' : 'text-green-600'
                        }`}>
                          {service.responseTime > 0 ? `${service.responseTime}ms` : 'N/A'}
                        </span>
                      </div>
                      <div>
                        <span className="text-muted-foreground">Errors:</span>
                        <span className={`ml-1 font-medium ${
                          service.errorRate > 5 ? 'text-red-600' :
                          service.errorRate > 2 ? 'text-yellow-600' : 'text-green-600'
                        }`}>
                          {service.errorRate.toFixed(1)}%
                        </span>
                      </div>
                    </div>
                    <div className="text-xs text-muted-foreground mt-1">
                      {service.requestCount} requests
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Alerts & Notifications */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5" />
              Alerts & Notifications
            </CardTitle>
            <CardDescription>Recent system alerts and warnings</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {alerts.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">
                  <CheckCircle className="h-8 w-8 mx-auto mb-2 text-green-500" />
                  <p>No active alerts</p>
                  <p className="text-xs">All systems operating normally</p>
                </div>
              ) : (
                alerts.slice(0, 6).map((alert) => (
                  <div 
                    key={alert.id} 
                    className={`p-3 border-l-4 rounded ${getSeverityColor(alert.severity)}`}
                  >
                    <div className="flex justify-between items-start">
                      <div>
                        <h4 className="font-medium text-sm">{alert.service}</h4>
                        <p className="text-sm text-muted-foreground">{alert.message}</p>
                      </div>
                      <span className="text-xs text-muted-foreground">
                        {alert.timestamp.toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
