from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from typing import Optional, List
import asyncio
import json
import logging
from datetime import datetime
from utils.metrics_collector import metrics_collector

# WebSocket connection manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except:
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                disconnected.append(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)

manager = ConnectionManager()

# Background task for broadcasting metrics
async def broadcast_metrics():
    while True:
        try:
            if manager.active_connections:
                current_metrics = metrics_collector.get_current_metrics()
                await manager.broadcast(json.dumps({
                    'type': 'metrics_update',
                    'data': current_metrics
                }))
            await asyncio.sleep(2)  # Broadcast every 2 seconds
        except Exception as e:
            logging.error(f"Error broadcasting metrics: {e}")
            await asyncio.sleep(5)

# Add these endpoints to your existing FastAPI app
def add_monitoring_endpoints(app: FastAPI):
    
    @app.websocket("/ws/monitoring")
    async def websocket_endpoint(websocket: WebSocket):
        await manager.connect(websocket)
        try:
            while True:
                # Keep connection alive and listen for client messages
                data = await websocket.receive_text()
                # Echo back or handle client requests
                message_data = json.loads(data)
                
                if message_data.get('type') == 'request_metrics':
                    current_metrics = metrics_collector.get_current_metrics()
                    await manager.send_personal_message(
                        json.dumps({
                            'type': 'metrics_update',
                            'data': current_metrics
                        }), 
                        websocket
                    )
        except WebSocketDisconnect:
            manager.disconnect(websocket)
        except Exception as e:
            logging.error(f"WebSocket error: {e}")
            manager.disconnect(websocket)
    
    @app.get("/api/monitoring/system/current")
    async def get_current_system_metrics():
        """Get current system metrics"""
        try:
            metrics = metrics_collector.get_current_metrics()
            return JSONResponse(content=metrics)
        except Exception as e:
            logging.error(f"Failed to get current metrics: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve metrics")
    
    @app.get("/api/monitoring/system/history")
    async def get_system_metrics_history(minutes: int = 60):
        """Get historical system metrics"""
        try:
            history = metrics_collector.get_metrics_history(minutes=minutes)
            return JSONResponse(content=history)
        except Exception as e:
            logging.error(f"Failed to get metrics history: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve metrics history")
    
    @app.get("/api/monitoring/system/info")
    async def get_system_info():
        """Get static system information"""
        try:
            info = metrics_collector.get_system_info()
            return JSONResponse(content=info)
        except Exception as e:
            logging.error(f"Failed to get system info: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve system info")
    
    @app.get("/api/monitoring/models")
    async def get_model_metrics():
        """Get model usage metrics"""
        try:
            current_metrics = metrics_collector.get_current_metrics()
            return JSONResponse(content=current_metrics.get('models', {}))
        except Exception as e:
            logging.error(f"Failed to get model metrics: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve model metrics")
    
    @app.get("/api/monitoring/logs")
    async def get_recent_logs(
        limit: int = 100, 
        level: Optional[str] = None
    ):
        """Get recent log entries"""
        try:
            logs = metrics_collector.get_recent_logs(limit=limit, level=level)
            return JSONResponse(content={'logs': logs})
        except Exception as e:
            logging.error(f"Failed to get logs: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve logs")
    
    @app.post("/api/monitoring/models/update")
    async def update_model_metrics(
        model_name: str,
        provider: str,
        tokens: int,
        cost: float,
        response_time: float
    ):
        """Update model usage metrics"""
        try:
            metrics_collector.update_model_metrics(
                model_name=model_name,
                provider=provider,
                tokens=tokens,
                cost=cost,
                response_time=response_time
            )
            return JSONResponse(content={'status': 'success'})
        except Exception as e:
            logging.error(f"Failed to update model metrics: {e}")
            raise HTTPException(status_code=500, detail="Failed to update model metrics")
    
    @app.get("/api/monitoring/alerts")
    async def get_system_alerts():
        """Get system alerts based on thresholds"""
        try:
            current_metrics = metrics_collector.get_current_metrics()
            alerts = []
            
            if current_metrics and current_metrics.get('system'):
                system = current_metrics['system']
                
                # CPU alert
                if system.get('cpu_percent', 0) > 90:
                    alerts.append({
                        'type': 'warning',
                        'component': 'CPU',
                        'message': f"High CPU usage: {system['cpu_percent']}%",
                        'timestamp': datetime.now().isoformat()
                    })
                
                # Memory alert
                if system.get('memory_percent', 0) > 85:
                    alerts.append({
                        'type': 'warning',
                        'component': 'Memory',
                        'message': f"High memory usage: {system['memory_percent']}%",
                        'timestamp': datetime.now().isoformat()
                    })
                
                # GPU alerts
                for gpu in system.get('gpu_usage', []):
                    if gpu.get('usage_percent', 0) > 95:
                        alerts.append({
                            'type': 'warning',
                            'component': 'GPU',
                            'message': f"GPU {gpu['name']} high usage: {gpu['usage_percent']}%",
                            'timestamp': datetime.now().isoformat()
                        })
                    
                    if gpu.get('memory_percent', 0) > 90:
                        alerts.append({
                            'type': 'warning',
                            'component': 'GPU Memory',
                            'message': f"GPU {gpu['name']} high memory: {gpu['memory_percent']}%",
                            'timestamp': datetime.now().isoformat()
                        })
            
            return JSONResponse(content={'alerts': alerts})
        except Exception as e:
            logging.error(f"Failed to get alerts: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve alerts")
    
    @app.on_event("startup")
    async def startup_event():
        """Start metrics collection on app startup"""
        metrics_collector.start_collection(interval=5)
        # Start background metrics broadcasting
        asyncio.create_task(broadcast_metrics())
        logging.info("Monitoring system started")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        """Stop metrics collection on app shutdown"""
        metrics_collector.stop_collection()
        logging.info("Monitoring system stopped")

# Middleware to track model usage automatically
from fastapi import Request
import time

class ModelMetricsMiddleware:
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope, receive)
            
            # Track API calls to LLM endpoints
            if request.url.path.startswith(("/api/llm/", "/api/chat/")):
                start_time = time.time()
                
                # Call the actual endpoint
                response = await self.app(scope, receive, send)
                
                # Calculate response time
                response_time = time.time() - start_time
                
                # Extract model info from request (you'll need to adapt this)
                # This is a simplified example
                try:
                    if request.method == "POST":
                        body = await request.body()
                        # Parse request to extract model info
                        # Update metrics accordingly
                        pass
                except:
                    pass
                
                return response
        
        return await self.app(scope, receive, send)
