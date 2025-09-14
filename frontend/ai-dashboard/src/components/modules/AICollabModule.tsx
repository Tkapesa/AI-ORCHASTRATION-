import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Input } from '../ui/input'
import { 
  Users, 
  Settings, 
  Plus, 
  Edit3, 
  Trash2,
  Eye,
  RefreshCw,
  Key,
  Globe,
  Shield,
  Activity
} from 'lucide-react'
import { useAppStore } from '@/store'

interface Account {
  id: string
  platform: string
  username: string
  status: 'active' | 'inactive' | 'error'
  lastSync: Date
  apiKey: string
  config: any
}

export function AICollabModule() {
  const { services } = useAppStore()
  const [accounts, setAccounts] = useState<Account[]>([
    {
      id: '1',
      platform: 'OpenAI',
      username: 'user@example.com',
      status: 'active',
      lastSync: new Date(),
      apiKey: 'sk-...',
      config: { model: 'gpt-4', maxTokens: 2000 }
    },
    {
      id: '2', 
      platform: 'Anthropic',
      username: 'user@example.com',
      status: 'active',
      lastSync: new Date(),
      apiKey: 'ant-...',
      config: { model: 'claude-3', maxTokens: 4000 }
    }
  ])
  const [showAddForm, setShowAddForm] = useState(false)
  const [newAccount, setNewAccount] = useState({
    platform: '',
    username: '',
    apiKey: '',
    config: {}
  })

  const isServiceOnline = services.aiCollab.status === 'online'

  const platforms = [
    { id: 'openai', name: 'OpenAI', icon: '🤖' },
    { id: 'anthropic', name: 'Anthropic', icon: '🧠' },
    { id: 'google', name: 'Google AI', icon: '🔍' },
    { id: 'huggingface', name: 'Hugging Face', icon: '🤗' },
    { id: 'replicate', name: 'Replicate', icon: '📋' },
    { id: 'cohere', name: 'Cohere', icon: '🌊' }
  ]

  const addAccount = () => {
    if (!newAccount.platform || !newAccount.apiKey) return
    
    const account: Account = {
      id: Date.now().toString(),
      platform: newAccount.platform,
      username: newAccount.username,
      status: 'inactive',
      lastSync: new Date(),
      apiKey: newAccount.apiKey,
      config: newAccount.config
    }
    
    setAccounts(prev => [...prev, account])
    setNewAccount({ platform: '', username: '', apiKey: '', config: {} })
    setShowAddForm(false)
  }

  const removeAccount = (id: string) => {
    setAccounts(prev => prev.filter(acc => acc.id !== id))
  }

  const toggleAccountStatus = (id: string) => {
    setAccounts(prev => prev.map(acc => 
      acc.id === id 
        ? { ...acc, status: acc.status === 'active' ? 'inactive' : 'active' }
        : acc
    ))
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-700'
      case 'inactive': return 'bg-gray-100 text-gray-700'
      case 'error': return 'bg-red-100 text-red-700'
      default: return 'bg-gray-100 text-gray-700'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'active': return <Activity className="h-4 w-4 text-green-500" />
      case 'inactive': return <Eye className="h-4 w-4 text-gray-500" />
      case 'error': return <Shield className="h-4 w-4 text-red-500" />
      default: return <Eye className="h-4 w-4 text-gray-500" />
    }
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">AI Collaboration Manager</h1>
          <p className="text-muted-foreground">
            Manage multiple AI service accounts and configurations
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className={`px-3 py-1 rounded-full text-xs font-medium ${
            isServiceOnline ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
          }`}>
            {isServiceOnline ? 'Online' : 'Offline'}
          </div>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Accounts</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{accounts.length}</div>
            <p className="text-xs text-muted-foreground">AI service accounts</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active</CardTitle>
            <Activity className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {accounts.filter(acc => acc.status === 'active').length}
            </div>
            <p className="text-xs text-muted-foreground">Currently active</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Platforms</CardTitle>
            <Globe className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {new Set(accounts.map(acc => acc.platform)).size}
            </div>
            <p className="text-xs text-muted-foreground">Different platforms</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Last Sync</CardTitle>
            <RefreshCw className="h-4 w-4 text-purple-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-purple-600">
              {accounts.length > 0 
                ? new Date(Math.max(...accounts.map(acc => acc.lastSync.getTime()))).toLocaleDateString()
                : 'Never'
              }
            </div>
            <p className="text-xs text-muted-foreground">Most recent sync</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Account Management */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <Users className="h-5 w-5" />
                  Connected Accounts
                </CardTitle>
                <Button 
                  onClick={() => setShowAddForm(true)} 
                  size="sm"
                  disabled={!isServiceOnline}
                  variant="ai"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Add Account
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {accounts.length === 0 ? (
                  <p className="text-center text-muted-foreground py-8">
                    No accounts connected yet. Add your first AI service account to get started.
                  </p>
                ) : (
                  accounts.map((account) => (
                    <div 
                      key={account.id} 
                      className="p-4 border rounded-lg space-y-3"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <div className="text-2xl">
                            {platforms.find(p => p.id === account.platform.toLowerCase())?.icon || '🔧'}
                          </div>
                          <div>
                            <h4 className="font-medium">{account.platform}</h4>
                            <p className="text-sm text-muted-foreground">{account.username}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <div className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(account.status)}`}>
                            {account.status}
                          </div>
                          {getStatusIcon(account.status)}
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <span className="text-muted-foreground">API Key:</span>
                          <p className="font-mono">{account.apiKey.slice(0, 8)}...</p>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Last Sync:</span>
                          <p>{account.lastSync.toLocaleString()}</p>
                        </div>
                      </div>

                      <div className="flex gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => toggleAccountStatus(account.id)}
                          disabled={!isServiceOnline}
                        >
                          {account.status === 'active' ? 'Deactivate' : 'Activate'}
                        </Button>
                        <Button variant="outline" size="sm" disabled={!isServiceOnline}>
                          <Edit3 className="h-4 w-4" />
                        </Button>
                        <Button 
                          variant="outline" 
                          size="sm"
                          onClick={() => removeAccount(account.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </CardContent>
          </Card>

          {/* Add Account Form */}
          {showAddForm && (
            <Card>
              <CardHeader>
                <CardTitle>Add New Account</CardTitle>
                <CardDescription>Connect a new AI service account</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Platform</label>
                  <select
                    value={newAccount.platform}
                    onChange={(e) => setNewAccount(prev => ({ ...prev, platform: e.target.value }))}
                    className="w-full p-2 rounded-md border bg-background"
                  >
                    <option value="">Select a platform</option>
                    {platforms.map(platform => (
                      <option key={platform.id} value={platform.name}>
                        {platform.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Username/Email</label>
                  <Input
                    type="text"
                    value={newAccount.username}
                    onChange={(e) => setNewAccount(prev => ({ ...prev, username: e.target.value }))}
                    placeholder="Enter your username or email"
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">API Key</label>
                  <Input
                    type="password"
                    value={newAccount.apiKey}
                    onChange={(e) => setNewAccount(prev => ({ ...prev, apiKey: e.target.value }))}
                    placeholder="Enter your API key"
                  />
                </div>

                <div className="flex gap-3">
                  <Button 
                    onClick={addAccount}
                    disabled={!newAccount.platform || !newAccount.apiKey}
                    variant="ai"
                  >
                    Add Account
                  </Button>
                  <Button 
                    variant="outline" 
                    onClick={() => setShowAddForm(false)}
                  >
                    Cancel
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Platform Guide */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Key className="h-5 w-5" />
                Platform Setup
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {platforms.map((platform) => (
                <div key={platform.id} className="p-3 border rounded-lg">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-lg">{platform.icon}</span>
                    <h4 className="font-medium">{platform.name}</h4>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    Visit {platform.name} dashboard to get your API key
                  </p>
                  <Button variant="outline" size="sm" className="mt-2">
                    <Globe className="h-3 w-3 mr-1" />
                    Get API Key
                  </Button>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Usage Guidelines</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div className="flex items-start gap-2">
                <Shield className="h-4 w-4 text-green-500 mt-0.5" />
                <div>
                  <p className="font-medium">Secure Storage</p>
                  <p className="text-muted-foreground text-xs">
                    API keys are encrypted and stored securely
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <Activity className="h-4 w-4 text-blue-500 mt-0.5" />
                <div>
                  <p className="font-medium">Auto-sync</p>
                  <p className="text-muted-foreground text-xs">
                    Accounts sync automatically every hour
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <RefreshCw className="h-4 w-4 text-purple-500 mt-0.5" />
                <div>
                  <p className="font-medium">Load Balancing</p>
                  <p className="text-muted-foreground text-xs">
                    Requests distributed across active accounts
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
