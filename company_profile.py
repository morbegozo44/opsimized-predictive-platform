from dataclasses import dataclass, asdict, field
from typing import Dict, Any
from .assumptions import Assumptions, to_dict

@dataclass
class CompanyProfile:
    name: str
    mapping: Dict[str, str] = field(default_factory=dict)  # standard_field -> uploaded_column
    variable_definitions: Dict[str, str] = field(default_factory=dict)  # standard_field -> definition
    assumptions: Dict[str, Any] = field(default_factory=lambda: to_dict(Assumptions()))

def to_json(profile: CompanyProfile) -> dict:
    return asdict(profile)
