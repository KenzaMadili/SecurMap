import ipaddress
from uuid import UUID

from app.discovery.models import ScopeRule, ScopeRuleType, Target
from app.schemas.asset import Asset, AssetType, ScopeStatus

DOMAIN_TYPES = (AssetType.domain, AssetType.subdomain)


def _norm(value: str) -> str:
    return value.lower().strip().rstrip(".")


def _rule_matches(rule: ScopeRule, asset: Asset) -> bool:
    value = _norm(asset.value)
    if rule.rule_type == ScopeRuleType.exact_domain:
        return asset.asset_type in DOMAIN_TYPES and value == _norm(rule.value)
    if rule.rule_type == ScopeRuleType.wildcard_domain:
        # "*.example.com" couvre les sous-domaines (tous niveaux), pas example.com lui-même
        base = _norm(rule.value).removeprefix("*.")
        return asset.asset_type in DOMAIN_TYPES and value.endswith("." + base)
    if rule.rule_type == ScopeRuleType.ip_range:
        if asset.asset_type != AssetType.ip_address:
            return False
        try:
            return ipaddress.ip_address(asset.value) in ipaddress.ip_network(
                rule.value, strict=False
            )
        except ValueError:
            return False
    return False


def evaluate_scope(asset: Asset, target: Target) -> tuple[ScopeStatus, UUID | None]:
    for rule in target.scope_rules:
        if _rule_matches(rule, asset):
            return ScopeStatus.in_scope, rule.rule_id

    if asset.asset_type in DOMAIN_TYPES:
        value, root = _norm(asset.value), _norm(target.root_domain)
        if value == root or value.endswith("." + root):
            return ScopeStatus.pending_review, None  # lié à la cible, non autorisé
        return ScopeStatus.out_of_scope, None

    return ScopeStatus.pending_review, None  # cas ambigu : on ne tranche pas seul


def apply_scope(assets: list[Asset], target: Target) -> list[Asset]:
    result = []
    for asset in assets:
        status, rule_id = evaluate_scope(asset, target)
        result.append(
            asset.model_copy(
                update={"scope_status": status, "matched_scope_rule_id": rule_id}
            )
        )
    return result