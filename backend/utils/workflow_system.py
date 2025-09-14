"""
Workflow Node System - Active Pieces Style
Defines node types, configurations, and execution logic
"""

from enum import Enum
from typing import Dict, List, Any, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import json

class NodeType(Enum):
    # Input Nodes
    TRIGGER = "trigger"
    MANUAL_INPUT = "manual_input"
    WEBHOOK = "webhook"
    SCHEDULE = "schedule"
    
    # Processing Nodes
    LLM_CHAT = "llm_chat"
    TOOL_SUGGEST = "tool_suggest"
    DATA_TRANSFORM = "data_transform"
    CONDITION = "condition"
    
    # Action Nodes
    HF_DOWNLOAD = "hf_download"
    GITHUB_CLONE = "github_clone"
    API_CALL = "api_call"
    FILE_WRITE = "file_write"
    EMAIL_SEND = "email_send"
    
    # Output Nodes
    RESPONSE = "response"
    WEBHOOK_RESPONSE = "webhook_response"
    FILE_SAVE = "file_save"

class PortType(Enum):
    INPUT = "input"
    OUTPUT = "output"

class DataType(Enum):
    TEXT = "text"
    JSON = "json"
    FILE = "file"
    BOOLEAN = "boolean"
    NUMBER = "number"
    ARRAY = "array"

class NodePort(BaseModel):
    id: str
    name: str
    type: PortType
    data_type: DataType
    required: bool = True
    description: str = ""
    default_value: Any = None

class NodeConfiguration(BaseModel):
    parameter_name: str
    display_name: str
    type: str  # text, select, number, boolean, json
    required: bool = True
    default_value: Any = None
    options: Optional[List[str]] = None
    description: str = ""
    placeholder: str = ""

class WorkflowNode(BaseModel):
    id: str
    type: NodeType
    name: str
    description: str
    icon: str
    category: str
    ports: List[NodePort]
    configuration: List[NodeConfiguration]
    position: Dict[str, float] = {"x": 0, "y": 0}
    config_values: Dict[str, Any] = {}
    status: str = "idle"  # idle, running, completed, error
    execution_time: Optional[float] = None
    error_message: Optional[str] = None

class WorkflowConnection(BaseModel):
    id: str
    source_node_id: str
    source_port_id: str
    target_node_id: str
    target_port_id: str
    data: Optional[Dict[str, Any]] = None

class WorkflowExecutionContext(BaseModel):
    workflow_id: str
    execution_id: str
    status: str  # pending, running, completed, error
    started_at: datetime
    completed_at: Optional[datetime] = None
    node_results: Dict[str, Any] = {}
    variables: Dict[str, Any] = {}

class NodeTemplateLibrary:
    """Library of predefined node templates"""
    
    @staticmethod
    def get_all_node_templates() -> Dict[str, WorkflowNode]:
        return {
            # Trigger Nodes
            "manual_trigger": WorkflowNode(
                id="manual_trigger",
                type=NodeType.TRIGGER,
                name="Manual Trigger",
                description="Start workflow manually",
                icon="▶️",
                category="Triggers",
                ports=[
                    NodePort(
                        id="output",
                        name="Trigger",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Workflow trigger event"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="trigger_message",
                        display_name="Trigger Message",
                        type="text",
                        required=False,
                        default_value="Workflow started manually",
                        description="Message to include with trigger"
                    )
                ]
            ),
            
            # LLM Chat Node
            "llm_chat": WorkflowNode(
                id="llm_chat",
                type=NodeType.LLM_CHAT,
                name="LLM Chat",
                description="Generate response using LLM",
                icon="🤖",
                category="AI/ML",
                ports=[
                    NodePort(
                        id="input_message",
                        name="Message",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        description="Input message for LLM"
                    ),
                    NodePort(
                        id="output_response",
                        name="Response",
                        type=PortType.OUTPUT,
                        data_type=DataType.TEXT,
                        description="LLM generated response"
                    ),
                    NodePort(
                        id="output_metadata",
                        name="Metadata",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Token usage and cost information"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="model_id",
                        display_name="Model",
                        type="select",
                        required=True,
                        default_value="openai-gpt-3.5-turbo",
                        options=[
                            "openai-gpt-3.5-turbo",
                            "openai-gpt-4",
                            "anthropic-claude-3-sonnet",
                            "hf-mistral-7b"
                        ],
                        description="LLM model to use"
                    ),
                    NodeConfiguration(
                        parameter_name="temperature",
                        display_name="Temperature",
                        type="number",
                        required=False,
                        default_value=0.7,
                        description="Sampling temperature (0.0-1.0)"
                    ),
                    NodeConfiguration(
                        parameter_name="max_tokens",
                        display_name="Max Tokens",
                        type="number",
                        required=False,
                        default_value=None,
                        description="Maximum tokens to generate"
                    )
                ]
            ),
            
            # HuggingFace Download Node
            "hf_download": WorkflowNode(
                id="hf_download",
                type=NodeType.HF_DOWNLOAD,
                name="HF Model Download",
                description="Download HuggingFace model",
                icon="📦",
                category="AI/ML",
                ports=[
                    NodePort(
                        id="model_id",
                        name="Model ID",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        description="HuggingFace model identifier"
                    ),
                    NodePort(
                        id="download_status",
                        name="Status",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Download progress and status"
                    ),
                    NodePort(
                        id="local_path",
                        name="Local Path",
                        type=PortType.OUTPUT,
                        data_type=DataType.TEXT,
                        description="Path to downloaded model"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="auto_approve",
                        display_name="Auto Approve",
                        type="boolean",
                        required=False,
                        default_value=False,
                        description="Skip approval step for download"
                    ),
                    NodeConfiguration(
                        parameter_name="download_options",
                        display_name="Download Options",
                        type="json",
                        required=False,
                        default_value={},
                        description="Additional download options"
                    )
                ]
            ),
            
            # GitHub Clone Node
            "github_clone": WorkflowNode(
                id="github_clone",
                type=NodeType.GITHUB_CLONE,
                name="GitHub Clone",
                description="Clone GitHub repository",
                icon="🔗",
                category="Git/VCS",
                ports=[
                    NodePort(
                        id="repo_url",
                        name="Repository URL",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        description="GitHub repository URL"
                    ),
                    NodePort(
                        id="clone_status",
                        name="Status",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Clone progress and status"
                    ),
                    NodePort(
                        id="local_path",
                        name="Local Path",
                        type=PortType.OUTPUT,
                        data_type=DataType.TEXT,
                        description="Path to cloned repository"
                    ),
                    NodePort(
                        id="project_info",
                        name="Project Info",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Project analysis results"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="depth",
                        display_name="Clone Depth",
                        type="number",
                        required=False,
                        default_value=None,
                        description="Shallow clone depth (optional)"
                    ),
                    NodeConfiguration(
                        parameter_name="branch",
                        display_name="Branch",
                        type="text",
                        required=False,
                        default_value=None,
                        description="Specific branch to clone"
                    )
                ]
            ),
            
            # Tool Suggestion Node
            "tool_suggest": WorkflowNode(
                id="tool_suggest",
                type=NodeType.TOOL_SUGGEST,
                name="Tool Suggestions",
                description="Get AI-powered tool recommendations",
                icon="🛠️",
                category="AI/ML",
                ports=[
                    NodePort(
                        id="query",
                        name="Query",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        description="Description of what you want to build"
                    ),
                    NodePort(
                        id="suggestions",
                        name="Suggestions",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Recommended tools and alternatives"
                    ),
                    NodePort(
                        id="intent",
                        name="Intent",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Detected user intent analysis"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="max_results",
                        display_name="Max Results",
                        type="number",
                        required=False,
                        default_value=6,
                        description="Maximum number of suggestions"
                    )
                ]
            ),
            
            # Condition Node
            "condition": WorkflowNode(
                id="condition",
                type=NodeType.CONDITION,
                name="Condition",
                description="Branch workflow based on condition",
                icon="🔀",
                category="Logic",
                ports=[
                    NodePort(
                        id="input",
                        name="Input",
                        type=PortType.INPUT,
                        data_type=DataType.JSON,
                        description="Data to evaluate"
                    ),
                    NodePort(
                        id="true_output",
                        name="True",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Output when condition is true"
                    ),
                    NodePort(
                        id="false_output",
                        name="False",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="Output when condition is false"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="condition_type",
                        display_name="Condition Type",
                        type="select",
                        required=True,
                        default_value="equals",
                        options=["equals", "contains", "greater_than", "less_than", "exists"],
                        description="Type of condition to evaluate"
                    ),
                    NodeConfiguration(
                        parameter_name="field_path",
                        display_name="Field Path",
                        type="text",
                        required=True,
                        default_value="",
                        placeholder="e.g., status.success",
                        description="Path to field in input data"
                    ),
                    NodeConfiguration(
                        parameter_name="expected_value",
                        display_name="Expected Value",
                        type="text",
                        required=False,
                        default_value="",
                        description="Value to compare against"
                    )
                ]
            ),
            
            # API Call Node
            "api_call": WorkflowNode(
                id="api_call",
                type=NodeType.API_CALL,
                name="API Call",
                description="Make HTTP API request",
                icon="🌐",
                category="Integration",
                ports=[
                    NodePort(
                        id="url",
                        name="URL",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        description="API endpoint URL"
                    ),
                    NodePort(
                        id="body",
                        name="Body",
                        type=PortType.INPUT,
                        data_type=DataType.JSON,
                        required=False,
                        description="Request body data"
                    ),
                    NodePort(
                        id="response",
                        name="Response",
                        type=PortType.OUTPUT,
                        data_type=DataType.JSON,
                        description="API response data"
                    ),
                    NodePort(
                        id="status",
                        name="Status",
                        type=PortType.OUTPUT,
                        data_type=DataType.NUMBER,
                        description="HTTP status code"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="method",
                        display_name="HTTP Method",
                        type="select",
                        required=True,
                        default_value="GET",
                        options=["GET", "POST", "PUT", "DELETE", "PATCH"],
                        description="HTTP request method"
                    ),
                    NodeConfiguration(
                        parameter_name="headers",
                        display_name="Headers",
                        type="json",
                        required=False,
                        default_value={"Content-Type": "application/json"},
                        description="HTTP headers"
                    ),
                    NodeConfiguration(
                        parameter_name="timeout",
                        display_name="Timeout (seconds)",
                        type="number",
                        required=False,
                        default_value=30,
                        description="Request timeout"
                    )
                ]
            ),
            
            # Response Node
            "response": WorkflowNode(
                id="response",
                type=NodeType.RESPONSE,
                name="Response",
                description="Return workflow result",
                icon="📤",
                category="Output",
                ports=[
                    NodePort(
                        id="data",
                        name="Data",
                        type=PortType.INPUT,
                        data_type=DataType.JSON,
                        description="Data to return as result"
                    ),
                    NodePort(
                        id="message",
                        name="Message",
                        type=PortType.INPUT,
                        data_type=DataType.TEXT,
                        required=False,
                        description="Optional message"
                    )
                ],
                configuration=[
                    NodeConfiguration(
                        parameter_name="format",
                        display_name="Response Format",
                        type="select",
                        required=True,
                        default_value="json",
                        options=["json", "text", "html"],
                        description="Output format"
                    )
                ]
            )
        }
    
    @staticmethod
    def get_node_by_type(node_type: str) -> Optional[WorkflowNode]:
        templates = NodeTemplateLibrary.get_all_node_templates()
        return templates.get(node_type)
    
    @staticmethod
    def get_nodes_by_category(category: str) -> List[WorkflowNode]:
        templates = NodeTemplateLibrary.get_all_node_templates()
        return [node for node in templates.values() if node.category == category]

class WorkflowSuggestionEngine:
    """AI-powered workflow suggestion engine"""
    
    @staticmethod
    def parse_goal_for_workflow(goal: str) -> Dict[str, Any]:
        """Parse user goal and suggest workflow nodes"""
        
        # Keywords to node type mapping
        keyword_mappings = {
            "download": ["hf_download"],
            "model": ["hf_download", "llm_chat"],
            "chat": ["llm_chat"],
            "clone": ["github_clone"],
            "repository": ["github_clone"],
            "github": ["github_clone"],
            "api": ["api_call"],
            "request": ["api_call"],
            "condition": ["condition"],
            "if": ["condition"],
            "suggest": ["tool_suggest"],
            "recommend": ["tool_suggest"],
            "tools": ["tool_suggest"]
        }
        
        # Analyze goal text
        goal_lower = goal.lower()
        suggested_nodes = []
        detected_keywords = []
        
        for keyword, node_types in keyword_mappings.items():
            if keyword in goal_lower:
                detected_keywords.append(keyword)
                suggested_nodes.extend(node_types)
        
        # Remove duplicates while preserving order
        unique_nodes = []
        for node in suggested_nodes:
            if node not in unique_nodes:
                unique_nodes.append(node)
        
        # Always start with manual trigger
        workflow_nodes = ["manual_trigger"]
        workflow_nodes.extend(unique_nodes)
        
        # Always end with response
        if "response" not in workflow_nodes:
            workflow_nodes.append("response")
        
        # Limit to 5 nodes max for simplicity
        workflow_nodes = workflow_nodes[:5]
        
        return {
            "goal": goal,
            "detected_keywords": detected_keywords,
            "suggested_nodes": workflow_nodes,
            "confidence": min(len(detected_keywords) * 0.3, 1.0),
            "workflow_description": f"Suggested workflow for: {goal}"
        }
    
    @staticmethod
    def generate_workflow_positions(node_count: int) -> List[Dict[str, float]]:
        """Generate optimal positions for workflow nodes"""
        positions = []
        
        # Horizontal layout with spacing
        node_width = 200
        node_spacing = 100
        start_x = 100
        start_y = 200
        
        for i in range(node_count):
            x = start_x + (i * (node_width + node_spacing))
            y = start_y
            positions.append({"x": x, "y": y})
        
        return positions
    
    @staticmethod
    def generate_workflow_connections(nodes: List[str]) -> List[Dict[str, str]]:
        """Generate connections between workflow nodes"""
        connections = []
        
        for i in range(len(nodes) - 1):
            source_node = nodes[i]
            target_node = nodes[i + 1]
            
            connection = {
                "id": f"connection_{i}",
                "source_node_id": source_node,
                "source_port_id": "output" if source_node == "manual_trigger" else "output_response",
                "target_node_id": target_node,
                "target_port_id": "input_message" if target_node == "llm_chat" else "input"
            }
            connections.append(connection)
        
        return connections
