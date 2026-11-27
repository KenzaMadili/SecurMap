# Module Discovery (Membre 1)

Découverte **passive** des actifs externes d'une organisation. Aucune connexion
directe à la cible : seules des sources tierces sont interrogées.

## Interface publique

```python
from app.discovery.service import discover, discover_assets

result = discover(target, ["crt_sh", "shodan"], scan_id)
result.assets            # list[Asset], scope déjà évalué
result.observations      # list[Observation], avec provenance
result.sources_failed    # {"shodan": "clé API Shodan invalide"}
result.status            # "completed" | "partial" | "failed"
```

`discover_assets(target, sources)` renvoie uniquement la liste d'assets.

## Sources supportées

| Source | Fournit | Clé API |
|---|---|---|
| `crt_sh` | sous-domaines issus des certificats (Certificate Transparency) | non |
| `shodan` | enregistrements DNS A/AAAA, IP associées, ports signalés | oui |

## Variables d'environnement

| Variable | Rôle |
|---|---|
| `SHODAN_API_KEY` | clé API Shodan. Sans elle, la source `shodan` échoue proprement. |

Ne jamais committer de clé. Définir la variable dans un `.env` ignoré par Git.

## Règles de scope

- Règle correspondante → `in_scope` (+ `matched_scope_rule_id`)
- Domaine lié à la cible sans règle → `pending_review`
- Domaine sans lien avec la cible → `out_of_scope`
- Cas ambigu (ex. IP sans règle) → `pending_review`

Un wildcard `*.example.com` ne couvre pas `example.com` lui-même.

## Limites connues

- La valeur de `confidence` (0.8 crt.sh, 0.7 Shodan) est **provisoire** : la méthode
  de calcul reste à définir avec l'équipe.
- Les données publiques ne garantissent ni fraîcheur ni exhaustivité.
- Une absence dans une source n'est jamais une preuve de disparition (relève du Membre 2).
- Shodan : l'accès à l'API DNS dépend du plan du compte.
- Amass passif : non implémenté.

## Sources passives : ce que chacune apporte et ses limites

> Les capacités des fournisseurs dépendent de leur plan, de leurs quotas et de leurs
> conditions d'utilisation. Elles sont à revérifier au moment du développement.

| Donnée recherchée | crt.sh | Shodan | Censys (si accès) | Amass passif |
|---|---|---|---|---|
| Sous-domaines | oui (noms des certificats) | oui (DNS) | oui (certificats) | oui (agrège plusieurs sources) |
| Adresses IP associées | non | oui | oui | selon les sources |
| Certificats (émetteur, dates) | oui | non | oui | non |
| Services / ports exposés | non | ports signalés | oui | non |
| Technologies et versions | non | via les bannières (hors endpoint DNS) | via les services | non |
| Ressources cloud | non | indices via organisation / ASN | indices via ASN | non |

### Limites générales

- **Fraîcheur** : une donnée publique peut dater de plusieurs mois. On conserve donc
  toujours `observed_at` (date de la source) et `collected_at` (date de collecte).
- **Exhaustivité** : aucune source ne garantit de tout voir. L'absence dans une source
  ne prouve pas qu'un asset a disparu.
- **Noms de certificats** : un certificat peut citer un nom qui ne pointe plus vers rien,
  ou un wildcard (`*.example.com`) qui ne dit rien des sous-domaines réels.
- **Technologies et versions** : ces champs sont souvent absents. Quand ils existent, ils
  viennent de bannières déjà collectées par la source et peuvent être périmés.
  Toute corrélation CVE faite dessus reste `potential` ou `unverified`.
- **Cloud** : on ne peut exploiter que des indices fournis par des tiers. Aucune tentative
  d'accès direct à un bucket ou à une ressource n'est faite.
- **Quotas et conditions d'utilisation** : chaque connecteur applique timeout et retries
  limités, et doit respecter les règles du fournisseur.

### Proposition de contrat pour les technologies (à valider avec le Membre 2)

Quand une source fournit un produit et une version, l'observation attendue est :

```json
{
  "observation_type": "technology",
  "data": {
    "product": "nginx",
    "version": "1.18.0",
    "cpe": "cpe:2.3:a:f5:nginx:1.18.0",
    "port": 443,
    "evidence": "bannière signalée par la source"
  }
}
```

`version` et `cpe` sont facultatifs. Si la version est absente, le Membre 2 ne doit pas
chercher de CVE sur une version supposée.

## Tests

```bash
cd backend
python -m pytest -v
```
Les tests n'utilisent aucun réseau (réponses simulées).