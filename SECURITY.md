# Politique de sécurité

## Principe : reconnaissance passive uniquement

SecurMap n'effectue **aucun test direct** sur les actifs surveillés : pas de scan de ports,
pas de récupération de bannières par connexion, pas de handshake TLS, pas de requête de
vérification, pas d'accès à des buckets cloud, aucune exploitation. Seules des sources
tierces (Certificate Transparency, Shodan, Censys, Amass en mode passif, NVD) sont interrogées.

## Autorisation et scope

- Un domaine découvert dans une source publique n'est **pas** automatiquement autorisé.
- Le scope est défini par des règles approuvées au niveau de l'organisation.
- Les assets `out_of_scope` ou `pending_review` ne déclenchent aucune collecte supplémentaire.
- Les cibles de démonstration doivent être contrôlées par l'équipe ou couvertes par un programme
  dont le scope et les règles ont été vérifiés.

## Secrets

- Ne jamais committer de clé API (Shodan, Censys, NVD) ni de mot de passe (Neo4j).
- Le fichier `.env` est ignoré par Git ; seul `.env.example` (valeurs fictives) est versionné.
- Limiter les permissions et quotas des clés. Aucune donnée personnelle dans les fixtures et tests.
- Contrôles automatiques recommandés : Gitleaks, Bandit, pip-audit, Trivy.

## Signaler une vulnérabilité

Ouvrir une *issue* privée ou contacter directement les responsables du dépôt, sans publier
de détails exploitables avant correction.
