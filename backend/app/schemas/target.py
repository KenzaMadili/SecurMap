from enum import Enum
from uuid import UUID, uuid4

from pydantic import Field

from app.schemas.common import BaseSchema


class ScopeRuleType(str, Enum):
    exact_domain = "exact_domain"
    wildcard_domain = "wildcard_domain"
    ip_range = "ip_range"


class ScopeRule(BaseSchema):
    rule_id: UUID = Field(default_factory=uuid4)
    rule_type: ScopeRuleType
    value: str  # "example.com", "*.example.com" ou "203.0.113.0/24"


class Target(BaseSchema):
    """Organisation autorisée et ses règles de scope (POST /api/v1/targets)."""

    organization_id: UUID
    name: str
    root_domain: str
    scope_rules: list[ScopeRule]
