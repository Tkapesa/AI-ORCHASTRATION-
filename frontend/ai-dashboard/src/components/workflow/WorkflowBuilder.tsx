import { Card, CardContent, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Plus, Play, Settings, Workflow } from 'lucide-react'

// Simple Badge component since it might not exist
const Badge = ({ children, variant = "default" }: { children: React.ReactNode, variant?: string }) => (
  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
    variant === "secondary" ? "bg-gray-100 text-gray-800" : "bg-blue-100 text-blue-800"
  }`}>
    {children}
  </span>
)

export function WorkflowBuilder() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Workflow Builder</h1>
          <p className="text-muted-foreground">
            Create and manage AI workflows by connecting multiple services
          </p>
        </div>
        <Button>
          <Plus className="w-4 h-4 mr-2" />
          New Workflow
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Sample Workflows */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center">
                <Workflow className="w-5 h-5 mr-2" />
                Story to Video
              </CardTitle>
              <Badge variant="secondary">Demo</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              Generate a story, create images, and produce an animated video
            </p>
            <div className="flex space-x-2">
              <Button size="sm" variant="outline">
                <Play className="w-4 h-4 mr-2" />
                Run
              </Button>
              <Button size="sm" variant="outline">
                <Settings className="w-4 h-4 mr-2" />
                Edit
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center">
                <Workflow className="w-5 h-5 mr-2" />
                Chat to Speech
              </CardTitle>
              <Badge variant="secondary">Demo</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              Character conversation with voice synthesis
            </p>
            <div className="flex space-x-2">
              <Button size="sm" variant="outline">
                <Play className="w-4 h-4 mr-2" />
                Run
              </Button>
              <Button size="sm" variant="outline">
                <Settings className="w-4 h-4 mr-2" />
                Edit
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center">
                <Workflow className="w-5 h-5 mr-2" />
                Multi-Agent Collab
              </CardTitle>
              <Badge variant="secondary">Demo</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              Coordinate multiple AI agents for complex tasks
            </p>
            <div className="flex space-x-2">
              <Button size="sm" variant="outline">
                <Play className="w-4 h-4 mr-2" />
                Run
              </Button>
              <Button size="sm" variant="outline">
                <Settings className="w-4 h-4 mr-2" />
                Edit
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Workflow Canvas Placeholder */}
      <Card className="min-h-[400px]">
        <CardHeader>
          <CardTitle>Workflow Canvas</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-64 border-2 border-dashed border-muted-foreground/25 rounded-lg">
            <div className="text-center">
              <Workflow className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
              <h3 className="text-lg font-semibold mb-2">Drag & Drop Workflow Builder</h3>
              <p className="text-muted-foreground">
                Connect AI services to create powerful workflows
              </p>
              <Button className="mt-4" variant="outline">
                Start Building
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
