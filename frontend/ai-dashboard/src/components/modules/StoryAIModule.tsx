import { useState, useRef, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Input } from '../ui/input'
import { Textarea } from '../ui/textarea'
import { 
  PenTool, 
  BookOpen, 
  Sparkles, 
  Save, 
  Download, 
  RefreshCw,
  Settings,
  FileText,
  Lightbulb,
  Edit3,
  Copy,
  Trash2
} from 'lucide-react'
import { useAppStore } from '@/store'
import { api } from '@/lib/api'

interface StorySettings {
  genre: string
  length: 'short' | 'medium' | 'long' | 'novel'
  style: string
  prompt: string
  characters: string[]
  setting: string
  tone: string
  perspective: 'first' | 'second' | 'third'
}

export function StoryAIModule() {
  const { services } = useAppStore()
  const [settings, setSettings] = useState<StorySettings>({
    genre: 'fantasy',
    length: 'medium',
    style: 'narrative',
    prompt: '',
    characters: [],
    setting: '',
    tone: 'adventurous',
    perspective: 'third'
  })
  const [generating, setGenerating] = useState(false)
  const [generatedStory, setGeneratedStory] = useState<string>('')
  const [storyHistory, setStoryHistory] = useState<any[]>([])
  const [currentChapter, setCurrentChapter] = useState(1)
  const [wordCount, setWordCount] = useState(0)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // For working services (Story AI), enable if healthy or loading
  const isServiceOnline = services.storyAI.status === 'online' || services.storyAI.status === 'loading'

  const handleGenerate = async () => {
    if (!isServiceOnline || !settings.prompt.trim()) return
    
    setGenerating(true)
    try {
      const response = await api.storyAI.generateStory({
        prompt: settings.prompt,
        genre: settings.genre,
        length: settings.length,
        style: settings.style,
        setting: settings.setting,
        tone: settings.tone,
        perspective: settings.perspective,
        characters: settings.characters
      })
      
      // Handle different response formats
      let storyText = ''
      let storyTitle = 'Untitled Story'
      
      if (typeof response === 'string') {
        storyText = response
      } else if (response.story) {
        storyText = response.story
        storyTitle = response.title || storyTitle
      } else if (response.text) {
        storyText = response.text
        storyTitle = response.title || storyTitle
      } else if (response.content) {
        storyText = response.content
        storyTitle = response.title || storyTitle
      }
      
      if (storyText) {
        setGeneratedStory(storyText)
        setWordCount(storyText.split(' ').length)
        setStoryHistory(prev => [{
          id: Date.now(),
          title: storyTitle,
          story: storyText,
          prompt: settings.prompt,
          timestamp: new Date(),
          settings: { ...settings },
          wordCount: storyText.split(' ').length
        }, ...prev.slice(0, 9)])
      } else {
        console.warn('No story content received in response:', response)
      }
    } catch (error) {
      console.error('Story generation failed:', error)
    } finally {
      setGenerating(false)
    }
  }

  const handleContinueStory = async () => {
    if (!isServiceOnline || !generatedStory) return
    
    setGenerating(true)
    try {
      const response = await api.storyAI.continueStory({
        current_story: generatedStory,
        direction: 'continue',
        length: 'medium'
      })
      
      // Handle different response formats
      let continuationText = ''
      
      if (typeof response === 'string') {
        continuationText = response
      } else if (response.continuation) {
        continuationText = response.continuation
      } else if (response.story) {
        continuationText = response.story
      } else if (response.text) {
        continuationText = response.text
      } else if (response.content) {
        continuationText = response.content
      }
      
      if (continuationText) {
        const newStory = generatedStory + '\n\n' + continuationText
        setGeneratedStory(newStory)
        setWordCount(newStory.split(' ').length)
        setCurrentChapter(prev => prev + 1)
      } else {
        console.warn('No continuation content received in response:', response)
      }
    } catch (error) {
      console.error('Story continuation failed:', error)
    } finally {
      setGenerating(false)
    }
  }

  const handleDownload = useCallback(() => {
    if (!generatedStory) return
    
    const blob = new Blob([generatedStory], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `story-${Date.now()}.txt`
    link.click()
    URL.revokeObjectURL(url)
  }, [generatedStory])

  const addCharacter = () => {
    const character = prompt('Enter character name:')
    if (character && !settings.characters.includes(character)) {
      setSettings(prev => ({
        ...prev,
        characters: [...prev.characters, character]
      }))
    }
  }

  const removeCharacter = (index: number) => {
    setSettings(prev => ({
      ...prev,
      characters: prev.characters.filter((_, i) => i !== index)
    }))
  }

  const genres = [
    'fantasy', 'sci-fi', 'mystery', 'romance', 'thriller', 
    'horror', 'adventure', 'drama', 'comedy', 'historical'
  ]

  const styles = [
    'narrative', 'descriptive', 'dialogue-heavy', 'stream-of-consciousness',
    'minimalist', 'gothic', 'lyrical', 'journalistic'
  ]

  const tones = [
    'adventurous', 'mysterious', 'romantic', 'dark', 'humorous',
    'serious', 'whimsical', 'suspenseful', 'melancholic', 'uplifting'
  ]

  const storyPrompts = [
    "A person discovers they can see other people's memories when touching objects",
    "In a world where emotions are illegal, someone starts feeling again",
    "A time traveler gets stuck in the past and must find a way home",
    "Two rival kingdoms must unite to face an ancient evil",
    "A detective investigates crimes that haven't happened yet"
  ]

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Story AI</h1>
          <p className="text-muted-foreground">
            Create compelling narratives and creative writing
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
        {/* Story Settings */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <PenTool className="h-5 w-5" />
                Story Settings
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Story Prompt */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Story Prompt</label>
                <Textarea
                  value={settings.prompt}
                  onChange={(e) => setSettings(prev => ({ ...prev, prompt: e.target.value }))}
                  placeholder="Enter your story idea or prompt..."
                  className="w-full min-h-[100px] resize-none"
                  disabled={!isServiceOnline}
                />
                
                {/* Quick Prompts */}
                <div className="space-y-2">
                  <label className="text-xs font-medium text-muted-foreground">Quick Prompts</label>
                  {storyPrompts.map((prompt, index) => (
                    <Button
                      key={index}
                      variant="outline"
                      size="sm"
                      onClick={() => setSettings(prev => ({ ...prev, prompt }))}
                      disabled={!isServiceOnline}
                      className="w-full text-left text-xs h-auto p-2 whitespace-normal"
                    >
                      {prompt}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Genre */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Genre</label>
                <select
                  value={settings.genre}
                  onChange={(e) => setSettings(prev => ({ ...prev, genre: e.target.value }))}
                  className="w-full p-2 rounded-md border bg-background"
                  disabled={!isServiceOnline}
                >
                  {genres.map(genre => (
                    <option key={genre} value={genre}>
                      {genre.charAt(0).toUpperCase() + genre.slice(1)}
                    </option>
                  ))}
                </select>
              </div>

              {/* Length */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Length</label>
                <select
                  value={settings.length}
                  onChange={(e) => setSettings(prev => ({ ...prev, length: e.target.value as any }))}
                  className="w-full p-2 rounded-md border bg-background"
                  disabled={!isServiceOnline}
                >
                  <option value="short">Short (500-1000 words)</option>
                  <option value="medium">Medium (1000-2500 words)</option>
                  <option value="long">Long (2500-5000 words)</option>
                  <option value="novel">Novel Chapter (5000+ words)</option>
                </select>
              </div>

              {/* Style */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Writing Style</label>
                <select
                  value={settings.style}
                  onChange={(e) => setSettings(prev => ({ ...prev, style: e.target.value }))}
                  className="w-full p-2 rounded-md border bg-background"
                  disabled={!isServiceOnline}
                >
                  {styles.map(style => (
                    <option key={style} value={style}>
                      {style.split('-').map(word => 
                        word.charAt(0).toUpperCase() + word.slice(1)
                      ).join(' ')}
                    </option>
                  ))}
                </select>
              </div>

              {/* Tone */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Tone</label>
                <select
                  value={settings.tone}
                  onChange={(e) => setSettings(prev => ({ ...prev, tone: e.target.value }))}
                  className="w-full p-2 rounded-md border bg-background"
                  disabled={!isServiceOnline}
                >
                  {tones.map(tone => (
                    <option key={tone} value={tone}>
                      {tone.charAt(0).toUpperCase() + tone.slice(1)}
                    </option>
                  ))}
                </select>
              </div>

              {/* Perspective */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Perspective</label>
                <select
                  value={settings.perspective}
                  onChange={(e) => setSettings(prev => ({ ...prev, perspective: e.target.value as any }))}
                  className="w-full p-2 rounded-md border bg-background"
                  disabled={!isServiceOnline}
                >
                  <option value="first">First Person (I, me)</option>
                  <option value="second">Second Person (You)</option>
                  <option value="third">Third Person (He, she, they)</option>
                </select>
              </div>

              {/* Setting */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Setting</label>
                <Input
                  type="text"
                  value={settings.setting}
                  onChange={(e) => setSettings(prev => ({ ...prev, setting: e.target.value }))}
                  placeholder="e.g., Medieval castle, Modern city, Space station..."
                  disabled={!isServiceOnline}
                />
              </div>

              {/* Characters */}
              <div className="space-y-2">
                <label className="text-sm font-medium">Characters</label>
                <div className="space-y-2">
                  {settings.characters.map((character, index) => (
                    <div key={index} className="flex items-center gap-2">
                      <span className="flex-1 text-sm bg-muted px-2 py-1 rounded">
                        {character}
                      </span>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => removeCharacter(index)}
                      >
                        <Trash2 className="h-3 w-3" />
                      </Button>
                    </div>
                  ))}
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={addCharacter}
                    className="w-full"
                    disabled={!isServiceOnline}
                  >
                    Add Character
                  </Button>
                </div>
              </div>

              {/* Generate Button */}
              <Button 
                onClick={handleGenerate}
                disabled={!isServiceOnline || !settings.prompt.trim() || generating}
                className="w-full"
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
                    Generate Story
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Story Editor */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <BookOpen className="h-5 w-5" />
                  Story Editor
                  {wordCount > 0 && (
                    <span className="text-sm font-normal text-muted-foreground">
                      ({wordCount} words, Chapter {currentChapter})
                    </span>
                  )}
                </span>
                {generatedStory && (
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={() => navigator.clipboard.writeText(generatedStory)}>
                      <Copy className="h-4 w-4" />
                    </Button>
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
              <div className="space-y-4">
                <Textarea
                  ref={textareaRef}
                  value={generatedStory}
                  onChange={(e) => {
                    setGeneratedStory(e.target.value)
                    setWordCount(e.target.value.split(' ').length)
                  }}
                  placeholder="Your generated story will appear here. You can edit it directly."
                  className="w-full min-h-[400px] resize-none font-serif text-sm leading-relaxed"
                  disabled={!isServiceOnline}
                />
                
                {generatedStory && (
                  <div className="flex gap-3">
                    <Button
                      onClick={handleContinueStory}
                      disabled={!isServiceOnline || generating}
                      variant="outline"
                    >
                      {generating ? (
                        <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      ) : (
                        <Edit3 className="h-4 w-4 mr-2" />
                      )}
                      Continue Story
                    </Button>
                    
                    <Button variant="outline" disabled={!isServiceOnline}>
                      <Lightbulb className="h-4 w-4 mr-2" />
                      Suggest Improvements
                    </Button>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Story History */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5" />
                Story History
              </CardTitle>
              <CardDescription>Your recent stories and drafts</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {storyHistory.length === 0 ? (
                  <p className="text-sm text-muted-foreground text-center py-4">
                    No stories generated yet
                  </p>
                ) : (
                  storyHistory.map((item) => (
                    <div 
                      key={item.id} 
                      className="p-4 rounded-lg border cursor-pointer hover:bg-muted/50 transition-colors"
                      onClick={() => setGeneratedStory(item.story)}
                    >
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-medium">{item.title}</h4>
                        <span className="text-xs text-muted-foreground">
                          {item.wordCount} words
                        </span>
                      </div>
                      <p className="text-sm text-muted-foreground mb-2 line-clamp-2">
                        {item.story.slice(0, 150)}...
                      </p>
                      <div className="flex justify-between items-center text-xs text-muted-foreground">
                        <span>{item.settings.genre} • {item.settings.tone}</span>
                        <span>{item.timestamp.toLocaleDateString()}</span>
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
