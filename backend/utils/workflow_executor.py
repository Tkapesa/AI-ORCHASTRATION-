"""
Workflow Execution Engine
Handles workflow execution, node processing, and data flow
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
import json
from .workflow_system import (
    WorkflowNode, WorkflowConnection, WorkflowExecutionContext,
    NodeType, NodeTemplateLibrary
)
from .llm_providers import LLMManager
from .tool_suggestions import ToolSuggestionEngine
from .model_downloader import ModelDownloader
from .repo_cloner import RepositoryCloner

class WorkflowExecutor:
    def __init__(self):
        self.llm_manager = LLMManager()
        self.tool_engine = ToolSuggestionEngine()
        self.model_downloader = ModelDownloader()
        self.repo_cloner = RepositoryCloner()
        
        # Active executions
        self.active_executions: Dict[str, WorkflowExecutionContext] = {}
    
    async def execute_workflow(
        self, 
        workflow_id: str,
        nodes: List[WorkflowNode],
        connections: List[WorkflowConnection],
        initial_data: Optional[Dict[str, Any]] = None
    ) -> str:
        """Execute a complete workflow"""
        
        execution_id = str(uuid.uuid4())
        
        # Create execution context
        context = WorkflowExecutionContext(
            workflow_id=workflow_id,
            execution_id=execution_id,
            status="running",
            started_at=datetime.now(),
            variables=initial_data or {}
        )
        
        self.active_executions[execution_id] = context
        
        try:
            # Build execution graph
            execution_graph = self._build_execution_graph(nodes, connections)
            
            # Execute nodes in topological order
            await self._execute_nodes_in_order(execution_graph, context)
            
            context.status = "completed"
            context.completed_at = datetime.now()
            
        except Exception as e:
            context.status = "error"
            context.completed_at = datetime.now()
            print(f"Workflow execution error: {e}")
            
        return execution_id
    
    def _build_execution_graph(
        self, 
        nodes: List[WorkflowNode], 
        connections: List[WorkflowConnection]
    ) -> Dict[str, Dict[str, Any]]:
        """Build execution graph with dependencies"""
        
        graph = {}
        
        # Initialize nodes
        for node in nodes:
            graph[node.id] = {
                "node": node,
                "dependencies": [],
                "dependents": [],
                "inputs": {},
                "outputs": {}
            }
        
        # Build dependencies
        for connection in connections:
            source_id = connection.source_node_id
            target_id = connection.target_node_id
            
            if source_id in graph and target_id in graph:
                graph[target_id]["dependencies"].append({
                    "node_id": source_id,
                    "source_port": connection.source_port_id,
                    "target_port": connection.target_port_id
                })
                graph[source_id]["dependents"].append({
                    "node_id": target_id,
                    "source_port": connection.source_port_id,
                    "target_port": connection.target_port_id
                })
        
        return graph
    
    async def _execute_nodes_in_order(
        self, 
        graph: Dict[str, Dict[str, Any]], 
        context: WorkflowExecutionContext
    ):
        """Execute nodes in topological order"""
        
        executed = set()
        
        # Find nodes with no dependencies (starting points)
        ready_nodes = [
            node_id for node_id, data in graph.items() 
            if not data["dependencies"]
        ]
        
        while ready_nodes:
            current_node_id = ready_nodes.pop(0)
            
            if current_node_id in executed:
                continue
            
            # Execute current node
            node_data = graph[current_node_id]
            node = node_data["node"]
            
            print(f"Executing node: {node.name} ({node.id})")
            
            # Prepare inputs
            inputs = {}
            for dep in node_data["dependencies"]:
                source_node_id = dep["node_id"]
                source_port = dep["source_port"]
                target_port = dep["target_port"]
                
                if source_node_id in context.node_results:
                    source_outputs = context.node_results[source_node_id].get("outputs", {})
                    if source_port in source_outputs:
                        inputs[target_port] = source_outputs[source_port]
            
            # Execute node
            try:
                result = await self._execute_single_node(node, inputs, context)
                context.node_results[node.id] = result
                executed.add(current_node_id)
                
                # Update graph outputs
                graph[current_node_id]["outputs"] = result.get("outputs", {})
                
                # Check if dependent nodes are ready
                for dep in node_data["dependents"]:
                    target_node_id = dep["node_id"]
                    target_data = graph[target_node_id]
                    
                    # Check if all dependencies are satisfied
                    all_deps_ready = all(
                        dep_info["node_id"] in executed 
                        for dep_info in target_data["dependencies"]
                    )
                    
                    if all_deps_ready and target_node_id not in ready_nodes:
                        ready_nodes.append(target_node_id)
                        
            except Exception as e:
                print(f"Node execution failed: {node.name} - {e}")
                context.node_results[node.id] = {
                    "status": "error",
                    "error": str(e),
                    "outputs": {}
                }
    
    async def _execute_single_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute a single workflow node"""
        
        node_start_time = datetime.now()
        
        try:
            if node.type == NodeType.TRIGGER:
                return await self._execute_trigger_node(node, inputs, context)
            elif node.type == NodeType.LLM_CHAT:
                return await self._execute_llm_chat_node(node, inputs, context)
            elif node.type == NodeType.HF_DOWNLOAD:
                return await self._execute_hf_download_node(node, inputs, context)
            elif node.type == NodeType.GITHUB_CLONE:
                return await self._execute_github_clone_node(node, inputs, context)
            elif node.type == NodeType.TOOL_SUGGEST:
                return await self._execute_tool_suggest_node(node, inputs, context)
            elif node.type == NodeType.CONDITION:
                return await self._execute_condition_node(node, inputs, context)
            elif node.type == NodeType.API_CALL:
                return await self._execute_api_call_node(node, inputs, context)
            elif node.type == NodeType.RESPONSE:
                return await self._execute_response_node(node, inputs, context)
            else:
                raise ValueError(f"Unsupported node type: {node.type}")
                
        except Exception as e:
            execution_time = (datetime.now() - node_start_time).total_seconds()
            return {
                "status": "error",
                "error": str(e),
                "execution_time": execution_time,
                "outputs": {}
            }
    
    async def _execute_trigger_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute trigger node"""
        trigger_message = node.config_values.get("trigger_message", "Workflow started")
        
        return {
            "status": "completed",
            "outputs": {
                "output": {
                    "message": trigger_message,
                    "timestamp": datetime.now().isoformat(),
                    "workflow_id": context.workflow_id,
                    "execution_id": context.execution_id
                }
            }
        }
    
    async def _execute_llm_chat_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute LLM chat node"""
        
        message = inputs.get("input_message", "")
        if not message:
            raise ValueError("LLM chat node requires input message")
        
        model_id = node.config_values.get("model_id", "openai-gpt-3.5-turbo")
        temperature = node.config_values.get("temperature", 0.7)
        max_tokens = node.config_values.get("max_tokens", None)
        
        # Generate LLM response
        llm_response = await self.llm_manager.generate_response(
            message=message,
            model_id=model_id,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return {
            "status": "completed",
            "outputs": {
                "output_response": llm_response.content,
                "output_metadata": {
                    "token_info": {
                        "input_tokens": llm_response.token_info.input_tokens,
                        "output_tokens": llm_response.token_info.output_tokens,
                        "total_tokens": llm_response.token_info.total_tokens,
                        "estimated_cost": llm_response.token_info.estimated_cost
                    },
                    "model": llm_response.model,
                    "provider": llm_response.provider,
                    "processing_time": llm_response.processing_time
                }
            }
        }
    
    async def _execute_hf_download_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute HuggingFace download node"""
        
        model_id = inputs.get("model_id", "")
        if not model_id:
            raise ValueError("HF download node requires model_id input")
        
        auto_approve = node.config_values.get("auto_approve", False)
        download_options = node.config_values.get("download_options", {})
        
        if auto_approve:
            # Skip approval and start download directly
            approval_request = await self.model_downloader.request_download_approval(model_id)
            download_id = await self.model_downloader.start_download(
                approval_request["approval_id"],
                model_id,
                download_options
            )
            
            # For workflow, we'll simulate completion
            # In practice, you'd want to poll for completion
            return {
                "status": "completed",
                "outputs": {
                    "download_status": {
                        "download_id": download_id,
                        "status": "started",
                        "model_id": model_id
                    },
                    "local_path": f"models/{model_id.replace('/', '_')}"
                }
            }
        else:
            # Just validate and return approval info
            approval_request = await self.model_downloader.request_download_approval(model_id)
            
            return {
                "status": "completed",
                "outputs": {
                    "download_status": approval_request,
                    "local_path": approval_request["approval_request"]["download_path"]
                }
            }
    
    async def _execute_github_clone_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute GitHub clone node"""
        
        repo_url = inputs.get("repo_url", "")
        if not repo_url:
            raise ValueError("GitHub clone node requires repo_url input")
        
        depth = node.config_values.get("depth", None)
        branch = node.config_values.get("branch", None)
        
        clone_options = {}
        if depth:
            clone_options["depth"] = depth
        if branch:
            clone_options["branch"] = branch
        
        # Start clone
        clone_id = await self.repo_cloner.start_clone(repo_url, clone_options)
        
        # For workflow, we'll simulate completion
        # In practice, you'd want to poll for completion
        return {
            "status": "completed",
            "outputs": {
                "clone_status": {
                    "clone_id": clone_id,
                    "status": "started",
                    "repo_url": repo_url
                },
                "local_path": f"repos/{repo_url.split('/')[-1].replace('.git', '')}",
                "project_info": {
                    "detected": True,
                    "clone_id": clone_id
                }
            }
        }
    
    async def _execute_tool_suggest_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute tool suggestion node"""
        
        query = inputs.get("query", "")
        if not query:
            raise ValueError("Tool suggest node requires query input")
        
        max_results = node.config_values.get("max_results", 6)
        
        suggestions = self.tool_engine.suggest_tools(query, max_results)
        intent = self.tool_engine.analyze_user_intent(query)
        
        return {
            "status": "completed",
            "outputs": {
                "suggestions": suggestions,
                "intent": intent
            }
        }
    
    async def _execute_condition_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute condition node"""
        
        input_data = inputs.get("input", {})
        condition_type = node.config_values.get("condition_type", "equals")
        field_path = node.config_values.get("field_path", "")
        expected_value = node.config_values.get("expected_value", "")
        
        # Simple field path evaluation
        field_value = input_data
        for key in field_path.split('.'):
            if isinstance(field_value, dict) and key in field_value:
                field_value = field_value[key]
            else:
                field_value = None
                break
        
        # Evaluate condition
        result = False
        if condition_type == "equals":
            result = str(field_value) == str(expected_value)
        elif condition_type == "contains":
            result = str(expected_value) in str(field_value)
        elif condition_type == "exists":
            result = field_value is not None
        elif condition_type == "greater_than":
            try:
                result = float(field_value) > float(expected_value)
            except:
                result = False
        elif condition_type == "less_than":
            try:
                result = float(field_value) < float(expected_value)
            except:
                result = False
        
        # Route to appropriate output
        outputs = {}
        if result:
            outputs["true_output"] = input_data
        else:
            outputs["false_output"] = input_data
        
        return {
            "status": "completed",
            "outputs": outputs,
            "condition_result": result
        }
    
    async def _execute_api_call_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute API call node"""
        
        import aiohttp
        
        url = inputs.get("url", "")
        if not url:
            raise ValueError("API call node requires URL input")
        
        method = node.config_values.get("method", "GET")
        headers = node.config_values.get("headers", {})
        timeout = node.config_values.get("timeout", 30)
        body = inputs.get("body", None)
        
        async with aiohttp.ClientSession() as session:
            kwargs = {
                "method": method,
                "url": url,
                "headers": headers,
                "timeout": aiohttp.ClientTimeout(total=timeout)
            }
            
            if body and method in ["POST", "PUT", "PATCH"]:
                kwargs["json"] = body
            
            async with session.request(**kwargs) as response:
                response_data = await response.json() if response.content_type == 'application/json' else await response.text()
                
                return {
                    "status": "completed",
                    "outputs": {
                        "response": response_data,
                        "status": response.status
                    }
                }
    
    async def _execute_response_node(
        self, 
        node: WorkflowNode, 
        inputs: Dict[str, Any], 
        context: WorkflowExecutionContext
    ) -> Dict[str, Any]:
        """Execute response node"""
        
        data = inputs.get("data", {})
        message = inputs.get("message", "")
        format_type = node.config_values.get("format", "json")
        
        # Store final result in context
        context.variables["final_result"] = {
            "data": data,
            "message": message,
            "format": format_type,
            "workflow_id": context.workflow_id,
            "execution_id": context.execution_id
        }
        
        return {
            "status": "completed",
            "outputs": {
                "result": context.variables["final_result"]
            }
        }
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get status of workflow execution"""
        if execution_id not in self.active_executions:
            return None
        
        context = self.active_executions[execution_id]
        
        return {
            "execution_id": execution_id,
            "workflow_id": context.workflow_id,
            "status": context.status,
            "started_at": context.started_at.isoformat(),
            "completed_at": context.completed_at.isoformat() if context.completed_at else None,
            "node_results": context.node_results,
            "final_result": context.variables.get("final_result")
        }
    
    def list_active_executions(self) -> List[Dict[str, Any]]:
        """List all active workflow executions"""
        return [
            self.get_execution_status(execution_id)
            for execution_id in self.active_executions.keys()
        ]
