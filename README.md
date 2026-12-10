# TP Jenkins : ton premier pipeline CI (niveau débutant)

Tu vas lancer Jenkins dans Docker, brancher un repo Git et faire tourner un pipeline qui **installe → lint → teste → package** une mini API Flask de gestion de tâches.

## Contenu du repo

| Fichier | Rôle |
|---|---|
| `app.py` | L'API Flask (`/health`, `/tasks`) |
| `test_app.py` | Les tests pytest |
| `requirements.txt` | Dépendances (flask, pytest, flake8) |
| `Jenkinsfile` | Le pipeline déclaratif |
| `Dockerfile` | Jenkins LTS + Python |
| `docker-compose.yml` | Lance Jenkins sur le port 8080 |

## Prérequis

- Docker + Docker Compose
- Un compte GitHub (ou GitLab)
- Git

## Partie 1 : Lancer Jenkins

```bash
docker compose up -d --build
docker exec jenkins-tp cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Ouvre http://localhost:8080 et colle le mot de passe affiché.
2. Choisis **Install suggested plugins** (attends la fin).
3. Crée ton utilisateur admin.

## Partie 2 : Pousser le repo sur GitHub

```bash
git init
git add .
git commit -m "TP Jenkins"
git branch -M main
git remote add origin https://github.com/<ton-user>/tp-jenkins.git
git push -u origin main
```

> Repo public = pas besoin de credentials dans Jenkins. Si tu le mets en privé, ajoute un token dans *Manage Jenkins → Credentials*.

## Partie 3 : Créer le pipeline

1. **New Item** → nom `tp-jenkins` → **Pipeline** → OK.
2. Section **Pipeline** :
   - Definition : **Pipeline script from SCM**
   - SCM : **Git**
   - Repository URL : l'URL de ton repo
   - Branch : `*/main`
   - Script Path : `Jenkinsfile`
3. **Save**, puis **Build Now**.

Observe :
- la **Stage View** (chaque étape en vert/rouge) ;
- **Console Output** (les logs complets) ;
- **Test Result** (rapport pytest) ;
- l'archive `tasks-api-<n>.tar.gz` dans les artefacts du build.

> Alternative sans Git : dans le job, choisis **Pipeline script** et colle le contenu du Jenkinsfile. Le `checkout scm` ne marchera pas, remplace-le par `git url: '<ton-repo>', branch: 'main'`.

## Partie 4 : Exercices

1. **Lire le Jenkinsfile** : explique avec tes mots le rôle de `agent`, `stages`, `steps`, `post`.
2. **Casser un test** : décommente `test_volontairement_faux`, commit, push, relance. Quelle stage échoue ? Que montre *Test Result* ? Corrige ensuite.
3. **Casser le lint** : ajoute une variable inutilisée dans `app.py`. Quelle stage échoue ?
4. **Ajouter une route** `DELETE /tasks/<id>` dans `app.py` avec ses tests, et vérifie que le pipeline passe.
5. **Ajouter un paramètre** : bloc `parameters { booleanParam(name: 'RUN_LINT', defaultValue: true) }` et condition `when { expression { params.RUN_LINT } }` sur la stage Lint.
6. **Déclenchement automatique** : dans la config du job, active **Poll SCM** avec `* * * * *`, pousse un commit et regarde le build démarrer tout seul.
7. **Bonus** : ajoute une stage `Deploy` qui affiche `echo "Déploiement de la version ${BUILD_NUMBER}"` uniquement sur la branche `main`.

## Dépannage

| Problème | Solution |
|---|---|
| `python3: not found` | Tu n'as pas build l'image : `docker compose up -d --build` |
| `ensurepip is not available` | Idem, `python3-venv` est installé via le Dockerfile |
| Port 8080 occupé | Change `"8080:8080"` en `"8081:8080"` dans `docker-compose.yml` |
| Mot de passe admin perdu | Relance la commande `docker exec` de la partie 1 |
| Erreur de checkout Git | Vérifie l'URL, la branche (`main`) et la visibilité du repo |

## Nettoyage

```bash
docker compose down        # arrête Jenkins (données conservées)
docker compose down -v     # arrête et supprime aussi les données
```
