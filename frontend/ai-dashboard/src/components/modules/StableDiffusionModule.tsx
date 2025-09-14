import React, { useState, useRef, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Input } from '../ui/input'
import { Textarea } from '../ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select'
import { 
  Download, 
  Upload, 
  Settings, 
  Palette, 
  Sparkles, 
  Image as ImageIcon,
  RefreshCw,
  Save,
  Eye,
  Sliders,
  Wand2
} from 'lucide-react'
import { useAppStore } from '@/store'
import { api } from '@/lib/api'

interface GenerationSettings {
  prompt: string
  negativePrompt: string
  width: number
  height: number
  steps: number
  cfgScale: number
  seed: number
  sampler: string
  model: string
}

export function StableDiffusionModule() {
  const { services } = useAppStore()
  const [settings, setSettings] = useState<GenerationSettings>({
    prompt: '',
    negativePrompt: '',
    width: 512,
    height: 512,
    steps: 20,
    cfgScale: 7.5,
    seed: -1,
    sampler: 'DPM++ 2M Karras',
    model: 'v1-5-pruned-emaonly.ckpt'
  })
  const [generating, setGenerating] = useState(false)
  const [generatedImage, setGeneratedImage] = useState<string | null>(null)
  const [generatedImages, setGeneratedImages] = useState<any[]>([])
  const [imageHistory, setImageHistory] = useState<any[]>([])
  const [progress, setProgress] = useState(0)
  const [generationHistory, setGenerationHistory] = useState<any[]>([])
  const fileInputRef = useRef<HTMLInputElement>(null)

  const isServiceOnline = services.stableDiffusion.status === 'online'

  const handleGenerate = async () => {
    if (!isServiceOnline || !settings.prompt.trim()) return
    
    setGenerating(true)
    setProgress(0)
    
    try {
      // Start progress polling
      const progressInterval = setInterval(async () => {
        try {
          const progressResponse = await api.stableDiffusion.getProgress()
          if (progressResponse?.progress !== undefined) {
            setProgress(progressResponse.progress)
          }
        } catch (err) {
          // Progress polling error is non-critical
        }
      }, 1000)
      
      const response = await api.stableDiffusion.generateImage({
        prompt: settings.prompt,
        negative_prompt: settings.negativePrompt,
        width: settings.width,
        height: settings.height,
        num_inference_steps: settings.steps,
        guidance_scale: settings.cfgScale,
        seed: settings.seed === -1 ? Math.floor(Math.random() * 1000000) : settings.seed,
        sampler: settings.sampler,
        model: settings.model
      })
      
      clearInterval(progressInterval)
      setProgress(100)
      
      // Handle response - could be single image or array
      let imageUrls: string[] = []
      
      if (response.images && Array.isArray(response.images)) {
        imageUrls = response.images
      } else if (response.image) {
        imageUrls = [response.image]
      } else if (response.image_url) {
        imageUrls = [response.image_url]
      } else if (typeof response === 'string') {
        imageUrls = [response]
      }
      
      if (imageUrls.length > 0) {
        const newImages = imageUrls.map((imgUrl: string, index: number) => ({
          id: Date.now() + index,
          url: imgUrl.startsWith('http') ? imgUrl : `http://localhost:8000${imgUrl}`,
          prompt: settings.prompt,
          timestamp: new Date(),
          settings: { ...settings }
        }))
        
        setGeneratedImages(newImages)
        setGeneratedImage(newImages[0].url)
        setImageHistory(prev => [...newImages, ...prev.slice(0, 20 - newImages.length)])
        setGenerationHistory(prev => [...newImages, ...prev.slice(0, 20 - newImages.length)])
      } else {
        console.warn('No images received in response:', response)
      }
    } catch (error) {
      console.error('Image generation failed:', error)
      setGeneratedImages([])
    } finally {
      setGenerating(false)
      setProgress(0)
    }
  }

  const handleDownload = useCallback(() => {
    if (!generatedImage) return
    
    const link = document.createElement('a')
    link.href = generatedImage
    link.download = `sd-generation-${Date.now()}.png`
    link.click()
  }, [generatedImage])

  const handleFileUpload = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return
    
    const reader = new FileReader()
    reader.onload = (e) => {
      // Handle image upload for img2img
      console.log('Image uploaded:', e.target?.result)
    }
    reader.readAsDataURL(file)
  }, [])

  const presetPrompts = [
    "A beautiful landscape with mountains and a lake at sunset",
    "A cyberpunk city with neon lights and flying cars",
    "A portrait of a person in renaissance style",
    "An abstract digital art piece with vibrant colors",
    "A cozy coffee shop interior with warm lighting"
  ]

  const aspectRatios = [
    { name: "Square", width: 512, height: 512 },
    { name: "Portrait", width: 512, height: 768 },
    { name: "Landscape", width: 768, height: 512 },
    { name: "Widescreen", width: 1024, height: 576 }
  ]

  const samplers = [
    "Euler a", "Euler", "LMS", "Heun", "DPM2", "DPM2 a", 
    "DPM++ 2S a", "DPM++ 2M", "DPM++ 2M Karras", "PLMS", "DDIM"
  ]

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Stable Diffusion</h1>
          <p className="text-muted-foreground">
            Generate high-quality images from text descriptions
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
                <Wand2 className="h-5 w-5" />
                Generation Settings
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Prompt */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Prompt</label>
                <Textarea
                  value={settings.prompt}
                  onChange={(e) => setSettings(prev => ({ ...prev, prompt: e.target.value }))}
                  placeholder="Describe what you want to generate..."
                  className="w-full min-h-[100px] resize-none"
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
                      {prompt.slice(0, 30)}...
                    </Button>
                  ))}
                </div>
              </div>

              {/* Negative Prompt */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Negative Prompt</label>
                <Textarea
                  value={settings.negativePrompt}
                  onChange={(e) => setSettings(prev => ({ ...prev, negativePrompt: e.target.value }))}
                  placeholder="What to avoid in the generation..."
                  className="w-full min-h-[60px] resize-none"
                  disabled={!isServiceOnline}
                />
              </div>

              {/* Aspect Ratio */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Aspect Ratio</label>
                <div className="grid grid-cols-4 gap-2">
                  {aspectRatios.map((ratio) => (
                    <Button
                      key={ratio.name}
                      variant={settings.width === ratio.width && settings.height === ratio.height ? "default" : "outline"}
                      size="sm"
                      onClick={() => setSettings(prev => ({ 
                        ...prev, 
                        width: ratio.width, 
                        height: ratio.height 
                      }))}
                      disabled={!isServiceOnline}
                    >
                      {ratio.name}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Advanced Settings */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Steps: {settings.steps}</label>
                  <input
                    type="range"
                    min="10"
                    max="50"
                    value={settings.steps}
                    onChange={(e) => setSettings(prev => ({ ...prev, steps: parseInt(e.target.value) }))}
                    className="w-full"
                    disabled={!isServiceOnline}
                  />
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium">CFG Scale: {settings.cfgScale}</label>
                  <input
                    type="range"
                    min="1"
                    max="20"
                    step="0.5"
                    value={settings.cfgScale}
                    onChange={(e) => setSettings(prev => ({ ...prev, cfgScale: parseFloat(e.target.value) }))}
                    className="w-full"
                    disabled={!isServiceOnline}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Seed</label>
                  <Input
                    type="number"
                    value={settings.seed}
                    onChange={(e) => setSettings(prev => ({ ...prev, seed: parseInt(e.target.value) || -1 }))}
                    placeholder="Random (-1)"
                    disabled={!isServiceOnline}
                  />
                </div>
                
                <div className="space-y-2">
                  <label className="text-sm font-medium">Sampler</label>
                  <Select
                    value={settings.sampler}
                    onValueChange={(value) => setSettings(prev => ({ ...prev, sampler: value }))}
                    disabled={!isServiceOnline}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select sampler" />
                    </SelectTrigger>
                    <SelectContent>
                      {samplers.map(sampler => (
                        <SelectItem key={sampler} value={sampler}>{sampler}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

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
                      <Sparkles className="h-4 w-4 mr-2" />
                      Generate
                    </>
                  )}
                </Button>
                
                <Button
                  variant="outline"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={!isServiceOnline}
                >
                  <Upload className="h-4 w-4" />
                </Button>
                
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleFileUpload}
                />
              </div>
            </CardContent>
          </Card>

          {/* Generated Image Display */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <ImageIcon className="h-5 w-5" />
                  Generated Image
                </span>
                {generatedImage && (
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
              <div className="aspect-square bg-muted rounded-lg flex items-center justify-center overflow-hidden">
                {generatedImage ? (
                  <img 
                    src={generatedImage} 
                    alt="Generated" 
                    className="w-full h-full object-contain"
                  />
                ) : (
                  <div className="text-center text-muted-foreground">
                    <ImageIcon className="h-12 w-12 mx-auto mb-2 opacity-50" />
                    <p>Generated image will appear here</p>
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
                <Palette className="h-5 w-5" />
                Quick Controls
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <Sliders className="h-4 w-4 mr-2" />
                Model Settings
              </Button>
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <Eye className="h-4 w-4 mr-2" />
                Style Presets
              </Button>
              <Button variant="outline" className="w-full justify-start" disabled={!isServiceOnline}>
                <RefreshCw className="h-4 w-4 mr-2" />
                Random Prompt
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Generation History</CardTitle>
              <CardDescription>Your recent generations</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {imageHistory.length === 0 ? (
                  <p className="text-sm text-muted-foreground text-center py-4">
                    No generations yet
                  </p>
                ) : (
                  imageHistory.map((item) => (
                    <div 
                      key={item.id} 
                      className="flex gap-3 p-3 rounded-lg border cursor-pointer hover:bg-muted/50 transition-colors"
                      onClick={() => setGeneratedImage(item.url)}
                    >
                      <img 
                        src={item.url} 
                        alt="Generation" 
                        className="w-12 h-12 rounded object-cover"
                      />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate">{item.prompt}</p>
                        <p className="text-xs text-muted-foreground">
                          {item.timestamp.toLocaleTimeString()}
                        </p>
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
