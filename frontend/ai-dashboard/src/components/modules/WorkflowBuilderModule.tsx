import React, { useState, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { 
  Workflow as WorkflowIcon, 
  Plus, 
  Play, 
  Pause,
  Save, 
  Settings,
  Trash2,
  Copy,
  ArrowRight,
  Image as ImageIcon,
  MessageSquare,
  Volume2,
  FileText,
  Users,
  Zap
} from 'lucide-react'
import { useWorkflowStore, Workflow, WorkflowNode } from '@/store'

export function WorkflowBuilderModule() {
  const { workflows, createWorkflow, updateWorkflow, deleteWorkflow } = useWorkflowStore()
  const [selectedWorkflow, setSelectedWorkflow] = useState<Workflow | null>(null)
  const [draggedNode, setDraggedNode] = useState<any>(null)
  const [showNewWorkflowDialog, setShowNewWorkflowDialog] = useState(false)
  const [newWorkflowName, setNewWorkflowName] = useState('')

  const serviceNodes = [
    { type: 'stable-diffusion', label: 'Image Generation', icon: ImageIcon, color: 'bg-blue-100 text-blue-700' },
    { type: 'animatediff', label: 'Video Generation', icon: ImageIcon, color: 'bg-purple-100 text-purple-700' },
    { type: 'story-ai', label: 'Story Generation', icon: FileText, color: 'bg-green-100 text-green-700' },
    { type: 'character-chat', label: 'Character Chat', icon: MessageSquare, color: 'bg-orange-100 text-orange-700' },
    { type: 'voice-ai', label: 'Voice Synthesis', icon: Volume2, color: 'bg-red-100 text-red-700' },
    { type: 'ai-collab', label: 'Multi-AI', icon: Users, color: 'bg-yellow-100 text-yellow-700' }
  ]

  const utilityNodes = [
    { type: 'input', label: 'Input', icon: Zap, color: 'bg-gray-100 text-gray-700' },
    { type: 'output', label: 'Output', icon: Zap, color: 'bg-gray-100 text-gray-700' },
    { type: 'condition', label: 'Condition', icon: Zap, color: 'bg-indigo-100 text-indigo-700' },
    { type: 'loop', label: 'Loop', icon: Zap, color: 'bg-pink-100 text-pink-700' }
  ]

  const createNewWorkflow = () => {
    if (!newWorkflowName.trim()) return
    
    createWorkflow(newWorkflowName, '')
    setNewWorkflowName('')
    setShowNewWorkflowDialog(false)
  }

  const handleDragStart = (nodeType: any) => {
    setDraggedNode(nodeType)
  }

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    if (!draggedNode || !selectedWorkflow) return
    
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    
    const newNode: WorkflowNode = {
      id: Date.now().toString(),
      type: draggedNode.type === 'stable-diffusion' ? 'service' : draggedNode.type,
      service: draggedNode.type,
      label: draggedNode.label,
      position: { x, y },
      data: {},
      connections: []
    }
    
    const updatedWorkflow = {
      ...selectedWorkflow,
      nodes: [...selectedWorkflow.nodes, newNode]
    }
    
    updateWorkflow(updatedWorkflow)
    setSelectedWorkflow(updatedWorkflow)
    setDraggedNode(null)
  }, [draggedNode, selectedWorkflow, updateWorkflow])

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const removeNode = (nodeId: string) => {
    if (!selectedWorkflow) return
    
    const updatedWorkflow = {
      ...selectedWorkflow,
      nodes: selectedWorkflow.nodes.filter(node => node.id !== nodeId)
    }
    
    updateWorkflow(updatedWorkflow)
    setSelectedWorkflow(updatedWorkflow)
  }

  const runWorkflow = (workflow: Workflow) => {
    const updatedWorkflow = {
      ...workflow,
      status: 'active' as const,
      lastRun: new Date(),
      runCount: workflow.runCount + 1
    }
    
    updateWorkflow(updatedWorkflow)
    if (selectedWorkflow?.id === workflow.id) {
      setSelectedWorkflow(updatedWorkflow)
    }
    
    // Simulate workflow execution
    setTimeout(() => {
      const completedWorkflow = { ...updatedWorkflow, status: 'draft' as const }
      updateWorkflow(completedWorkflow)
      if (selectedWorkflow?.id === workflow.id) {
        setSelectedWorkflow(completedWorkflow)
      }
    }, 3000)
  }

  const duplicateWorkflow = (workflow: Workflow) => {
    const duplicate: Workflow = {
      ...workflow,
      id: Date.now().toString(),
      name: `${workflow.name} (Copy)`,
      status: 'draft',
      lastRun: undefined,
      runCount: 0
    }
    
    createWorkflow(duplicate.name, duplicate.description)
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Workflow Builder</h1>
          <p className="text-muted-foreground">
            Create and manage automated AI workflows
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button 
            onClick={() => setShowNewWorkflowDialog(true)}
            variant="ai"
          >
            <Plus className="h-4 w-4 mr-2" />
            New Workflow
          </Button>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Workflows List */}
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">My Workflows</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {workflows.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-4">
                  No workflows yet
                </p>
              ) : (
                workflows.map((workflow) => (
                  <div
                    key={workflow.id}
                    className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                      selectedWorkflow?.id === workflow.id 
                        ? 'bg-primary/10 border-primary' 
                        : 'hover:bg-muted/50'
                    }`}
                    onClick={() => setSelectedWorkflow(workflow)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1 min-w-0">
                        <h4 className="font-medium text-sm truncate">{workflow.name}</h4>
                        <div className="flex items-center gap-2 mt-1">
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            workflow.status === 'active' ? 'bg-green-100 text-green-700' :
                            workflow.status === 'paused' ? 'bg-yellow-100 text-yellow-700' :
                            'bg-gray-100 text-gray-700'
                          }`}>
                            {workflow.status}
                          </span>
                          <span className="text-xs text-muted-foreground">
                            {workflow.nodes.length} nodes
                          </span>
                        </div>
                      </div>
                      <div className="flex gap-1">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation()
                            runWorkflow(workflow)
                          }}
                          disabled={workflow.status === 'active'}
                        >
                          <Play className="h-3 w-3" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation()
                            duplicateWorkflow(workflow)
                          }}
                        >
                          <Copy className="h-3 w-3" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation()
                            deleteWorkflow(workflow.id)
                            if (selectedWorkflow?.id === workflow.id) {
                              setSelectedWorkflow(null)
                            }
                          }}
                        >
                          <Trash2 className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>

          {/* Node Palette */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">AI Services</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {serviceNodes.map((node) => (
                <div
                  key={node.type}
                  draggable
                  onDragStart={() => handleDragStart(node)}
                  className={`p-2 rounded cursor-move transition-colors hover:scale-105 ${node.color}`}
                >
                  <div className="flex items-center gap-2">
                    <node.icon className="h-4 w-4" />
                    <span className="text-sm font-medium">{node.label}</span>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Utilities</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {utilityNodes.map((node) => (
                <div
                  key={node.type}
                  draggable
                  onDragStart={() => handleDragStart(node)}
                  className={`p-2 rounded cursor-move transition-colors hover:scale-105 ${node.color}`}
                >
                  <div className="flex items-center gap-2">
                    <node.icon className="h-4 w-4" />
                    <span className="text-sm font-medium">{node.label}</span>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Workflow Canvas */}
        <div className="lg:col-span-3">
          {selectedWorkflow ? (
            <Card className="h-[600px]">
              <CardHeader className="border-b">
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>{selectedWorkflow.name}</CardTitle>
                    <CardDescription>
                      {selectedWorkflow.nodes.length} nodes • Last run: {
                        selectedWorkflow.lastRun 
                          ? selectedWorkflow.lastRun.toLocaleDateString()
                          : 'Never'
                      }
                    </CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => runWorkflow(selectedWorkflow)}
                      disabled={selectedWorkflow.status === 'active'}
                    >
                      {selectedWorkflow.status === 'active' ? (
                        <>
                          <Pause className="h-4 w-4 mr-2" />
                          Running...
                        </>
                      ) : (
                        <>
                          <Play className="h-4 w-4 mr-2" />
                          Run
                        </>
                      )}
                    </Button>
                    <Button variant="outline" size="sm">
                      <Save className="h-4 w-4 mr-2" />
                      Save
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="p-0 h-full">
                <div
                  className="w-full h-full relative bg-dot-pattern"
                  onDrop={handleDrop}
                  onDragOver={handleDragOver}
                >
                  {selectedWorkflow.nodes.length === 0 ? (
                    <div className="flex items-center justify-center h-full text-muted-foreground">
                      <div className="text-center">
                        <WorkflowIcon className="h-12 w-12 mx-auto mb-4 opacity-50" />
                        <p>Drag and drop nodes to build your workflow</p>
                        <p className="text-sm">Connect AI services to create automated pipelines</p>
                      </div>
                    </div>
                  ) : (
                    selectedWorkflow.nodes.map((node, index) => (
                      <div
                        key={node.id}
                        className="absolute bg-white border rounded-lg shadow-md p-3 min-w-[120px] cursor-pointer hover:shadow-lg transition-shadow"
                        style={{
                          left: node.position.x,
                          top: node.position.y,
                          transform: 'translate(-50%, -50%)'
                        }}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-sm font-medium">{node.label}</span>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => removeNode(node.id)}
                            className="h-6 w-6 p-0"
                          >
                            <Trash2 className="h-3 w-3" />
                          </Button>
                        </div>
                        
                        {/* Connection points */}
                        <div className="flex justify-between">
                          <div className="w-3 h-3 bg-blue-500 rounded-full -ml-6 mt-1"></div>
                          <div className="w-3 h-3 bg-green-500 rounded-full -mr-6 mt-1"></div>
                        </div>
                        
                        {/* Show connection lines */}
                        {index < selectedWorkflow.nodes.length - 1 && (
                          <div className="absolute left-full top-1/2 transform -translate-y-1/2">
                            <ArrowRight className="h-4 w-4 text-muted-foreground" />
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card className="h-[600px]">
              <CardContent className="flex items-center justify-center h-full">
                <div className="text-center text-muted-foreground">
                  <WorkflowIcon className="h-16 w-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg font-medium">No workflow selected</p>
                  <p>Choose a workflow from the sidebar or create a new one</p>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      {/* New Workflow Dialog */}
      {showNewWorkflowDialog && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <Card className="w-full max-w-md">
            <CardHeader>
              <CardTitle>Create New Workflow</CardTitle>
              <CardDescription>
                Give your workflow a descriptive name
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <input
                type="text"
                value={newWorkflowName}
                onChange={(e) => setNewWorkflowName(e.target.value)}
                placeholder="Enter workflow name..."
                className="w-full p-2 rounded-md border bg-background"
                autoFocus
              />
              <div className="flex gap-3">
                <Button 
                  onClick={createNewWorkflow}
                  disabled={!newWorkflowName.trim()}
                  className="flex-1"
                  variant="ai"
                >
                  Create
                </Button>
                <Button 
                  variant="outline" 
                  onClick={() => setShowNewWorkflowDialog(false)}
                  className="flex-1"
                >
                  Cancel
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
