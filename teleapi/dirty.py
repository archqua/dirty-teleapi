from inspect import Parameter, signature
from typing import Any, Callable, Optional, Type, get_origin
from pydantic import BaseModel, create_model, Field

def Payload(func: Callable) -> Type[BaseModel]:
    """
    Create Payload pydantic model for an API method.
    Resulting model uses only kwargs.
    """
    sig = signature(func)
    
    fields = {}
    for param_name, param in sig.parameters.items():
        if param_name == 'self':
            continue
        if param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
            continue
        
        ann = param.annotation if param.annotation is not Parameter.empty else Any
        default = param.default if param.default is not Parameter.empty else ...
        
        fields[param_name] = (ann, Field(default=default))
    
    return create_model(f"{func.__name__}_Payload", **fields)


def assign_payloads(cls: Type[Any]) -> Type[Any]:
    """
    Decorator to assign `.Payload` attribute to methods.
    Intended to be used on Teleapi class (no async methods).
    """
    for method_name, method in cls.__dict__.items():
        if callable(method) and not method_name.startswith('_'):
            setattr(
                getattr(cls, method_name),
                "Payload", 
                Payload(method),
            )
    return cls
