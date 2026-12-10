# Pack DevSecOps : mode d'emploi (à suivre dans l'ordre)

Ce pack complète ton dossier `tp-jenkins`. Extrais-le **dans** `C:\Users\ASUS\Downloads\tp-jenkins`
et accepte de **remplacer** les fichiers existants (`Jenkinsfile`, `Dockerfile`, `docker-compose.yml`,
`Dockerfile.app`, `app.py`, `test_app.py`, `requirements.txt`, `.gitignore`, `.dockerignore`, `k8s/deployment.yaml`).

## Ce qui change

| Fichier | Nouveauté |
|---|---|
| `app.py` | Endpoint `/metrics` (Prometheus) |
| `requirements.txt` / `requirements-dev.txt` | Dépendances d'exécution séparées des outils de CI (Bandit, pip-audit) |
| `Jenkinsfile` | Bandit, pip-audit, Trivy, build de l'image, déploiement sur kind avec rollback automatique |
| `Dockerfile` (Jenkins) | + Docker CLI, kubectl, Trivy |
| `docker-compose.yml` | + socket Docker, kubeconfig, réseau `kind` |
| `k8s/deployment.yaml` | Annotations `prometheus.io/*` |
| `k8s/monitoring/` | Prometheus + Grafana + dashboard |
| `docs/` | Schémas, rollback, sécurité, coûts Azure, trame de recette |

## Étape 1 : pousser le code
```
cd C:\Users\ASUS\Downloads\tp-jenkins
git add .
git commit -m "Pack DevSecOps"
git push
```
(une commande à la fois). Le `.gitignore` empêche d'envoyer `kubeconfig-kind.yaml` et les rapports.

## Étape 2 : donner à Jenkins l'accès au cluster kind
Le cluster `tp-cluster` doit exister (`kubectl get nodes`). Génère un kubeconfig **interne** :

PowerShell :
```
kind get kubeconfig --name tp-cluster --internal | Out-File -Encoding ascii kubeconfig-kind.yaml
```
Invite de commandes classique (`cmd`) :
```
kind get kubeconfig --name tp-cluster --internal > kubeconfig-kind.yaml
```
Vérifie que le fichier existe (`dir kubeconfig-kind.yaml`) : s'il n'existe pas, Docker créerait un **dossier** à sa place.

## Étape 3 : reconstruire Jenkins (outils DevSecOps)
```
docker compose up -d --build
```
Le build télécharge ~300 Mo (Docker CLI, kubectl, Trivy) : garde internet actif. Tes jobs et builds sont **conservés** (volume `jenkins_home`).
Si Docker répond `network kind declared as external, but could not be found`, le cluster kind n'existe pas : recrée-le (`kind create cluster --config kind-config.yaml`).

Vérifie les outils dans le conteneur :
```
docker exec jenkins-tp docker --version
docker exec jenkins-tp kubectl get nodes
docker exec jenkins-tp trivy --version
```
`kubectl get nodes` doit lister `tp-cluster-control-plane` en `Ready`.

## Étape 4 : lancer le pipeline
1. Jenkins → job `tp-jenkins` → **Lancer un build** (1er build : Jenkins découvre les paramètres, `DEPLOY` vaut `false`).
2. Le menu devient **Build with Parameters** (« Lancer un build avec des paramètres »).
3. **Build n°1 : sans déploiement** (`DEPLOY` décoché) : lint, tests, Bandit, pip-audit, Trivy, build de l'image. Tout doit être vert.
4. **Build n°2 : déploiement** (`DEPLOY` coché) : l'image est chargée dans kind, déployée, puis testée (`/health`).
5. **Build n°3 : démo du rollback** (`DEPLOY` et `SIMULATE_BAD_DEPLOY` cochés) : le déploiement échoue, Jenkins exécute `rollout undo`, le build est rouge mais l'appli reste en ligne.
6. Archive : ouvre chaque build → **Artefacts** : rapports Bandit, pip-audit, Trivy.

## Étape 5 : supervision (Prometheus + Grafana)
```
kubectl apply -f k8s/monitoring/00-namespace.yaml
kubectl apply -f k8s/monitoring/
kubectl get pods -n monitoring
```
Attends 2 pods `Running 1/1` (les images `prom/prometheus` et `grafana/grafana` sont téléchargées par le cluster).

Dans **deux** fenêtres PowerShell (chacune reste ouverte) :
```
kubectl port-forward -n monitoring svc/grafana 3000:3000
```
```
kubectl port-forward -n monitoring svc/prometheus 9090:9090
```
- Prometheus : http://localhost:9090/targets : les 2 pods `tasks-api` doivent être **UP**.
- Grafana : http://localhost:3000 (identifiants : `admin` / `TpGrafana-2026`), dossier **TP DevSecOps**, tableau **Tasks API - supervision**.

Génère du trafic pour animer les graphiques (PowerShell) :
```
1..300 | ForEach-Object { curl.exe -s http://localhost:30080/tasks | Out-Null; curl.exe -s http://localhost:30080/health | Out-Null }
```

## Étape 6 : captures pour le rapport
Liste dans `docs/rapport-recette.md` (colonne « Preuve »).

## Dépannage rapide

| Symptôme | Cause probable | Solution |
|---|---|---|
| `trivy` : `TOOMANYREQUESTS` ou erreur de base de données | Limite de téléchargement du registre | Relancer le build 5 minutes plus tard |
| `docker: command not found` dans Jenkins | Image Jenkins non reconstruite | `docker compose up -d --build` |
| `permission denied ... docker.sock` | Conteneur non root | Vérifier `user: root` dans `docker-compose.yml` |
| `Unable to connect to the server` (kubectl) | kubeconfig absent ou externe | Refaire l'étape 2 avec `--internal`, puis `docker compose up -d` |
| Pods Prometheus/Grafana en `ImagePullBackOff` | Réseau coupé | Vérifier internet, `kubectl get pods -n monitoring` après 2 minutes |
| Cibles Prometheus vides | Pods `tasks-api` sans annotations | Redéployer via Jenkins (`DEPLOY`) |
