# Procédure de rollback

## Principe
Le `Deployment` Kubernetes `tasks-api` utilise une stratégie **RollingUpdate** (`maxUnavailable: 0`, `maxSurge: 1`)
et conserve **5 révisions** (`revisionHistoryLimit: 5`). Un déploiement défectueux ne remplace donc jamais
les pods sains tant que les nouveaux ne sont pas `Ready` (sonde `readinessProbe` sur `/health`).

## 1. Détecter l'échec
```
kubectl -n tasks-api rollout status deployment/tasks-api --timeout=60s
kubectl -n tasks-api get pods
```
Signes d'un mauvais déploiement : `ImagePullBackOff`, `ErrImagePull`, `CrashLoopBackOff`, pods `0/1` qui ne passent pas `Ready`,
ou `rollout status` qui expire.

## 2. Rollback automatique (pipeline Jenkins)
Dans la stage **Déploiement (kind)**, si `rollout status` échoue, le pipeline exécute `kubectl rollout undo`,
attend le retour à la normale, puis termine en **échec** (build rouge) afin d'alerter l'équipe.
Démonstration : lancer le job avec `DEPLOY` et `SIMULATE_BAD_DEPLOY` cochés (image inexistante `tasks-api:9.9.9`).

## 3. Rollback manuel
Historique des révisions :
```
kubectl -n tasks-api rollout history deployment/tasks-api
```
Retour à la révision précédente :
```
kubectl -n tasks-api rollout undo deployment/tasks-api
```
Retour à une révision précise :
```
kubectl -n tasks-api rollout undo deployment/tasks-api --to-revision=<N>
```
Suivi et contrôle :
```
kubectl -n tasks-api rollout status deployment/tasks-api
kubectl -n tasks-api get deployment tasks-api -o jsonpath="{.spec.template.spec.containers[0].image}"
```

## 4. Vérifier après rollback
- Les 2 pods sont `Running 1/1`.
- `GET http://localhost:30080/health` renvoie `{"status":"ok"}`.
- La colonne `CHANGE-CAUSE` de l'historique indique la version redéployée (annotation posée par Jenkins).

## 5. Analyse et prévention
1. Récupérer les logs : `kubectl -n tasks-api logs <pod>` et la sortie console du build Jenkins.
2. Corriger dans Git, relancer le pipeline : les scans et les tests bloquent le code défectueux **avant** le déploiement.
3. Rappel : l'image précédente reste disponible dans le cluster ; en cloud, conserver les tags dans le registre (ACR) pour permettre le retour arrière.

## Résultat observé pendant le TP
Mauvaise image `tasks-api:9.9.9` : le nouveau pod passe en `ErrImagePull` / `ImagePullBackOff`, les 2 anciens pods continuent
de servir ; `kubectl rollout undo` rétablit `tasks-api:1.0.0` (historique : révisions 2 et 3).
