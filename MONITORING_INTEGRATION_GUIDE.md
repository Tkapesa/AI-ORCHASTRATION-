# Monitoring Panel Integration Guide

A comprehensive lightweight monitoring system for your AI Orchestrator with real-time metrics, live charts, and system alerts.

## 🚀 Features

- **Real-time System Metrics**: CPU, Memory, GPU usage with live updates
- **Model Usage Tracking**: Token consumption, costs, and performance metrics
- **Live Log Streaming**: Real-time error and info logs with filtering
- **System Alerts**: Automated threshold-based warnings
- **WebSocket Integration**: Efficient real-time data streaming
- **Dark Theme**: Beautiful Tailwind CSS dark theme design
- **Responsive**: Works on desktop, tablet, and mobile

## 📦 Installation & Setup

### Backend Dependencies

Install the required Python packages:

```bash
cd backend
pip install psutil GPUtil websockets
```

Or update your `requirements.txt`:

```txt
psutil
GPUtil
websockets
```

### Frontend Dependencies

Install the required React packages:

```bash
cd frontend/orchestrator-ui
npm install recharts tailwindcss autoprefixer postcss @tailwindcss/forms
```

Or add to your `package.json`:

```json
{
  "dependencies": {
    "recharts": "^2.8.0",
    "tailwindcss": "^3.4.0",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32"
  }
}
```

## 🔧 Backend Integration

### 1. Add Metrics Collector

The `metrics_collector.py` handles all system monitoring:

```python
from utils.metrics_collector import metrics_collector

# Start metrics collection on app startup
metrics_collector.start_collection(interval=5)  # Collect every 5 seconds
```

### 2. Add Monitoring Endpoints

Import and register the monitoring endpoints in your `main.py`:

```python
# Add this import
from monitoring_endpoints import add_monitoring_endpoints

# After creating your FastAPI app
app = FastAPI(...)

# Add monitoring endpoints
add_monitoring_endpoints(app)
```

### 3. Track Model Usage

Model usage is automatically tracked when you use the LLM providers. The tracking happens in the `generate_response` method:

```python
# Example of manual tracking
metrics_collector.update_model_metrics(
    model_name="gpt-3.5-turbo",
    provider="openai",
    tokens=150,
    cost=0.0003,
    response_time=2.5
)
```

### 4. Custom Logging

Add the monitoring log handler to capture logs:

```python
import logging

# The metrics collector automatically sets up log capture
logger = logging.getLogger(__name__)
logger.info("This will appear in the monitoring panel")
```

## 🎨 Frontend Integration

### 1. Setup Tailwind CSS

Create `tailwind.config.js` (already provided) and add to your CSS:

```css
/* src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

/* Custom dark theme overrides */
body {
  @apply bg-gray-900 text-white;
}
```

### 2. Add Monitoring Components

#### Full Dashboard

```jsx
import MonitoringDashboard from './components/MonitoringDashboard';

function App() {
  return (
    <div className="App">
      <MonitoringDashboard />
    </div>
  );
}
```

#### Widget Integration

```jsx
import MetricsWidget, { AlertsBanner, ModelUsageWidget } from './components/MetricsWidget';

function Dashboard() {
  return (
    <div className="p-4">
      {/* Alerts banner (fixed position) */}
      <AlertsBanner />
      
      {/* Main content with widgets */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <MetricsWidget size="large" showGPU={true} />
        <ModelUsageWidget />
        <MetricsWidget compact={true} />
      </div>
    </div>
  );
}
```

### 3. Widget Configurations

#### Compact Widget
```jsx
<MetricsWidget 
  size="small" 
  compact={true} 
  refreshInterval={2000} 
/>
```

#### Large Widget with GPU
```jsx
<MetricsWidget 
  size="large" 
  showGPU={true} 
  refreshInterval={3000} 
/>
```

#### Model Usage Only
```jsx
<ModelUsageWidget compact={false} />
```

## 🔗 API Endpoints

### System Metrics
- `GET /api/monitoring/system/current` - Current system metrics
- `GET /api/monitoring/system/history?minutes=60` - Historical metrics
- `GET /api/monitoring/system/info` - Static system information

### Model Metrics
- `GET /api/monitoring/models` - Model usage statistics
- `POST /api/monitoring/models/update` - Update model metrics

### Logs & Alerts
- `GET /api/monitoring/logs?limit=100&level=ERROR` - Recent logs
- `GET /api/monitoring/alerts` - Current system alerts

### WebSocket
- `WS /ws/monitoring` - Real-time metrics stream

## 📊 Real-time Data Flow

```mermaid
graph TD
    A[Metrics Collector] --> B[System APIs]
    A --> C[WebSocket Server]
    C --> D[React Frontend]
    E[LLM Providers] --> F[Model Tracking]
    F --> A
    G[Application Logs] --> A
```

## 🎛️ Configuration Options

### Backend Configuration

```python
# Environment variables
MONITORING_ENABLED=true
METRICS_COLLECTION_INTERVAL=5
LOG_LEVEL=info
ALERT_CPU_THRESHOLD=90
ALERT_MEMORY_THRESHOLD=85
ALERT_GPU_THRESHOLD=95
```

### Frontend Configuration

```jsx
// Component props
const config = {
  refreshInterval: 3000,     // Update frequency in ms
  showGPU: true,            // Show GPU metrics
  compact: false,           // Compact view
  size: 'large',            // 'small' | 'large'
  autoRefresh: true,        // Enable auto-refresh
  selectedTimeRange: 60     // Historical data range in minutes
};
```

## 🚨 Alert Thresholds

Default alert thresholds:

- **CPU Usage**: 90%
- **Memory Usage**: 85%
- **GPU Usage**: 95%
- **GPU Memory**: 90%

Customize in `monitoring_endpoints.py`:

```python
# CPU alert
if system.get('cpu_percent', 0) > 90:
    alerts.append({
        'type': 'warning',
        'component': 'CPU',
        'message': f"High CPU usage: {system['cpu_percent']}%"
    })
```

## 🎨 Styling Customization

### Custom Color Themes

```css
/* Override default colors in your CSS */
:root {
  --monitoring-primary: #10b981;
  --monitoring-secondary: #3b82f6;
  --monitoring-warning: #f59e0b;
  --monitoring-danger: #ef4444;
}
```

### Widget Styling

```jsx
// Custom widget with styling
<div className="bg-gradient-to-br from-gray-800 to-gray-900 rounded-xl p-6 border border-gray-700 shadow-2xl">
  <MetricsWidget size="large" />
</div>
```

## 📱 Responsive Design

The monitoring panel is fully responsive:

```jsx
// Grid layouts adapt to screen size
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
  {/* Widgets automatically stack on mobile */}
</div>
```

## 🔒 Security Considerations

1. **WebSocket Authentication**: Add authentication to WebSocket connections
2. **API Rate Limiting**: Implement rate limiting for monitoring endpoints
3. **Data Sanitization**: Sanitize log data before displaying

```python
# Example: Add authentication to WebSocket
@app.websocket("/ws/monitoring")
async def websocket_endpoint(websocket: WebSocket, token: str = None):
    if not validate_token(token):
        await websocket.close(code=4001)
        return
    # ... rest of the code
```

## 🧪 Testing

### Backend Tests

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_monitoring_endpoints():
    response = client.get("/api/monitoring/system/current")
    assert response.status_code == 200
    assert "system" in response.json()
```

### Frontend Tests

```jsx
import { render, screen } from '@testing-library/react';
import MonitoringDashboard from './MonitoringDashboard';

test('renders monitoring dashboard', () => {
  render(<MonitoringDashboard />);
  expect(screen.getByText('System Monitoring')).toBeInTheDocument();
});
```

## 🚀 Performance Optimization

### Backend Optimizations

1. **Async Operations**: All monitoring operations are async
2. **Connection Pooling**: WebSocket connections are efficiently managed
3. **Data Batching**: Metrics are collected in batches
4. **Memory Management**: Historical data is limited (configurable)

### Frontend Optimizations

1. **React.memo**: Components are memoized to prevent unnecessary re-renders
2. **Debounced Updates**: Chart updates are debounced for smooth performance
3. **Virtualization**: Large log lists are virtualized
4. **Lazy Loading**: Charts load only when visible

```jsx
// Example: Optimized component
const OptimizedMetricsWidget = React.memo(({ data }) => {
  const memoizedChartData = useMemo(() => 
    processChartData(data), [data]
  );
  
  return <LineChart data={memoizedChartData} />;
});
```

## 🔄 Migration from Existing Systems

### From Simple Metrics

If you have basic metrics, migrate gradually:

```python
# Old way
def get_cpu_usage():
    return psutil.cpu_percent()

# New way - automatically tracked
metrics_collector.start_collection()
current_metrics = metrics_collector.get_current_metrics()
```

### From External Monitoring

Keep external monitoring and add this for application-specific metrics:

```python
# Send to both systems
def track_model_usage(model, tokens, cost):
    # External system
    external_tracker.track(model, tokens, cost)
    
    # Internal monitoring
    metrics_collector.update_model_metrics(model, "openai", tokens, cost, 1.2)
```

## 📈 Scaling Considerations

For high-traffic applications:

1. **Metrics Sampling**: Sample metrics rather than collecting every data point
2. **Database Storage**: Store historical data in a database
3. **Caching**: Cache frequently accessed metrics
4. **Load Balancing**: Use multiple monitoring instances

```python
# Example: Sampled metrics collection
metrics_collector.start_collection(
    interval=5,           # Collect every 5 seconds
    sample_rate=0.1       # Sample 10% of requests
)
```

## 🎯 Use Cases

### Development Mode
```jsx
<MonitoringDashboard 
  autoRefresh={true}
  selectedTimeRange={15}  // 15 minutes
  showDebugLogs={true}
/>
```

### Production Mode
```jsx
<MetricsWidget 
  size="small"
  compact={true}
  refreshInterval={10000}  // 10 seconds
/>
```

### Demo/Presentation Mode
```jsx
<MonitoringDashboard 
  selectedTimeRange={180}  // 3 hours
  showAlerts={false}       // Hide alerts
  theme="dark"
/>
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

## 🎉 Quick Start

1. Install dependencies
2. Add monitoring endpoints to FastAPI
3. Start metrics collection
4. Add React components to your UI
5. Configure WebSocket connection
6. Customize styling and thresholds

Your monitoring panel is now ready! 🚀
