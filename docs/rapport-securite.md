# Rapport de scans de sécurité

## Outils et rôle

| Outil | Cible | Stage Jenkins | Seuil bloquant | Rapport archivé |
|---|---|---|---|---|
| **flake8** | Qualité du code | Lint | Toute erreur | (log) |
| **Bandit** | Code Python (SAST) | Sécurité : SAST | Sévérité HIGH | `bandit-report.json` |
| **pip-audit** | Dépendances Python | Sécurité : dépendances | Toute vulnérabilité connue | `pip-audit-report.json` |
| **Trivy fs** | Vulnérabilités + secrets dans le dépôt | Sécurité : Trivy (code et configs) | CRITICAL | log |
| **Trivy config** | Dockerfile, manifestes Kubernetes | idem | Non bloquant (rapport) | `trivy-config-report.txt` |
| **Trivy image** | Image Docker `tasks-api` | Sécurité : Trivy (image) | CRITICAL corrigeable | `trivy-image-report.txt` |

## Résultats mesurés pendant la préparation

| Contrôle | Résultat |
|---|---|
| Bandit sur `app.py` | 0 problème (l'écoute sur `0.0.0.0`, signalée B104, est volontaire dans un conteneur : `# nosec B104`) |
| pip-audit sur `requirements.txt` (`flask==3.1.3`) | Aucune vulnérabilité connue |
| **Démonstration** : pip-audit avec `flask==3.1.0` | **4 alertes** (`PYSEC-2026-1377` corrigée en 3.1.1, `PYSEC-2026-2151` corrigée en 3.1.3) |

> Les résultats Trivy (fichiers, configurations, image) sont à compléter avec **tes** rapports (artefacts du build Jenkins).

## À remplir : Trivy
Copie ici les extraits de `trivy-image-report.txt` et `trivy-config-report.txt` et commente :

| Constat | Sévérité | Composant | Décision (corriger, accepter, hors périmètre) | Justification |
|---|---|---|---|---|
| … | … | … | … | … |

Pistes de commentaire :
- **Image de base** `python:3.12-slim` : les CVE de l'OS sans correctif sont écartées (`--ignore-unfixed`) ; mise à jour régulière de l'image de base.
- **Dockerfile de Jenkins** : il s'exécute en `root` (nécessaire pour le socket Docker dans ce TP) ; Trivy le signale. En production : agent de build isolé, sans accès root au démon.
- **Manifestes Kubernetes** : utilisateur non root, `allowPrivilegeEscalation: false`, toutes les capabilities retirées, `seccompProfile: RuntimeDefault`, requêtes/limites de ressources.

## Exercice de démonstration (boucle DevSecOps)
1. Dans `requirements.txt`, remplace `flask==3.1.3` par `flask==3.1.0`, commit et push.
2. Lance le build : il échoue à la stage **Sécurité : dépendances (pip-audit)**.
3. Capture la console (alertes `PYSEC-…`) et le rapport archivé.
4. Remets `flask==3.1.3`, commit, push : le build repasse au vert.

## Bonnes pratiques mises en œuvre
- Analyse de sécurité **dans** le pipeline (shift-left) avec seuils de blocage explicites.
- Dépendances **épinglées**, séparées entre exécution (`requirements.txt`) et CI (`requirements-dev.txt`).
- Image minimale (`slim`), utilisateur non root, `HEALTHCHECK`.
- Aucun secret dans le dépôt (Trivy `secret`) ; `kubeconfig-kind.yaml` exclu par `.gitignore`.
- Mot de passe Grafana du TP dans un `Secret` Kubernetes (à remplacer hors environnement local).
