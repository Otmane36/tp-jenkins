# Étape suivante : image Docker + Kubernetes (kind) en local

Ajoute ces fichiers à la racine de ton dossier `tp-jenkins` (à côté de `app.py`) :
`Dockerfile.app`, `.dockerignore`, `kind-config.yaml`, dossier `k8s/`.

> `Dockerfile` (existant) = image de **Jenkins**. `Dockerfile.app` = image de **l'application**.

## 1. Installer kind et kubectl (PowerShell, une commande à la fois)

```
winget install Kubernetes.kind
winget install Kubernetes.kubectl
```
Ferme et rouvre PowerShell, puis vérifie :
```
kind --version
kubectl version --client
```

## 2. Construire l'image de l'appli
```
docker build -f Dockerfile.app -t tasks-api:1.0.0 .
```

## 3. Créer le cluster Kubernetes local
```
kind create cluster --config kind-config.yaml
kubectl get nodes
```
Le nœud `tp-cluster-control-plane` doit être `Ready`.

## 4. Charger l'image dans le cluster et déployer
```
kind load docker-image tasks-api:1.0.0 --name tp-cluster
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
kubectl get pods -n tasks-api
```
Attends que les 2 pods soient `Running` et `1/1`.

## 5. Tester l'API
Ouvre http://localhost:30080/health : tu dois voir `{"status":"ok"}`.
```
curl http://localhost:30080/tasks
```

## 6. Rollback (pour le livrable « procédure de rollback »)
Historique des révisions :
```
kubectl rollout history deployment/tasks-api -n tasks-api
```
Simule une mauvaise version (image inexistante) :
```
kubectl set image deployment/tasks-api tasks-api=tasks-api:9.9.9 -n tasks-api
kubectl rollout status deployment/tasks-api -n tasks-api --timeout=30s
kubectl get pods -n tasks-api
```
Les nouveaux pods sont en `ErrImageNeverPull` / `ImagePullBackOff`, mais les anciens continuent de servir (rolling update). Reviens en arrière :
```
kubectl rollout undo deployment/tasks-api -n tasks-api
kubectl rollout status deployment/tasks-api -n tasks-api
```

## 7. Nettoyage
```
kind delete cluster --name tp-cluster
```

## Suite prévue
- Stage Jenkins qui construit l'image et scanne avec Trivy
- Stage de déploiement `kubectl apply`
- Prometheus + Grafana
