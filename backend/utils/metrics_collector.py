import psutil
import GPUtil
import asyncio
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import deque
import threading
from dataclasses import dataclass, asdict
import json

@dataclass
class SystemMetrics:
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    gpu_usage: List[Dict]
    disk_usage: float
    network_io: Dict[str, int]

@dataclass
class ModelMetrics:
    model_name: str
    provider: str
    total_tokens: int
    total_cost: float
    requests_count: int
    avg_response_time: float
    last_used: datetime
    status: str

@dataclass
class LogEntry:
    timestamp: datetime
    level: str
    message: str
    component: str
    extra_data: Optional[Dict] = None

class MetricsCollector:
    def __init__(self, max_history=100):
        self.max_history = max_history
        self.system_metrics_history = deque(maxlen=max_history)
        self.model_metrics = {}
        self.logs_history = deque(maxlen=500)
        self.is_collecting = False
        self.collection_thread = None
        self.lock = threading.Lock()
        
        # Initialize logging handler
        self.setup_logging()
        
    def setup_logging(self):
        """Setup custom logging handler to capture logs"""
        class MetricsLogHandler(logging.Handler):
            def __init__(self, collector):
                super().__init__()
                self.collector = collector
                
            def emit(self, record):
                log_entry = LogEntry(
                    timestamp=datetime.now(),
                    level=record.levelname,
                    message=record.getMessage(),
                    component=record.name,
                    extra_data=getattr(record, 'extra_data', None)
                )
                self.collector.add_log_entry(log_entry)
        
        # Add handler to root logger
        handler = MetricsLogHandler(self)
        handler.setLevel(logging.INFO)
        logging.getLogger().addHandler(handler)
    
    def get_gpu_metrics(self) -> List[Dict]:
        """Collect GPU metrics using GPUtil"""
        try:
            gpus = GPUtil.getGPUs()
            gpu_metrics = []
            
            for i, gpu in enumerate(gpus):
                gpu_metrics.append({
                    'id': i,
                    'name': gpu.name,
                    'usage_percent': round(gpu.load * 100, 2),
                    'memory_used_mb': round(gpu.memoryUsed, 2),
                    'memory_total_mb': round(gpu.memoryTotal, 2),
                    'memory_percent': round((gpu.memoryUsed / gpu.memoryTotal) * 100, 2),
                    'temperature': gpu.temperature if hasattr(gpu, 'temperature') else None
                })
            
            return gpu_metrics
        except Exception as e:
            logging.warning(f"Failed to collect GPU metrics: {e}")
            return []
    
    def get_system_metrics(self) -> SystemMetrics:
        """Collect current system metrics"""
        try:
            # CPU and Memory
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            # GPU metrics
            gpu_metrics = self.get_gpu_metrics()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            
            # Network I/O
            network = psutil.net_io_counters()
            network_io = {
                'bytes_sent': network.bytes_sent,
                'bytes_recv': network.bytes_recv,
                'packets_sent': network.packets_sent,
                'packets_recv': network.packets_recv
            }
            
            return SystemMetrics(
                timestamp=datetime.now(),
                cpu_percent=round(cpu_percent, 2),
                memory_percent=round(memory.percent, 2),
                memory_used_gb=round(memory.used / (1024**3), 2),
                memory_total_gb=round(memory.total / (1024**3), 2),
                gpu_usage=gpu_metrics,
                disk_usage=round(disk_percent, 2),
                network_io=network_io
            )
        except Exception as e:
            logging.error(f"Failed to collect system metrics: {e}")
            return None
    
    def update_model_metrics(self, model_name: str, provider: str, 
                           tokens: int, cost: float, response_time: float):
        """Update metrics for a specific model"""
        with self.lock:
            key = f"{provider}:{model_name}"
            
            if key not in self.model_metrics:
                self.model_metrics[key] = ModelMetrics(
                    model_name=model_name,
                    provider=provider,
                    total_tokens=0,
                    total_cost=0.0,
                    requests_count=0,
                    avg_response_time=0.0,
                    last_used=datetime.now(),
                    status="active"
                )
            
            metrics = self.model_metrics[key]
            
            # Update metrics
            metrics.total_tokens += tokens
            metrics.total_cost += cost
            metrics.requests_count += 1
            
            # Calculate rolling average response time
            metrics.avg_response_time = (
                (metrics.avg_response_time * (metrics.requests_count - 1) + response_time) 
                / metrics.requests_count
            )
            
            metrics.last_used = datetime.now()
            metrics.status = "active"
    
    def add_log_entry(self, log_entry: LogEntry):
        """Add a new log entry"""
        with self.lock:
            self.logs_history.append(log_entry)
    
    def start_collection(self, interval=5):
        """Start background metrics collection"""
        if self.is_collecting:
            return
        
        self.is_collecting = True
        
        def collect_loop():
            while self.is_collecting:
                try:
                    metrics = self.get_system_metrics()
                    if metrics:
                        with self.lock:
                            self.system_metrics_history.append(metrics)
                    
                    time.sleep(interval)
                except Exception as e:
                    logging.error(f"Error in metrics collection loop: {e}")
                    time.sleep(interval)
        
        self.collection_thread = threading.Thread(target=collect_loop, daemon=True)
        self.collection_thread.start()
        
        logging.info("Metrics collection started")
    
    def stop_collection(self):
        """Stop background metrics collection"""
        self.is_collecting = False
        if self.collection_thread:
            self.collection_thread.join(timeout=5)
        logging.info("Metrics collection stopped")
    
    def get_current_metrics(self) -> Dict:
        """Get current system and model metrics"""
        with self.lock:
            # Get latest system metrics
            latest_system = None
            if self.system_metrics_history:
                latest_system = asdict(self.system_metrics_history[-1])
                latest_system['timestamp'] = latest_system['timestamp'].isoformat()
            
            # Get model metrics
            model_metrics = {}
            for key, metrics in self.model_metrics.items():
                model_data = asdict(metrics)
                model_data['last_used'] = model_data['last_used'].isoformat()
                model_metrics[key] = model_data
            
            return {
                'system': latest_system,
                'models': model_metrics,
                'collection_time': datetime.now().isoformat()
            }
    
    def get_metrics_history(self, minutes=60) -> Dict:
        """Get historical metrics for the specified time period"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        
        with self.lock:
            # Filter system metrics
            filtered_metrics = [
                asdict(m) for m in self.system_metrics_history 
                if m.timestamp >= cutoff_time
            ]
            
            # Convert timestamps to ISO format
            for metrics in filtered_metrics:
                metrics['timestamp'] = metrics['timestamp'].isoformat()
            
            return {
                'system_history': filtered_metrics,
                'models': {
                    key: {**asdict(metrics), 'last_used': metrics.last_used.isoformat()}
                    for key, metrics in self.model_metrics.items()
                }
            }
    
    def get_recent_logs(self, limit=100, level=None) -> List[Dict]:
        """Get recent log entries"""
        with self.lock:
            logs = list(self.logs_history)
            
            # Filter by level if specified
            if level:
                logs = [log for log in logs if log.level.lower() == level.lower()]
            
            # Get most recent logs
            logs = logs[-limit:] if len(logs) > limit else logs
            
            # Convert to dict format
            return [
                {
                    'timestamp': log.timestamp.isoformat(),
                    'level': log.level,
                    'message': log.message,
                    'component': log.component,
                    'extra_data': log.extra_data
                }
                for log in logs
            ]
    
    def get_system_info(self) -> Dict:
        """Get static system information"""
        try:
            cpu_info = {
                'count': psutil.cpu_count(),
                'freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
            }
            
            memory_info = psutil.virtual_memory()._asdict()
            
            disk_info = psutil.disk_usage('/')._asdict()
            
            # GPU info
            gpu_info = []
            try:
                gpus = GPUtil.getGPUs()
                for gpu in gpus:
                    gpu_info.append({
                        'name': gpu.name,
                        'memory_total': gpu.memoryTotal,
                        'driver': getattr(gpu, 'driver', 'Unknown')
                    })
            except:
                pass
            
            return {
                'cpu': cpu_info,
                'memory': {
                    'total_gb': round(memory_info['total'] / (1024**3), 2),
                    'available_gb': round(memory_info['available'] / (1024**3), 2)
                },
                'disk': {
                    'total_gb': round(disk_info['total'] / (1024**3), 2),
                    'free_gb': round(disk_info['free'] / (1024**3), 2)
                },
                'gpu': gpu_info,
                'platform': psutil.boot_time()
            }
        except Exception as e:
            logging.error(f"Failed to get system info: {e}")
            return {}

# Global metrics collector instance
metrics_collector = MetricsCollector()
