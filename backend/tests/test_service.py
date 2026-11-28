from uuid import uuid4

from app.discovery.crtsh import normalize_crtsh
from app.discovery.crtsh_client import SourceError
from app.discovery.models import ScopeRule, Target
from app.discovery.service import discover

TARGET = Target(
    organization_id=uuid4(),
    name="Example",
    root_domain="example.com",
    scope_rules=[
        ScopeRule(rule_type="exact_domain", value="example.com"),
        ScopeRule(rule_type="wildcard_domain", value="*.example.com"),
    ],
)


def fake_source(name_value):
    def fetcher(target, scan_id):
        records = [{"id": 1, "name_value": name_value}]
        return normalize_crtsh(records, target.root_domain, target.organization_id, scan_id)
    return fetcher


def failing_source(target, scan_id):
    raise SourceError("source indisponible")


def test_same_asset_from_two_sources_is_merged():
    fetchers = {
        "a": fake_source("api.example.com"),
        "b": fake_source("api.example.com\nwww.example.com"),
    }
    result = discover(TARGET, ["a", "b"], uuid4(), fetchers=fetchers)

    assert sorted(a.value for a in result.assets) == [
        "api.example.com", "example.com", "www.example.com",
    ]
    ids = {a.asset_id for a in result.assets}
    assert all(o.asset_id in ids for o in result.observations)
    root = next(a for a in result.assets if a.value == "example.com")
    subs = [a for a in result.assets if a.value != "example.com"]
    assert all(s.parent_asset_id == root.asset_id for s in subs)
    assert all(a.scope_status == "in_scope" for a in result.assets)
    assert result.status == "completed"


def test_one_failing_source_gives_partial():
    fetchers = {"ok": fake_source("api.example.com"), "ko": failing_source}
    result = discover(TARGET, ["ok", "ko"], uuid4(), fetchers=fetchers)

    assert result.sources_succeeded == ["ok"]
    assert "ko" in result.sources_failed
    assert result.status == "partial"
    assert len(result.assets) > 0


def test_unsupported_source_is_reported():
    result = discover(TARGET, ["censys"], uuid4())
    assert result.sources_failed == {"censys": "source non supportée"}
    assert result.status == "failed"
    assert result.assets == []

def test_shodan_is_registered_but_fails_cleanly_without_key(monkeypatch):
    monkeypatch.delenv("SHODAN_API_KEY", raising=False)
    result = discover(TARGET, ["shodan"], uuid4())
    assert "absente" in result.sources_failed["shodan"]
    assert result.status == "failed"

def test_amass_is_registered_and_failure_is_reported(monkeypatch):
    from app.discovery import service

    def boom(domain):
        raise SourceError("Docker introuvable")

    monkeypatch.setattr(service, "fetch_amass", boom)
    result = discover(TARGET, ["amass"], uuid4())
    assert "Docker" in result.sources_failed["amass"]
    assert result.status == "failed"