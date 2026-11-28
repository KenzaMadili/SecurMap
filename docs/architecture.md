# Architecture

## Style : monolithe modulaire

Un seul backend Python, organisé en modules métier. Les modules échangent des **objets
Pydantic** par appels Python internes (jamais par HTTP entre eux). Les tâches longues ou
planifiées tournent dans des workers Celery.

```
React (Dashboard)
   | HTTP / JSON
FastAPI (/api/v1)
   +-- discovery  (Membre 1)
   +-- analysis   (Membre 2)
   +-- database   (Membre 3)
   +-- Celery tasks <- Redis <- Celery Beat
   +-- Neo4j
```

## Flux d'une exécution

1. React appelle `POST /api/v1/scans` ; FastAPI crée un `Scan` (`pending`) et met une tâche en file.
2. Un worker exécute `discover(...)` (Membre 1) : assets + observations, scope évalué.
3. Persistance dans Neo4j (Membre 3).
4. Corrélation CVE, comparaison avec l'état précédent, génération d'alertes (Membre 2).
5. Persistance des résultats ; le frontend lit l'état via l'API.

## Principes

- Passif uniquement (voir `SECURITY.md`).
- Une source indisponible donne un scan `partial`, jamais un plantage.
- Une absence dans une source n'est jamais une preuve de disparition.
- Une correspondance CVE passive reste `potential` ou `unverified`.
- Provenance et fraîcheur conservées : `source`, `observed_at`, `collected_at`.

## Interfaces Python entre modules

| Fonction | Responsable | Entrée -> sortie |
|---|---|---|
| `discover(target, sources, scan_id)` | Membre 1 | Target -> `DiscoveryResult` (assets, observations, statut) |
| `discover_assets(target, sources)` | Membre 1 | Target -> `list[Asset]` |
| `enrich_assets()`, `correlate_vulnerabilities()` | Membre 2 | observations -> `list[Finding]` |
| `compare_snapshots()` | Membre 2 | états -> `list[ChangeEvent]` |
| `generate_alerts()` | Membre 2 | findings + events -> `list[Alert]` |
| `upsert_assets()`, `store_*()` | Membre 3 | objets -> résultat de persistance |
| `get_attack_graph()` | Membre 3 | filtres -> nœuds et arêtes |
