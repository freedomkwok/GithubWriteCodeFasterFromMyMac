import inspect
import yaml
from typing import get_type_hints, get_origin, get_args, Union, List, Optional
from pydantic import BaseModel, Field

tools_func = {}

def MCP_Tool_Definition(func):
    """
    Decorator to register the function in tools_func with SGLang-compatible format.
    """
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    # Build SGLang tool schema
    tool_schema = build_sglang_tool_schema(func)
    
    # Register this tool function
    tools_func[func.__name__] = tool_schema
    wrapper._mcp_tool_definition = tool_schema

    return wrapper

def build_sglang_tool_schema(func):
    """Build SGLang-compatible tool schema from function signature."""
    sig = inspect.signature(func)
    type_hints = get_type_hints(func)
    
    # Extract parameters
    properties = {}
    required = []
    
    for name, param in sig.parameters.items():
        param_type = type_hints.get(name, param.annotation)
        param_info = get_parameter_info(name, param_type)
        
        properties[name] = param_info["schema"]
        if param_info["required"]:
            required.append(name)
    
    # Build function schema
    function_schema = {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": func.__doc__ or "No description available",
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
    }
    
    return function_schema

def get_parameter_info(param_name: str, param_type):
    """Extract parameter info in SGLang format."""
    
    # Handle Pydantic models
    if inspect.isclass(param_type) and issubclass(param_type, BaseModel):
        return extract_pydantic_model_fields(param_type)
    
    # Handle Optional types
    if get_origin(param_type) is Union:
        args = get_args(param_type)
        if len(args) == 2 and type(None) in args:
            non_none_type = args[0] if args[1] is type(None) else args[1]
            if inspect.isclass(non_none_type) and issubclass(non_none_type, BaseModel):
                info = extract_pydantic_model_fields(non_none_type)
                info["required"] = False
                return info
    
    # Handle List types
    if get_origin(param_type) is list:
        args = get_args(param_type)
        if args and inspect.isclass(args[0]) and issubclass(args[0], BaseModel):
            return {
                "schema": {
                    "type": "array",
                    "items": {"$ref": f"#/definitions/{args[0].__name__}"},
                    "description": f"List of {args[0].__name__} objects"
                },
                "required": True
            }
    
    # Default fallback for basic types
    type_mapping = {
        str: "string",
        int: "integer", 
        float: "number",
        bool: "boolean",
        list: "array",
        dict: "object"
    }
    
    type_name = type_mapping.get(param_type, "string")
    return {
        "schema": {
            "type": type_name,
            "description": f"Parameter {param_name}"
        },
        "required": True
    }

def extract_pydantic_model_fields(model_class):
    """Extract fields from Pydantic model in SGLang format."""
    if not hasattr(model_class, '__fields__'):
        return {
            "schema": {
                "type": "object",
                "description": f"{model_class.__name__} object"
            },
            "required": True
        }
    
    properties = {}
    required = []
    
    for field_name, field_info in model_class.__fields__.items():
        field_type = field_info.type_
        field_desc = getattr(field_info, 'description', None) or "No description"
        
        # Map Python types to JSON schema types
        if field_type == str:
            json_type = "string"
        elif field_type == int:
            json_type = "integer"
        elif field_type == float:
            json_type = "number"
        elif field_type == bool:
            json_type = "boolean"
        elif field_type == list:
            json_type = "array"
        elif field_type == dict:
            json_type = "object"
        else:
            json_type = "string"
        
        properties[field_name] = {
            "type": json_type,
            "description": field_desc
        }
        
        # Check if field is required
        if field_info.is_required():
            required.append(field_name)
    
    return {
        "schema": {
            "type": "object",
            "properties": properties,
            "required": required
        },
        "required": True
    }

def generate_sglang_config():
    """Generate complete SGLang tool configuration."""
    config = {
        "tools": []
    }
    
    for tool_name, tool_schema in tools_func.items():
        tool_config = {
            "class_name": "verl.tools.gmail_tool.GmailTool",  # Your tool class
            "config": {
                "type": "native",
                "timeout": 3600
            },
            "tool_schema": tool_schema
        }
        config["tools"].append(tool_config)
    
    return config

def save_sglang_config(filename="gmail_tool_config.yaml"):
    """Save the generated config to YAML file."""
    config = generate_sglang_config()
    with open(filename, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    print(f"Saved SGLang config to {filename}")