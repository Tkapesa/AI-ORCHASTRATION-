import { create } from 'zustand'
import { devtools } from 'zustand/middleware'

// Service status types
export type ServiceStatus = 'online' | 'offline' | 'loading' | 'error'

export interface ServiceHealth {
  status: ServiceStatus
  lastChecked: Date
  responseTime?: number
  version?: string
  error?: string
}

export interface ServiceState {
  stableDiffusion: ServiceHealth
  animateDiff: ServiceHealth
  aiCollab: ServiceHealth
  storyAI: ServiceHealth
  characterChat: ServiceHealth
  voiceAI: ServiceHealth
}

// Main app store
interface AppState {
  // UI State
  theme: 'light' | 'dark'
  sidebarCollapsed: boolean
  activeModule: string
  loading: boolean
  
  // Service Health
  services: ServiceState
  
  // Actions
  setTheme: (theme: 'light' | 'dark') => void
  toggleSidebar: () => void
  setActiveModule: (module: string) => void
  setLoading: (loading: boolean) => void
  updateServiceHealth: (service: keyof ServiceState, health: ServiceHealth) => void
  refreshAllServices: () => Promise<void>
}

export const useAppStore = create<AppState>()(
  devtools(
    (set, get) => ({
      // Initial state
      theme: 'dark',
      sidebarCollapsed: false,
      activeModule: 'dashboard',
      loading: false,
      
      services: {
        stableDiffusion: { status: 'loading', lastChecked: new Date() },
        animateDiff: { status: 'loading', lastChecked: new Date() },
        aiCollab: { status: 'loading', lastChecked: new Date() },
        storyAI: { status: 'loading', lastChecked: new Date() },
        characterChat: { status: 'loading', lastChecked: new Date() },
        voiceAI: { status: 'loading', lastChecked: new Date() }
      },
      
      // Actions
      setTheme: (theme) => set({ theme }),
      
      toggleSidebar: () => set((state) => ({ 
        sidebarCollapsed: !state.sidebarCollapsed 
      })),
      
      setActiveModule: (module) => set({ activeModule: module }),
      
      setLoading: (loading) => set({ loading }),
      
      updateServiceHealth: (service, health) => set((state) => ({
        services: {
          ...state.services,
          [service]: health
        }
      })),
      
      refreshAllServices: async () => {
        set({ loading: true })
        
        const newServices = { ...get().services }
        
        // Direct service health checks
        const serviceChecks = [
          { name: 'stableDiffusion', port: 7860 },
          { name: 'animateDiff', port: 8083 },
          { name: 'aiCollab', port: 8084 },
          { name: 'storyAI', port: 8085 },
          { name: 'characterChat', port: 8086 },
          { name: 'voiceAI', port: 8087 }
        ]
        
        try {
          const healthPromises = serviceChecks.map(async (service) => {
            const startTime = Date.now()
            try {
              // Create a simple timeout without AbortSignal for better compatibility
              const timeoutPromise = new Promise((_, reject) => 
                setTimeout(() => reject(new Error('Timeout')), 5000)
              )
              
              const fetchPromise = fetch(`http://localhost:${service.port}/health`, {
                method: 'GET',
                cache: 'no-cache'
              })
              
              const response = await Promise.race([fetchPromise, timeoutPromise]) as Response
              const responseTime = Date.now() - startTime
              
              if (response.ok) {
                try {
                  const healthData = await response.json()
                  console.log(`✅ ${service.name} health check passed:`, healthData)
                  
                  return {
                    serviceName: service.name,
                    status: 'online' as ServiceStatus,
                    responseTime,
                    lastChecked: new Date(),
                    version: healthData.version || '1.0.0',
                    error: undefined
                  }
                } catch (jsonError) {
                  // If JSON parsing fails but response is OK, consider it online
                  console.log(`⚠️ ${service.name} responded but with invalid JSON, considering online`)
                  return {
                    serviceName: service.name,
                    status: 'online' as ServiceStatus,
                    responseTime,
                    lastChecked: new Date(),
                    version: '1.0.0',
                    error: undefined
                  }
                }
              } else {
                console.log(`❌ ${service.name} health check failed: HTTP ${response.status}`)
                return {
                  serviceName: service.name,
                  status: 'offline' as ServiceStatus,
                  responseTime,
                  lastChecked: new Date(),
                  error: `HTTP ${response.status}`
                }
              }
            } catch (error) {
              const responseTime = Date.now() - startTime
              console.log(`❌ ${service.name} health check error:`, error)
              return {
                serviceName: service.name,
                status: 'offline' as ServiceStatus,
                responseTime,
                lastChecked: new Date(),
                error: error instanceof Error ? error.message : 'Connection failed'
              }
            }
          })
          
          const results = await Promise.all(healthPromises)
          
          results.forEach(result => {
            newServices[result.serviceName as keyof ServiceState] = {
              status: result.status,
              lastChecked: result.lastChecked,
              responseTime: result.responseTime,
              version: result.version,
              error: result.error
            }
          })
          
          set({ services: newServices, loading: false })
          
        } catch (error) {
          console.error('Error refreshing services:', error)
          set({ loading: false })
        }
      }
    }),
    {
      name: 'ai-dashboard-store'
    }
  )
)

// Workflow store for the drag-and-drop builder
export interface WorkflowNode {
  id: string
  type: string
  position: { x: number; y: number }
  data: any
  inputs?: any[]
  outputs?: any[]
  service?: string
  label?: string
  connections?: string[]
}

export interface WorkflowEdge {
  id: string
  source: string
  target: string
  sourceHandle?: string
  targetHandle?: string
}

export interface Workflow {
  id: string
  name: string
  description: string
  nodes: WorkflowNode[]
  edges: WorkflowEdge[]
  isActive: boolean
  status: 'draft' | 'active' | 'paused'
  lastRun?: Date
  runCount: number
  createdAt: Date
  updatedAt: Date
}

interface WorkflowState {
  workflows: Workflow[]
  activeWorkflow: Workflow | null
  selectedNode: WorkflowNode | null
  isRunning: boolean
  
  // Actions
  createWorkflow: (name: string, description: string) => void
  deleteWorkflow: (id: string) => void
  setActiveWorkflow: (workflow: Workflow | null) => void
  updateWorkflow: (workflow: Workflow) => void
  addNode: (node: Omit<WorkflowNode, 'id'>) => void
  updateNode: (id: string, updates: Partial<WorkflowNode>) => void
  deleteNode: (id: string) => void
  addEdge: (edge: Omit<WorkflowEdge, 'id'>) => void
  deleteEdge: (id: string) => void
  setSelectedNode: (node: WorkflowNode | null) => void
  runWorkflow: () => Promise<void>
  stopWorkflow: () => void
}

export const useWorkflowStore = create<WorkflowState>()(
  devtools(
    (set, get) => ({
      workflows: [],
      activeWorkflow: null,
      selectedNode: null,
      isRunning: false,
      
      createWorkflow: (name, description) => {
        const newWorkflow: Workflow = {
          id: `workflow_${Date.now()}`,
          name,
          description,
          nodes: [],
          edges: [],
          isActive: false,
          status: 'draft',
          lastRun: undefined,
          runCount: 0,
          createdAt: new Date(),
          updatedAt: new Date()
        }
        
        set((state) => ({
          workflows: [...state.workflows, newWorkflow],
          activeWorkflow: newWorkflow
        }))
      },
      
      deleteWorkflow: (id) => set((state) => ({
        workflows: state.workflows.filter(w => w.id !== id),
        activeWorkflow: state.activeWorkflow?.id === id ? null : state.activeWorkflow
      })),
      
      setActiveWorkflow: (workflow) => set({ activeWorkflow: workflow }),
      
      updateWorkflow: (workflow) => set((state) => ({
        workflows: state.workflows.map(w => 
          w.id === workflow.id ? { ...workflow, updatedAt: new Date() } : w
        ),
        activeWorkflow: state.activeWorkflow?.id === workflow.id ? workflow : state.activeWorkflow
      })),
      
      addNode: (nodeData) => {
        const node: WorkflowNode = {
          ...nodeData,
          id: `node_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
        }
        
        const { activeWorkflow } = get()
        if (activeWorkflow) {
          const updatedWorkflow = {
            ...activeWorkflow,
            nodes: [...activeWorkflow.nodes, node],
            updatedAt: new Date()
          }
          get().updateWorkflow(updatedWorkflow)
        }
      },
      
      updateNode: (id, updates) => {
        const { activeWorkflow } = get()
        if (activeWorkflow) {
          const updatedWorkflow = {
            ...activeWorkflow,
            nodes: activeWorkflow.nodes.map(node =>
              node.id === id ? { ...node, ...updates } : node
            ),
            updatedAt: new Date()
          }
          get().updateWorkflow(updatedWorkflow)
        }
      },
      
      deleteNode: (id) => {
        const { activeWorkflow } = get()
        if (activeWorkflow) {
          const updatedWorkflow = {
            ...activeWorkflow,
            nodes: activeWorkflow.nodes.filter(node => node.id !== id),
            edges: activeWorkflow.edges.filter(edge => 
              edge.source !== id && edge.target !== id
            ),
            updatedAt: new Date()
          }
          get().updateWorkflow(updatedWorkflow)
          set({ selectedNode: null })
        }
      },
      
      addEdge: (edgeData) => {
        const edge: WorkflowEdge = {
          ...edgeData,
          id: `edge_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
        }
        
        const { activeWorkflow } = get()
        if (activeWorkflow) {
          const updatedWorkflow = {
            ...activeWorkflow,
            edges: [...activeWorkflow.edges, edge],
            updatedAt: new Date()
          }
          get().updateWorkflow(updatedWorkflow)
        }
      },
      
      deleteEdge: (id) => {
        const { activeWorkflow } = get()
        if (activeWorkflow) {
          const updatedWorkflow = {
            ...activeWorkflow,
            edges: activeWorkflow.edges.filter(edge => edge.id !== id),
            updatedAt: new Date()
          }
          get().updateWorkflow(updatedWorkflow)
        }
      },
      
      setSelectedNode: (node) => set({ selectedNode: node }),
      
      runWorkflow: async () => {
        set({ isRunning: true })
        try {
          // Implement workflow execution logic
          await new Promise(resolve => setTimeout(resolve, 2000)) // Simulate execution
        } finally {
          set({ isRunning: false })
        }
      },
      
      stopWorkflow: () => set({ isRunning: false })
    }),
    {
      name: 'workflow-store'
    }
  )
)
