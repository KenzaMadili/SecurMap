# Les modèles Target / ScopeRule sont des contrats partagés : ils vivent dans
# app/schemas/target.py. Ce fichier ne sert qu'à garder les anciens imports valides.
from app.schemas.target import ScopeRule, ScopeRuleType, Target  # noqa: F401
