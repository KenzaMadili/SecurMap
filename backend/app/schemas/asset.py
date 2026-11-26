from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import Field

from app.schemas.common import BaseSchema


class AssetType(str, Enum):
    domain = "domain"
    subdomain = "subdomain"
    ip_address = "ip_address"
    service = "service"
    certificate = "certificate"
    technology = "technology"
    cloud_asset = "cloud_asset"


class ScopeStatus(str, Enum):
    in_scope = "in_scope"
    out_of_scope = "out_of_scope"
    pending_review = "pending_review"


class Asset(BaseSchema):
    asset_id: UUID = Field(default_factory=uuid4)
    organization_id: UUID
    asset_type: AssetType
    value: str
    parent_asset_id: UUID | None = None
    first_seen: datetime
    last_seen: datetime
    scope_status: ScopeStatus = ScopeStatus.pending_review
    matched_scope_rule_id: UUID | None = None
    metadata: dict = Field(default_factory=dict)