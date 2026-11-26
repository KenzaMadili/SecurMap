from datetime import datetime, timezone
from uuid import uuid4

from app.discovery.models import ScopeRule, Target
from app.discovery.scope import evaluate_scope
from app.schemas.asset import Asset, ScopeStatus

NOW = datetime(2026, 11, 26, tzinfo=timezone.utc)
ORG = uuid4()


def make_target(*rules):
    return Target(
        organization_id=ORG,
        name="Example",
        root_domain="example.com",
        scope_rules=list(rules),
    )


def make_asset(asset_type, value):
    return Asset(
        organization_id=ORG,
        asset_type=asset_type,
        value=value,
        first_seen=NOW,
        last_seen=NOW,
    )


def test_exact_rule_gives_in_scope():
    rule = ScopeRule(rule_type="exact_domain", value="example.com")
    status, rule_id = evaluate_scope(make_asset("domain", "example.com"), make_target(rule))
    assert status == ScopeStatus.in_scope
    assert rule_id == rule.rule_id


def test_wildcard_matches_deep_subdomain():
    rule = ScopeRule(rule_type="wildcard_domain", value="*.example.com")
    status, _ = evaluate_scope(make_asset("subdomain", "a.b.example.com"), make_target(rule))
    assert status == ScopeStatus.in_scope


def test_wildcard_does_not_cover_the_apex_domain():
    rule = ScopeRule(rule_type="wildcard_domain", value="*.example.com")
    status, _ = evaluate_scope(make_asset("domain", "example.com"), make_target(rule))
    assert status == ScopeStatus.pending_review


def test_related_domain_without_rule_is_pending():
    status, rule_id = evaluate_scope(make_asset("subdomain", "dev.example.com"), make_target())
    assert status == ScopeStatus.pending_review
    assert rule_id is None


def test_unrelated_domain_is_out_of_scope():
    status, _ = evaluate_scope(make_asset("domain", "autre-site.org"), make_target())
    assert status == ScopeStatus.out_of_scope


def test_ip_in_range_is_in_scope():
    rule = ScopeRule(rule_type="ip_range", value="203.0.113.0/24")
    status, _ = evaluate_scope(make_asset("ip_address", "203.0.113.7"), make_target(rule))
    assert status == ScopeStatus.in_scope