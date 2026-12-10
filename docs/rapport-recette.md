# Rapport de recette final : TP Jenkins DevSecOps Cloud

| | |
|---|---|
| **Étudiant** | Otmane Ramzi |
| **Formation** | Master Cybersécurité & Cloud, ESTIAM |
| **Date de recette** | …/12/2026 |
| **Dépôt** | https://github.com/Otmane36/tp-jenkins |

## 1. Objet et périmètre
Livraison continue sécurisée d'une API REST (Flask, « Tasks API ») : intégration continue (Jenkins), analyses de sécurité
(Bandit, pip-audit, Trivy), conteneurisation (Docker), déploiement sur Kubernetes (kind), supervision (Prometheus, Grafana),
retour arrière, estimation du coût d'un déploiement sur Azure.

## 2. Environnement de recette

| Composant | Version / détail |
|---|---|
| Poste | Windows 10 (build 19045), Docker Desktop, WSL 2 |
| Jenkins | LTS (conteneur `jenkins-tp`) avec Python 3, Docker CLI, kubectl, Trivy |
| Cluster Kubernetes | kind, cluster `tp-cluster`, nœud `kindest/node v1.37.0` |
| Application | Python 3.12, Flask 3.1.3, gunicorn |
| Supervision | Prometheus 2.55.1, Grafana 11.3.1 |

## 3. Cas de test

| ID | Objectif | Résultat attendu | Résultat obtenu | Statut | Preuve |
|---|---|---|---|---|---|
| R01 | Pipeline CI nominal | Toutes les stages vertes, 7 tests réussis | Builds #1 et #4 verts (Checkout, Setup, Lint, Test, Package) | OK | Capture du build #4, Pipeline Overview |
| R02 | Détection d'un test en échec | Stage Test rouge, pipeline interrompu | Build #2 rouge : `test_volontairement_faux` en échec, Package non exécutée | OK | Captures build #2 (résumé, console) |
| R03 | Détection d'une erreur de lint | Stage Lint rouge | … | … | … |
| R04 | SAST Bandit | Aucune faille HIGH ; rapport archivé | … | … | … |
| R05 | Audit des dépendances sain | pip-audit sans vulnérabilité | … | … | … |
| R06 | Détection d'une dépendance vulnérable (`flask==3.1.0`) | Stage pip-audit rouge, alertes `PYSEC-…` | … | … | … |
| R07 | Scan Trivy (fichiers, configs, image) | Pas de CRITICAL corrigeable ; rapports archivés | … | … | … |
| R08 | Construction de l'image | `tasks-api:<n>` créée | … | … | … |
| R09 | Déploiement Kubernetes nominal | 2 pods `Running 1/1`, `/health` = `{"status":"ok"}` | Validé sur `tasks-api:1.0.0` | OK | Capture `kubectl get all -n tasks-api`, page `/health` |
| R10 | Rollback automatique (`SIMULATE_BAD_DEPLOY`) | Build rouge, `rollout undo`, appli toujours en ligne | … | … | … |
| R11 | Rollback manuel | Retour à `tasks-api:1.0.0` | `ErrImagePull` sur `9.9.9`, anciens pods intacts, `rollout undo` réussi (révisions 2 et 3) | OK | Captures de la console kubectl |
| R12 | Résilience : suppression d'un pod | Pod recréé, service continu | … | … | … |
| R13 | Supervision | Cibles Prometheus UP, dashboard Grafana alimenté | … | … | … |

Commande du test R12 : `kubectl -n tasks-api delete pod <nom-d-un-pod>` puis `kubectl -n tasks-api get pods -w` pendant que `/health` répond.

## 4. Anomalies rencontrées et résolution

| # | Anomalie | Cause | Résolution |
|---|---|---|---|
| 1 | Docker Desktop : « Virtual Machine Platform is not enabled » | Fonctionnalité Windows désactivée | `Enable-WindowsOptionalFeature` + `wsl --install`, redémarrage |
| 2 | Build Docker en échec sur `apt-get update`, `wsl --update` en timeout | Perte de connexion internet | Rétablissement du réseau (partage de connexion USB) |
| 3 | `kind create cluster` : `unexpected EOF` au téléchargement de l'image du nœud | Coupure réseau | `docker pull kindest/node`, suppression et recréation du cluster |
| 4 | Build #3 toujours rouge après correction | Correction non enregistrée avant le commit | Nouveau commit, build #4 vert |
| … | … | … | … |

## 5. Recommandations et pistes d'amélioration
- Remplacer le conteneur Jenkins root par un agent de build isolé ; webhooks GitHub à la place du Poll SCM.
- Signer les images et utiliser un registre privé (ACR) avec politique de rétention.
- Ajouter des alertes Prometheus (taux d'erreur 5xx, latence p95) et un `HorizontalPodAutoscaler`.
- Déployer sur AKS (estimation : `docs/estimation-couts-azure.md`).

## 6. Conclusion
Synthèse en 5 lignes : objectifs atteints, taux de réussite des cas de test (… / 13), points de vigilance, décision de mise en service.

## Annexes
- Schémas d'architecture : `docs/schemas/`
- Procédure de rollback : `docs/procedure-rollback.md`
- Rapport de scans de sécurité : `docs/rapport-securite.md`
- Estimation des coûts Azure : `docs/estimation-couts-azure.md`
- Captures Jenkins et Grafana : …
