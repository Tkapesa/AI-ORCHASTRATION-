# AI Dashboard - Unified AI Services Orchestration Platform

A modern React dashboard inspired by Yodayo, Pixiv, and JuicyChat for managing and orchestrating multiple AI services. This dashboard provides a unified interface for image generation, video creation, story writing, character chat, voice synthesis, and workflow automation.

## 🚀 Features

### Core Modules
- **Dashboard Overview** - System health, service status, and quick actions
- **Stable Diffusion** - Text-to-image generation with advanced controls
- **AnimateDiff** - Video generation and animation from text/images
- **Story AI** - Creative writing and narrative generation
- **Character Chat** - Conversational AI with multiple personalities
- **Voice AI** - Text-to-speech and voice cloning capabilities
- **AI Collaboration** - Multi-account management for various AI services
- **System Monitoring** - Real-time performance metrics and alerts
- **Workflow Builder** - Drag-and-drop automation for AI pipelines

### Technical Stack
- **Frontend**: React 18 + TypeScript + Vite
- **Styling**: Tailwind CSS + shadcn/ui components
- **State Management**: Zustand
- **Routing**: React Router v6
- **Data Fetching**: TanStack Query
- **Icons**: Lucide React
- **Build Tool**: Vite with HMR

## 📁 Project Structure

```
frontend/ai-dashboard/
├── public/
│   └── vite.svg
├── src/
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx          # Navigation sidebar
│   │   │   └── MainContent.tsx      # Main content wrapper
│   │   ├── modules/
│   │   │   ├── DashboardOverview.tsx
│   │   │   ├── StableDiffusionModule.tsx
│   │   │   ├── AnimateDiffModule.tsx
│   │   │   ├── StoryAIModule.tsx
│   │   │   ├── CharacterChatModule.tsx
│   │   │   ├── VoiceAIModule.tsx
│   │   │   ├── AICollabModule.tsx
│   │   │   ├── MonitoringModule.tsx
│   │   │   └── WorkflowBuilderModule.tsx
│   │   └── ui/
│   │       ├── button.tsx           # Reusable button component
│   │       └── card.tsx             # Reusable card component
│   ├── lib/
│   │   ├── utils.ts                 # Utility functions
│   │   └── api.ts                   # API client and service integrations
│   ├── store/
│   │   └── index.ts                 # Zustand state management
│   ├── App.tsx                      # Main application component
│   ├── main.tsx                     # Application entry point
│   └── globals.css                  # Global styles and Tailwind imports
├── index.html                       # HTML template
├── package.json                     # Dependencies and scripts
├── vite.config.ts                   # Vite configuration
├── tsconfig.json                    # TypeScript configuration
└── tailwind.config.js               # Tailwind CSS configuration
```

## 🛠️ Backend Services Integration

The dashboard integrates with 6 AI backend services:

1. **Stable Diffusion** (Port 7860) - Image generation
2. **AnimateDiff** (Port 8083) - Video generation
3. **AI Collaboration Manager** (Port 8084) - Multi-account management
4. **Story AI** (Port 8085) - Creative writing
5. **Character Chat** (Port 8086) - Conversational AI
6. **Voice AI** (Port 8087) - TTS and voice cloning

### API Integration
- Vite proxy configuration routes `/api/*` to backend services
- Service-specific API clients with TypeScript interfaces
- Automatic service health monitoring and status updates
- Error handling and retry mechanisms

## 🎨 UI/UX Features

### Design System
- **Dark Theme**: Modern dark UI with purple accent colors
- **Responsive Layout**: Mobile-first design with breakpoint optimization
- **Component Library**: shadcn/ui components with custom styling
- **Animations**: Smooth transitions and loading states
- **Icons**: Lucide React icon library for consistency

### Interactive Elements
- **Drag & Drop**: Workflow builder with visual node connections
- **Real-time Updates**: Live service status and system metrics
- **Form Controls**: Advanced settings with sliders, toggles, and inputs
- **File Upload**: Drag-and-drop file upload areas
- **Chat Interface**: Real-time messaging with typing indicators

## ⚙️ Setup Instructions

### Prerequisites
- Node.js 18+ and npm/yarn/pnpm
- Backend AI services running (see docker-compose.yaml)

### Installation

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend/ai-dashboard
   ```

2. **Install dependencies**:
   ```bash
   npm install
   # or
   yarn install
   # or
   pnpm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   # or
   yarn dev
   # or
   pnpm dev
   ```

4. **Open the dashboard**:
   Navigate to `http://localhost:5173` in your browser

### Build for Production

```bash
npm run build
npm run preview
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file for custom configuration:
```env
VITE_API_BASE_URL=http://localhost
VITE_STABLE_DIFFUSION_PORT=7860
VITE_ANIMATEDIFF_PORT=8083
VITE_AI_COLLAB_PORT=8084
VITE_STORY_AI_PORT=8085
VITE_CHARACTER_CHAT_PORT=8086
VITE_VOICE_AI_PORT=8087
```

### Vite Configuration
The `vite.config.ts` includes:
- API proxy configuration for all services
- Development server settings
- Build optimization
- Path alias configuration (`@/` → `src/`)

## 📊 State Management

### Zustand Stores
- **App Store**: Service status, health monitoring, and global settings
- **Workflow Store**: Workflow management and execution state
- **UI Store**: Theme, sidebar state, and user preferences

### Data Flow
1. Services auto-refresh every 30 seconds
2. Real-time metrics updated every 5 seconds
3. User interactions trigger immediate state updates
4. API calls use TanStack Query for caching and optimization

## 🎯 Module Details

### Dashboard Overview
- Service health dashboard with real-time status
- System metrics and resource usage
- Quick action buttons for common tasks
- Recent activity feed

### Stable Diffusion Module
- Text-to-image generation with advanced settings
- Prompt management and presets
- Aspect ratio controls and model selection
- Generation history and image management

### AnimateDiff Module
- Video generation from text and images
- Frame count and FPS controls
- Motion module selection
- Video preview and download

### Story AI Module
- Creative writing with genre and style controls
- Character and setting management
- Chapter continuation and story editing
- Export and save functionality

### Character Chat Module
- Multiple AI personalities with unique traits
- Real-time chat interface
- Conversation history and session management
- Emotion and response customization

### Voice AI Module
- Text-to-speech with voice selection
- Voice cloning from reference audio
- Audio playback and download
- Voice synthesis history

### AI Collaboration Module
- Multi-account management for AI services
- API key secure storage
- Service integration and load balancing
- Usage tracking and analytics

### Monitoring Module
- Real-time system resource monitoring
- Service health and performance metrics
- Alert system for issues and anomalies
- Historical data and trends

### Workflow Builder Module
- Visual workflow designer with drag-and-drop
- Service node library and connections
- Workflow execution and scheduling
- Template management and sharing

## 🚀 Performance Optimizations

- **Code Splitting**: Dynamic imports for module components
- **Bundle Optimization**: Vite's automatic code splitting
- **Lazy Loading**: Components loaded on demand
- **Caching**: TanStack Query for API response caching
- **Debouncing**: Input debouncing for better UX

## 🔐 Security Features

- **API Key Management**: Secure storage and transmission
- **CORS Configuration**: Proper cross-origin setup
- **Input Validation**: Client-side validation for all forms
- **Error Boundaries**: Graceful error handling

## 📱 Mobile Responsiveness

- **Breakpoint Design**: Mobile-first responsive layout
- **Touch Optimization**: Touch-friendly interactions
- **Sidebar Navigation**: Collapsible mobile menu
- **Grid Layouts**: Responsive grid systems

## 🛠️ Development Tools

- **TypeScript**: Full type safety and IntelliSense
- **ESLint**: Code linting and formatting
- **Prettier**: Code formatting
- **Hot Reload**: Instant development feedback
- **DevTools**: React and Zustand devtools support

## 📈 Future Enhancements

- WebSocket integration for real-time updates
- Plugin system for custom modules
- Advanced workflow scheduling
- Multi-user collaboration features
- Analytics and usage reporting
- API rate limiting and quotas
- Advanced caching strategies
- Progressive Web App (PWA) features

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ using React, TypeScript, and modern web technologies**
