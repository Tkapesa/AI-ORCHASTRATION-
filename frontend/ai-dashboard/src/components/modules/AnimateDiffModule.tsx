import React, { useState, useRef, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { 
  Play, 
  Download, 
  Upload, 
  Settings, 
  Film, 
  Clock, 
  Layers,
  RefreshCw,
  Save,
  Eye,
  Sliders,
  Video
} from 'lucide-react'
import { useAppStore } from '@/store'
import { api } from '@/lib/api'

interface AnimationSettings {
  baseImage: string | null
  prompt: string
  negativePrompt: string
  width: number
  height: number
  frames: number
  fps: number
  steps: number
  cfgScale: number
  seed: number
  motionModule: string
  controlNetType: string
}

export function AnimateDiffModule() {
  const { services } = useAppStore()
  const [settings, setSettings] = useState<AnimationSettings>({
    baseImage: null,
    prompt: '',
    negativePrompt: '',
    width: 512,
    height: 512,
    frames: 16,
    fps: 8,
    steps: 20,
    cfgScale: 7.5,
    seed: -1,
    motionModule: 'mm_sd_v14.ckpt',
    controlNetType: 'none'
  })
  const [generating, setGenerating] = useState(false)
  const [generatedVideo, setGeneratedVideo] = useState<string | null>(null)
  const [animationHistory, setAnimationHistory] = useState<any[]>([])
  const [progress, setProgress] = useState(0)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const isServiceOnline = services.animateDiff.status === 'online'

  const handleGenerate = async () => {
    if (!isServiceOnline || !settings.prompt.trim()) return
    
    setGenerating(true)
    setProgress(0)
    
    try {
      const response = await api.animateDiff.generateVideo({
        prompt: settings.prompt,
        negative_prompt: settings.negativePrompt,
        width: settings.width,
        height: settings.height,
        frames: settings.frames,
        fps: settings.fps,
        steps: settings.steps,
        cfg_scale: settings.cfgScale,
        seed: settings.seed === -1 ? Math.floor(Math.random() * 1000000) : settings.seed,
        motion_module: settings.motionModule,
        base_image: settings.baseImage
      })
      
      // Handle different response formats
      let videoUrl = null
      if (response.video_url) {
        videoUrl = response.video_url
      } else if (response.video_path) {
        videoUrl = response.video_path
      } else if (response.output_path) {
        videoUrl = response.output_path
      } else if (typeof response === 'string') {
        videoUrl = response
      }
      
      if (videoUrl) {
        // Ensure full URL
        const fullVideoUrl = videoUrl.startsWith('http') 
          ? videoUrl 
          : `http://localhost:8000${videoUrl}`
          
        setGeneratedVideo(fullVideoUrl)
        setAnimationHistory(prev => [{
          id: Date.now(),
          video: fullVideoUrl,
          prompt: settings.prompt,
          timestamp: new Date(),
          settings: { ...settings },
          duration: settings.frames / settings.fps
        }, ...prev.slice(0, 9)])
      } else {
        console.warn('No video URL received in response:', response)
      }
    } catch (error) {
      console.error('Animation generation failed:', error)
    } finally {
      setGenerating(false)
      setProgress(0)
    }
  }

  const handleDownload = useCallback(() => {
    if (!generatedVideo) return
    
    const link = document.createElement('a')
    link.href = generatedVideo
    link.download = `animatediff-${Date.now()}.mp4`
    link.click()
  }, [generatedVideo])

  const handleImageUpload = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return
    
    const reader = new FileReader()
    reader.onload = (e) => {
      setSettings(prev => ({ ...prev, baseImage: e.target?.result as string }))
    }
    reader.readAsDataURL(file)
  }, [])

  const presetPrompts = [
    "A person walking through a bustling city street",
    "Ocean waves crashing on a rocky shore",
    "Clouds moving across a mountain landscape",
    "A cat playing with a ball of yarn",
    "Fire burning in a cozy fireplace"
  ]

  const motionModules = [
    "mm_sd_v14.ckpt",
    "mm_sd_v15.ckpt", 
    "mm_sdxl_v10.ckpt",
    "mm_sd_v14_v2.ckpt"
  ]

  const controlNetTypes = [
    "none",
    "openpose",
    "depth",
    "canny",
    "lineart",
    "softedge"
  ]

  const formatDuration = (seconds: number) => {
    return `${seconds.toFixed(1)}s`
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">AnimateDiff</h1>
          <p className="text-muted-foreground">
            Generate smooth animations and videos from text and images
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

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Generation Panel */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Film className="h-5 w-5" />
                Animation Settings
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Base Image Upload */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Base Image (Optional)</label>
                <div className="border-2 border-dashed rounded-lg p-4">
                  {settings.baseImage ? (
                    <div className="relative">
                      <img 
                        src={settings.baseImage} 
                        alt="Base" 
                        className="max-h-32 mx-auto rounded"
                      />
                      <Button
                        variant="destructive"
                        size="sm"
                        onClick={() => setSettings(prev => ({ ...prev, baseImage: null }))}
                        className="absolute top-2 right-2"
                      >
                        Remove
                      </Button>
                    </div>
                  ) : (
                    <div 
                      className="text-center cursor-pointer"
                      onClick={() => fileInputRef.current?.click()}
                    >
                      <Upload className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                      <p className="text-sm text-muted-foreground">
                        Click to upload base image
                      </p>
                    </div>
                  )}
                </div>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleImageUpload}
                />
              </div>

              {/* Prompt */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Animation Prompt</label>
                <textarea
                  value={settings.prompt}
                  onChange={(e) => setSettings(prev => ({ ...prev, prompt: e.target.value }))}
                  placeholder="Describe the animation you want to create..."
                  className="w-full min-h-[100px] p-3 rounded-md border bg-background resize-none"
                  disabled={!isServiceOnline}
                />
                
                {/* Quick Prompts */}
                <div className="flex flex-wrap gap-2">
                  {presetPrompts.map((prompt, index) => (
                    <Button
                      key={index}
                      variant="outline"
                      size="sm"
                      onClick={() => setSettings(prev => ({ ...prev, prompt }))}
                      disabled={!isServiceOnline}
                      className="text-xs"
                    >
                      {prompt.slice(0, 35)}...
                    </Button>
                  ))}
                </div>
              </div>

              {/* Negative Prompt */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Negative Prompt</label>
                <textarea
                  value={settings.negativePrompt}
                  onChange={(e) => setSettings(prev => ({ ...prev, negativePrompt: e.target.value }))}
                  placeholder="What to avoid in the animation..."
                  className="w-full min-h-[60px] p-3 rounded-md border bg-background resize-none"
                  disabled={!isServiceOnline}
                />
              </div>

              {/* Video Settings */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Frames: {settings.frames}</label>
                  <input
                    type="range"
                    min="8"
                    max="32"
                    value={settings.frames}
                    onChange={(e) => setSettings(prev => ({ ...prev, frames: parseInt(e.target.value) }))}
                    className="w-full"
                    disabled={!isServiceOnline}
                  />
                  <div className="text-xs text-muted-foreground">
                    Duration: {formatDuration(settings.frames / settings.fps)}
                  </div>
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium">FPS: {settings.fps}</label>
                  <input
                    type="range"
                    min="4"
                    max="24"
                    value={settings.fps}
                    onChange={(e) => setSettings(prev => ({ ...prev, fps: parseInt(e.target.value) }))}
                    className="w-full"
                    disabled={!isServiceOnline}
                  />
                </div>
              </div>

              {/* Resolution */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Width</label>
                  <select
                    value={settings.width}
                    onChange={(e) => setSettings(prev => ({ ...prev, width: parseInt(e.target.value) }))}
                    className="w-full p-2 rounded-md border bg-background"
                    disabled={!isServiceOnline}
                  >
                    <option value={256}>256px</option>
                    <option value={512}>512px</option>
                    <option value={768}>768px</option>
                  </select>
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium">Height</label>
                  <select
                    value={settings.height}
                    onChange={(e) => setSettings(prev => ({ ...prev, height: parseInt(e.target.value) }))}
                    className="w-full p-2 rounded-md border bg-background"
                    disabled={!isServiceOnline}
                  >
                    <option value={256}>256px</option>
                    <option value={512}>512px</option>
                    <option value={768}>768px</option>
                  </select>
                </div>
              </div>

              {/* Advanced Settings */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Motion Module</label>
                  <select
                    value={settings.motionModule}
                    onChange={(e) => setSettings(prev => ({ ...prev, motionModule: e.target.value }))}
                    className="w-full p-2 rounded-md border bg-background"
                    disabled={!isServiceOnline}
                  >
                    {motionModules.map(module => (
                      <option key={module} value={module}>{module}</option>
                    ))}
                  </select>
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium">ControlNet</label>
                  <select
                    value={settings.controlNetType}
                    onChange={(e) => setSettings(prev => ({ ...prev, controlNetType: e.target.value }))}
                    className="w-full p-2 rounded-md border bg-background"
                    disabled={!isServiceOnline}
                  >
                    {controlNetTypes.map(type => (
                      <option key={type} value={type}>
                        {type === 'none' ? 'None' : type.charAt(0).toUpperCase() + type.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Generation Progress */}
              {generating && (
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Generating animation...</span>
                    <span>{Math.round(progress)}%</span>
                  </div>
                  <div className="w-full bg-muted rounded-full h-2">
                    <div 
                      className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex gap-3 pt-4">
                <Button 
                  onClick={handleGenerate}
                  disabled={!isServiceOnline || !settings.prompt.trim() || generating}
                  className="flex-1"
                  variant="ai"
                >
                  {generating ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Play className="h-4 w-4 mr-2" />
                      Generate Animation
                    </>
                  )}
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Generated Video Display */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <Video className="h-5 w-5" />
                  Generated Animation
                </span>
                {generatedVideo && (
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={handleDownload}>
                      <Download className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm">
                      <Save className="h-4 w-4" />
                    </Button>
                  </div>
                )}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="aspect-video bg-muted rounded-lg flex items-center justify-center overflow-hidden">
                {generatedVideo ? (
                  <video 
                    src={generatedVideo} 
                    controls 
                    className="w-full h-full object-contain"
                    loop
                  >
                    Your browser does not support the video tag.
                  </video>
                ) : (
                  <div className="text-center text-muted-foreground">
                    <Film className="h-12 w-12 mx-auto mb-2 opacity-50" />
                    <p>Generated animation will appear here</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* History and Controls */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Layers className="h-5 w-5" />
                Quick Controls
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <Sliders className="h-4 w-4 mr-2" />
                Motion Presets
              </Button>
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <Eye className="h-4 w-4 mr-2" />
                Style Transfer
              </Button>
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <Clock className="h-4 w-4 mr-2" />
                Timeline Editor
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Animation History</CardTitle>
              <CardDescription>Your recent animations</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {animationHistory.length === 0 ? (
                  <p className="text-sm text-muted-foreground text-center py-4">
                    No animations yet
                  </p>
                ) : (
                  animationHistory.map((item) => (
                    <div 
                      key={item.id} 
                      className="flex gap-3 p-3 rounded-lg border cursor-pointer hover:bg-muted/50 transition-colors"
                      onClick={() => setGeneratedVideo(item.video)}
                    >
                      <div className="w-16 h-12 bg-muted rounded flex items-center justify-center">
                        <Film className="h-6 w-6 text-muted-foreground" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate">{item.prompt}</p>
                        <div className="flex justify-between items-center">
                          <p className="text-xs text-muted-foreground">
                            {item.timestamp.toLocaleTimeString()}
                          </p>
                          <span className="text-xs bg-muted px-2 py-1 rounded">
                            {formatDuration(item.duration)}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
