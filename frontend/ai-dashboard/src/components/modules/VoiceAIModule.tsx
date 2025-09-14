import React, { useState, useRef } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Input } from '../ui/input'
import { Textarea } from '../ui/textarea'
import { 
  Mic, 
  Volume2, 
  Download, 
  Upload, 
  Settings, 
  Play,
  Pause,
  RefreshCw,
  Music,
  User,
  FileAudio,
  Clock
} from 'lucide-react'
import { useAppStore } from '@/store'
import { api, voiceAIAPI } from '@/lib/api'

interface VoiceSettings {
  text: string
  voice: string
  speed: number
  pitch: number
  volume: number
  language: string
  emotion: string
  style: string
}

interface VoiceCloneSettings {
  referenceAudio: File | null
  targetText: string
  similarity: number
  stability: number
  clarity: number
}

export function VoiceAIModule() {
  const { services } = useAppStore()
  const [settings, setSettings] = useState<VoiceSettings>({
    text: '',
    voice: 'en_female_1',
    speed: 1.0,
    pitch: 1.0,
    volume: 1.0,
    language: 'en',
    emotion: 'neutral',
    style: 'conversational'
  })
  const [cloneSettings, setCloneSettings] = useState<VoiceCloneSettings>({
    referenceAudio: null,
    targetText: '',
    similarity: 0.8,
    stability: 0.6,
    clarity: 0.7
  })
  const [generating, setGenerating] = useState(false)
  const [isPlaying, setIsPlaying] = useState(false)
  const [generatedAudio, setGeneratedAudio] = useState<string | null>(null)
  const [audioHistory, setAudioHistory] = useState<any[]>([])
  const [activeTab, setActiveTab] = useState<'tts' | 'clone'>('tts')
  const audioRef = useRef<HTMLAudioElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const isServiceOnline = services.voiceAI.status === 'online'

  const handleTextToSpeech = async () => {
    if (!isServiceOnline || !settings.text.trim()) return
    
    setGenerating(true)
    try {
      const response = await api.voiceAI.generateSpeech({
        text: settings.text,
        voice: settings.voice,
        speed: settings.speed,
        pitch: settings.pitch,
        volume: settings.volume,
        language: settings.language,
        emotion: settings.emotion,
        style: settings.style
      })
      
      // Handle different response formats
      let audioUrl = null
      let duration = 0
      
      if (typeof response === 'string') {
        audioUrl = response
      } else if (response.audio_url) {
        audioUrl = response.audio_url
        duration = response.duration || 0
      } else if (response.audio_path) {
        audioUrl = response.audio_path
        duration = response.duration || 0
      } else if (response.file_path) {
        audioUrl = response.file_path
        duration = response.duration || 0
      }
      
      if (audioUrl) {
        // Ensure full URL
        const fullAudioUrl = audioUrl.startsWith('http') 
          ? audioUrl 
          : `http://localhost:8000${audioUrl}`
          
        setGeneratedAudio(fullAudioUrl)
        setAudioHistory(prev => [{
          id: Date.now(),
          type: 'tts',
          text: settings.text,
          voice: settings.voice,
          audio_path: fullAudioUrl,
          timestamp: new Date(),
          duration: duration
        }, ...prev.slice(0, 9)])
      } else {
        console.warn('No audio URL received in response:', response)
      }
    } catch (error) {
      console.error('TTS generation failed:', error)
    } finally {
      setGenerating(false)
    }
  }

  const handleVoiceClone = async () => {
    if (!isServiceOnline || !cloneSettings.referenceAudio || !cloneSettings.targetText.trim()) return
    
    setGenerating(true)
    try {
      // Use the voiceAIAPI instance which has the proper method signature
      const response = await voiceAIAPI.cloneVoice(
        cloneSettings.referenceAudio,
        'cloned_voice',
        cloneSettings.targetText,
        'en'
      )
      
      // Handle different response formats
      let audioUrl = null
      let duration = 0
      
      if (typeof response === 'string') {
        audioUrl = response
      } else if (response.audio_url) {
        audioUrl = response.audio_url
        duration = response.duration || 0
      } else if (response.audio_path) {
        audioUrl = response.audio_path
        duration = response.duration || 0
      } else if (response.file_path) {
        audioUrl = response.file_path
        duration = response.duration || 0
      }
      
      if (audioUrl) {
        // Ensure full URL
        const fullAudioUrl = audioUrl.startsWith('http') 
          ? audioUrl 
          : `http://localhost:8000${audioUrl}`
          
        setGeneratedAudio(fullAudioUrl)
        setAudioHistory(prev => [{
          id: Date.now(),
          type: 'clone',
          text: cloneSettings.targetText,
          voice: 'cloned',
          audio_path: fullAudioUrl,
          timestamp: new Date(),
          duration: duration
        }, ...prev.slice(0, 9)])
      } else {
        console.warn('No audio URL received in response:', response)
      }
    } catch (error) {
      console.error('Voice cloning failed:', error)
    } finally {
      setGenerating(false)
    }
  }

  const handlePlayAudio = (audioPath?: string) => {
    const audio = audioRef.current
    if (!audio) return
    
    if (audioPath) {
      audio.src = audioPath
    }
    
    if (isPlaying) {
      audio.pause()
      setIsPlaying(false)
    } else {
      audio.play()
      setIsPlaying(true)
    }
  }

  const handleDownload = (audioPath: string, filename: string) => {
    const link = document.createElement('a')
    link.href = audioPath
    link.download = filename
    link.click()
  }

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file && file.type.startsWith('audio/')) {
      setCloneSettings(prev => ({ ...prev, referenceAudio: file }))
    }
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const voices = [
    { id: 'en_female_1', name: 'Sarah (Female)', language: 'English' },
    { id: 'en_male_1', name: 'Alex (Male)', language: 'English' },
    { id: 'en_female_2', name: 'Emma (Female)', language: 'English' },
    { id: 'en_male_2', name: 'David (Male)', language: 'English' },
    { id: 'es_female_1', name: 'Maria (Female)', language: 'Spanish' },
    { id: 'fr_female_1', name: 'Sophie (Female)', language: 'French' },
    { id: 'de_male_1', name: 'Hans (Male)', language: 'German' }
  ]

  const emotions = ['neutral', 'happy', 'sad', 'angry', 'excited', 'calm', 'surprised']
  const styles = ['conversational', 'newscast', 'formal', 'casual', 'dramatic', 'whispering']

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Voice AI</h1>
          <p className="text-muted-foreground">
            Text-to-speech and voice cloning technology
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

      {/* Tab Navigation */}
      <div className="flex space-x-1 bg-muted p-1 rounded-lg w-fit">
        <Button
          variant={activeTab === 'tts' ? 'default' : 'ghost'}
          size="sm"
          onClick={() => setActiveTab('tts')}
        >
          <Volume2 className="h-4 w-4 mr-2" />
          Text-to-Speech
        </Button>
        <Button
          variant={activeTab === 'clone' ? 'default' : 'ghost'}
          size="sm"
          onClick={() => setActiveTab('clone')}
        >
          <User className="h-4 w-4 mr-2" />
          Voice Cloning
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Settings Panel */}
        <div className="lg:col-span-2 space-y-6">
          {activeTab === 'tts' ? (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Volume2 className="h-5 w-5" />
                  Text-to-Speech
                </CardTitle>
                <CardDescription>
                  Convert text to natural-sounding speech
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Text Input */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">Text to Speak</label>
                  <Textarea
                    value={settings.text}
                    onChange={(e) => setSettings(prev => ({ ...prev, text: e.target.value }))}
                    placeholder="Enter the text you want to convert to speech..."
                    className="w-full min-h-[120px] resize-none"
                    disabled={!isServiceOnline}
                  />
                  <div className="text-xs text-muted-foreground">
                    {settings.text.length} characters
                  </div>
                </div>

                {/* Voice Selection */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">Voice</label>
                  <select
                    value={settings.voice}
                    onChange={(e) => setSettings(prev => ({ ...prev, voice: e.target.value }))}
                    className="w-full p-2 rounded-md border bg-background"
                    disabled={!isServiceOnline}
                  >
                    {voices.map(voice => (
                      <option key={voice.id} value={voice.id}>
                        {voice.name} - {voice.language}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Language & Style */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Emotion</label>
                    <select
                      value={settings.emotion}
                      onChange={(e) => setSettings(prev => ({ ...prev, emotion: e.target.value }))}
                      className="w-full p-2 rounded-md border bg-background"
                      disabled={!isServiceOnline}
                    >
                      {emotions.map(emotion => (
                        <option key={emotion} value={emotion}>
                          {emotion.charAt(0).toUpperCase() + emotion.slice(1)}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Style</label>
                    <select
                      value={settings.style}
                      onChange={(e) => setSettings(prev => ({ ...prev, style: e.target.value }))}
                      className="w-full p-2 rounded-md border bg-background"
                      disabled={!isServiceOnline}
                    >
                      {styles.map(style => (
                        <option key={style} value={style}>
                          {style.charAt(0).toUpperCase() + style.slice(1)}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Voice Controls */}
                <div className="grid grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Speed: {settings.speed}</label>
                    <input
                      type="range"
                      min="0.5"
                      max="2"
                      step="0.1"
                      value={settings.speed}
                      onChange={(e) => setSettings(prev => ({ ...prev, speed: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Pitch: {settings.pitch}</label>
                    <input
                      type="range"
                      min="0.5"
                      max="2"
                      step="0.1"
                      value={settings.pitch}
                      onChange={(e) => setSettings(prev => ({ ...prev, pitch: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Volume: {settings.volume}</label>
                    <input
                      type="range"
                      min="0.1"
                      max="1"
                      step="0.1"
                      value={settings.volume}
                      onChange={(e) => setSettings(prev => ({ ...prev, volume: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                </div>

                {/* Generate Button */}
                <Button
                  onClick={handleTextToSpeech}
                  disabled={!isServiceOnline || !settings.text.trim() || generating}
                  className="w-full"
                  variant="ai"
                >
                  {generating ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Generating Speech...
                    </>
                  ) : (
                    <>
                      <Mic className="h-4 w-4 mr-2" />
                      Generate Speech
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <User className="h-5 w-5" />
                  Voice Cloning
                </CardTitle>
                <CardDescription>
                  Clone a voice from reference audio
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Reference Audio Upload */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">Reference Audio</label>
                  <div className="border-2 border-dashed rounded-lg p-6">
                    {cloneSettings.referenceAudio ? (
                      <div className="text-center">
                        <FileAudio className="h-8 w-8 mx-auto mb-2 text-green-500" />
                        <p className="text-sm font-medium">{cloneSettings.referenceAudio.name}</p>
                        <p className="text-xs text-muted-foreground">
                          {(cloneSettings.referenceAudio.size / 1024 / 1024).toFixed(1)} MB
                        </p>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setCloneSettings(prev => ({ ...prev, referenceAudio: null }))}
                          className="mt-2"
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
                          Click to upload reference audio (WAV, MP3)
                        </p>
                      </div>
                    )}
                  </div>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="audio/*"
                    className="hidden"
                    onChange={handleFileUpload}
                  />
                </div>

                {/* Target Text */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">Text to Clone</label>
                  <Textarea
                    value={cloneSettings.targetText}
                    onChange={(e) => setCloneSettings(prev => ({ ...prev, targetText: e.target.value }))}
                    placeholder="Enter the text you want the cloned voice to speak..."
                    className="w-full min-h-[100px] resize-none"
                    disabled={!isServiceOnline}
                  />
                </div>

                {/* Cloning Settings */}
                <div className="grid grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Similarity: {cloneSettings.similarity}</label>
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.1"
                      value={cloneSettings.similarity}
                      onChange={(e) => setCloneSettings(prev => ({ ...prev, similarity: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Stability: {cloneSettings.stability}</label>
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.1"
                      value={cloneSettings.stability}
                      onChange={(e) => setCloneSettings(prev => ({ ...prev, stability: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Clarity: {cloneSettings.clarity}</label>
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.1"
                      value={cloneSettings.clarity}
                      onChange={(e) => setCloneSettings(prev => ({ ...prev, clarity: parseFloat(e.target.value) }))}
                      className="w-full"
                      disabled={!isServiceOnline}
                    />
                  </div>
                </div>

                {/* Clone Button */}
                <Button
                  onClick={handleVoiceClone}
                  disabled={!isServiceOnline || !cloneSettings.referenceAudio || !cloneSettings.targetText.trim() || generating}
                  className="w-full"
                  variant="ai"
                >
                  {generating ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Cloning Voice...
                    </>
                  ) : (
                    <>
                      <User className="h-4 w-4 mr-2" />
                      Clone Voice
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Audio Player */}
          {generatedAudio && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Music className="h-5 w-5" />
                  Generated Audio
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <Button
                    onClick={() => handlePlayAudio()}
                    variant="outline"
                    size="lg"
                  >
                    {isPlaying ? <Pause className="h-5 w-5" /> : <Play className="h-5 w-5" />}
                  </Button>
                  <div className="flex-1">
                    <div className="w-full bg-muted rounded-full h-2">
                      <div className="bg-primary h-2 rounded-full w-1/3"></div>
                    </div>
                  </div>
                  <Button
                    onClick={() => handleDownload(generatedAudio, `voice-${Date.now()}.wav`)}
                    variant="outline"
                  >
                    <Download className="h-4 w-4" />
                  </Button>
                </div>
                <audio
                  ref={audioRef}
                  onEnded={() => setIsPlaying(false)}
                  onPlay={() => setIsPlaying(true)}
                  onPause={() => setIsPlaying(false)}
                />
              </CardContent>
            </Card>
          )}
        </div>

        {/* History Panel */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Audio History</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {audioHistory.length === 0 ? (
                  <p className="text-sm text-muted-foreground text-center py-4">
                    No audio generated yet
                  </p>
                ) : (
                  audioHistory.map((item) => (
                    <div 
                      key={item.id} 
                      className="p-3 rounded-lg border cursor-pointer hover:bg-muted/50 transition-colors"
                      onClick={() => handlePlayAudio(item.audio_path)}
                    >
                      <div className="flex items-start gap-3">
                        <div className="flex-shrink-0 mt-1">
                          <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                            item.type === 'tts' ? 'bg-blue-100' : 'bg-green-100'
                          }`}>
                            {item.type === 'tts' ? 
                              <Volume2 className="h-4 w-4 text-blue-600" /> : 
                              <User className="h-4 w-4 text-green-600" />
                            }
                          </div>
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium line-clamp-2">{item.text}</p>
                          <div className="flex justify-between items-center mt-1">
                            <span className="text-xs text-muted-foreground">{item.voice}</span>
                            <div className="flex items-center gap-2">
                              {item.duration > 0 && (
                                <span className="text-xs text-muted-foreground flex items-center gap-1">
                                  <Clock className="h-3 w-3" />
                                  {formatDuration(item.duration)}
                                </span>
                              )}
                            </div>
                          </div>
                          <p className="text-xs text-muted-foreground mt-1">
                            {item.timestamp.toLocaleDateString()}
                          </p>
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
