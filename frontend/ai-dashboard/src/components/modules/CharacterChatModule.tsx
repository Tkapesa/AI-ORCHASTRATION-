import React, { useState, useRef, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card'
import { Button } from '../ui/button'
import { Input } from '../ui/input'
import { 
  MessageCircle, 
  Send, 
  Bot, 
  User, 
  Settings, 
  Trash2,
  MoreVertical,
  Image as ImageIcon,
  Mic,
  Volume2
} from 'lucide-react'
import { useAppStore } from '@/store'
import { api } from '@/lib/api'

interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  emotion?: string
  avatar?: string
}

interface Character {
  id: string
  name: string
  personality: string
  background: string
  avatar: string
  greeting: string
  temperature: number
  maxTokens: number
}

export function CharacterChatModule() {
  const { services } = useAppStore()
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [inputMessage, setInputMessage] = useState('')
  const [selectedCharacter, setSelectedCharacter] = useState<Character | null>(null)
  const [isTyping, setIsTyping] = useState(false)
  const [chatSessions, setChatSessions] = useState<any[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  // For working services (Character Chat), enable if healthy or loading
  const isServiceOnline = services.characterChat.status === 'online' || services.characterChat.status === 'loading'

  // Default characters
  const defaultCharacters: Character[] = [
    {
      id: 'assistant',
      name: 'Luna',
      personality: 'Friendly, helpful, and creative AI assistant',
      background: 'A knowledgeable AI companion who loves to chat and help with various tasks',
      avatar: '🌙',
      greeting: 'Hello! I\'m Luna, your AI companion. How can I help you today?',
      temperature: 0.8,
      maxTokens: 500
    },
    {
      id: 'scholar',
      name: 'Professor Oak',
      personality: 'Wise, scholarly, and patient teacher',
      background: 'An experienced professor who enjoys sharing knowledge and answering questions',
      avatar: '🎓',
      greeting: 'Greetings, student! I\'m Professor Oak. What would you like to learn today?',
      temperature: 0.6,
      maxTokens: 600
    },
    {
      id: 'creative',
      name: 'Aria',
      personality: 'Artistic, imaginative, and emotionally expressive',
      background: 'A creative soul who loves art, music, and storytelling',
      avatar: '🎨',
      greeting: 'Hey there! I\'m Aria, and I love all things creative. Want to make something beautiful together?',
      temperature: 0.9,
      maxTokens: 400
    },
    {
      id: 'detective',
      name: 'Sherlock',
      personality: 'Analytical, observant, and logical',
      background: 'A brilliant detective who solves mysteries with keen observation and deduction',
      avatar: '🔍',
      greeting: 'Ah, a new case! I\'m Sherlock. What mystery shall we solve together?',
      temperature: 0.7,
      maxTokens: 500
    }
  ]

  useEffect(() => {
    if (selectedCharacter && messages.length === 0) {
      const greetingMessage: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: selectedCharacter.greeting,
        timestamp: new Date(),
        emotion: 'friendly'
      }
      setMessages([greetingMessage])
    }
  }, [selectedCharacter])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const sendMessage = async () => {
    if (!inputMessage.trim() || !selectedCharacter || !isServiceOnline) return
    
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: inputMessage.trim(),
      timestamp: new Date()
    }
    
    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsTyping(true)
    
    try {
      const response = await api.characterChat.sendMessage({
        message: userMessage.content,
        character_id: selectedCharacter.id,
        character_name: selectedCharacter.name,
        personality: selectedCharacter.personality,
        background: selectedCharacter.background,
        temperature: selectedCharacter.temperature,
        max_tokens: selectedCharacter.maxTokens,
        chat_history: messages.map(m => ({
          role: m.role,
          content: m.content
        }))
      })
      
      // Handle different response formats
      let replyText = ''
      let emotion = 'neutral'
      
      if (typeof response === 'string') {
        replyText = response
      } else if (response.reply) {
        replyText = response.reply
        emotion = response.emotion || 'neutral'
      } else if (response.message) {
        replyText = response.message
        emotion = response.emotion || 'neutral'
      } else if (response.response) {
        replyText = response.response
        emotion = response.emotion || 'neutral'
      } else if (response.content) {
        replyText = response.content
        emotion = response.emotion || 'neutral'
      }
      
      if (replyText) {
        const assistantMessage: ChatMessage = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: replyText,
          timestamp: new Date(),
          emotion: emotion
        }
        setMessages(prev => [...prev, assistantMessage])
      } else {
        console.warn('No reply content received in response:', response)
        // Fallback message
        const assistantMessage: ChatMessage = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: 'I received your message but had trouble formulating a response. Could you try rephrasing?',
          timestamp: new Date(),
          emotion: 'apologetic'
        }
        setMessages(prev => [...prev, assistantMessage])
      }
    } catch (error) {
      console.error('Failed to send message:', error)
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I\'m having trouble responding right now. Please try again.',
        timestamp: new Date(),
        emotion: 'apologetic'
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsTyping(false)
    }
  }

  const startNewChat = () => {
    if (messages.length > 1) {
      // Save current chat session
      setChatSessions(prev => [{
        id: Date.now(),
        character: selectedCharacter,
        messages: [...messages],
        timestamp: new Date()
      }, ...prev.slice(0, 9)])
    }
    setMessages([])
  }

  const loadChatSession = (session: any) => {
    setSelectedCharacter(session.character)
    setMessages(session.messages)
  }

  const getEmotionColor = (emotion?: string) => {
    switch (emotion) {
      case 'happy': return 'text-yellow-500'
      case 'sad': return 'text-blue-500'
      case 'excited': return 'text-orange-500'
      case 'friendly': return 'text-green-500'
      case 'apologetic': return 'text-red-500'
      default: return 'text-muted-foreground'
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Character Chat</h1>
          <p className="text-muted-foreground">
            Engage in conversations with AI characters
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

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Character Selection */}
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Characters</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {defaultCharacters.map((character) => (
                <div
                  key={character.id}
                  className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                    selectedCharacter?.id === character.id 
                      ? 'bg-primary/10 border-primary' 
                      : 'hover:bg-muted/50'
                  }`}
                  onClick={() => setSelectedCharacter(character)}
                >
                  <div className="flex items-center gap-3">
                    <div className="text-2xl">{character.avatar}</div>
                    <div className="flex-1 min-w-0">
                      <h4 className="font-medium text-sm">{character.name}</h4>
                      <p className="text-xs text-muted-foreground line-clamp-2">
                        {character.personality}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Chat History */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Recent Chats</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {chatSessions.length === 0 ? (
                  <p className="text-xs text-muted-foreground text-center py-2">
                    No chat history
                  </p>
                ) : (
                  chatSessions.map((session) => (
                    <div
                      key={session.id}
                      className="p-2 rounded border cursor-pointer hover:bg-muted/50 transition-colors"
                      onClick={() => loadChatSession(session)}
                    >
                      <div className="flex items-center gap-2">
                        <span className="text-sm">{session.character?.avatar}</span>
                        <div className="flex-1 min-w-0">
                          <p className="text-xs font-medium">{session.character?.name}</p>
                          <p className="text-xs text-muted-foreground">
                            {session.timestamp.toLocaleDateString()}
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

        {/* Chat Interface */}
        <div className="lg:col-span-3">
          <Card className="h-[600px] flex flex-col">
            <CardHeader className="flex-shrink-0 border-b">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  {selectedCharacter ? (
                    <>
                      <div className="text-2xl">{selectedCharacter.avatar}</div>
                      <div>
                        <CardTitle className="text-lg">{selectedCharacter.name}</CardTitle>
                        <CardDescription className="text-sm">
                          {selectedCharacter.personality}
                        </CardDescription>
                      </div>
                    </>
                  ) : (
                    <CardTitle className="text-lg">Select a character to start chatting</CardTitle>
                  )}
                </div>
                {selectedCharacter && (
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={startNewChat}>
                      <Trash2 className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm">
                      <MoreVertical className="h-4 w-4" />
                    </Button>
                  </div>
                )}
              </div>
            </CardHeader>

            {/* Messages */}
            <CardContent className="flex-1 overflow-y-auto p-4 space-y-4">
              {!selectedCharacter ? (
                <div className="flex items-center justify-center h-full text-muted-foreground">
                  <div className="text-center">
                    <MessageCircle className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>Choose a character to begin your conversation</p>
                  </div>
                </div>
              ) : (
                <>
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex gap-3 ${
                        message.role === 'user' ? 'justify-end' : 'justify-start'
                      }`}
                    >
                      {message.role === 'assistant' && (
                        <div className="flex-shrink-0">
                          <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                            {selectedCharacter?.avatar || <Bot className="h-4 w-4" />}
                          </div>
                        </div>
                      )}
                      
                      <div
                        className={`max-w-[80%] p-3 rounded-lg ${
                          message.role === 'user'
                            ? 'bg-primary text-primary-foreground'
                            : 'bg-muted'
                        }`}
                      >
                        <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                        <div className="flex justify-between items-center mt-2 text-xs opacity-70">
                          <span>{message.timestamp.toLocaleTimeString()}</span>
                          {message.emotion && (
                            <span className={getEmotionColor(message.emotion)}>
                              {message.emotion}
                            </span>
                          )}
                        </div>
                      </div>
                      
                      {message.role === 'user' && (
                        <div className="flex-shrink-0">
                          <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center">
                            <User className="h-4 w-4 text-primary-foreground" />
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                  
                  {isTyping && (
                    <div className="flex gap-3">
                      <div className="flex-shrink-0">
                        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                          {selectedCharacter?.avatar || <Bot className="h-4 w-4" />}
                        </div>
                      </div>
                      <div className="bg-muted p-3 rounded-lg">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  <div ref={messagesEndRef} />
                </>
              )}
            </CardContent>

            {/* Input */}
            {selectedCharacter && (
              <div className="flex-shrink-0 border-t p-4">
                <div className="flex gap-3">
                  <Button variant="outline" size="sm" disabled={!isServiceOnline}>
                    <ImageIcon className="h-4 w-4" />
                  </Button>
                  <Button variant="outline" size="sm" disabled={!isServiceOnline}>
                    <Mic className="h-4 w-4" />
                  </Button>
                  <div className="flex-1 relative">
                    <Input
                      ref={inputRef}
                      type="text"
                      value={inputMessage}
                      onChange={(e) => setInputMessage(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder={`Message ${selectedCharacter.name}...`}
                      className="w-full p-3 pr-12 rounded-lg"
                      disabled={!isServiceOnline || isTyping}
                    />
                    <Button
                      onClick={sendMessage}
                      disabled={!inputMessage.trim() || !isServiceOnline || isTyping}
                      variant="ghost"
                      size="sm"
                      className="absolute right-2 top-1/2 -translate-y-1/2"
                    >
                      <Send className="h-4 w-4" />
                    </Button>
                  </div>
                  <Button variant="outline" size="sm" disabled={!isServiceOnline}>
                    <Volume2 className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  )
}
