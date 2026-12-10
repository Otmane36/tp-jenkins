pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 25, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'DEPLOY', defaultValue: false,
                     description: 'Déployer sur le cluster kind (tp-cluster)')
        booleanParam(name: 'SIMULATE_BAD_DEPLOY', defaultValue: false,
                     description: 'Démo du rollback : déployer volontairement une image inexistante')
    }

    environment {
        IMAGE_NAME      = 'tasks-api'
        IMAGE_TAG       = "${env.BUILD_NUMBER}"
        KIND_NODE       = 'tp-cluster-control-plane'
        K8S_NAMESPACE   = 'tasks-api'
        TRIVY_CACHE_DIR = '/var/jenkins_home/.trivy-cache'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv venv
                    venv/bin/pip install --upgrade pip
                    venv/bin/pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh 'venv/bin/flake8 app.py test_app.py --max-line-length=100'
            }
        }

        stage('Tests') {
            steps {
                sh 'venv/bin/pytest --junitxml=report.xml'
            }
        }

        stage('Sécurité : SAST (Bandit)') {
            steps {
                // Rapport complet (non bloquant) puis blocage sur les failles de sévérité HIGH
                sh 'venv/bin/bandit -r app.py -f json -o bandit-report.json || true'
                sh 'venv/bin/bandit -r app.py -lll'
            }
        }

        stage('Sécurité : dépendances (pip-audit)') {
            steps {
                sh 'venv/bin/pip-audit -r requirements.txt --format json -o pip-audit-report.json || true'
                sh 'venv/bin/pip-audit -r requirements.txt'
            }
        }

        stage('Sécurité : Trivy (code et configs)') {
            steps {
                // Vulnérabilités + secrets : bloquant si CRITICAL
                sh 'trivy fs --scanners vuln,secret --severity CRITICAL --exit-code 1 --skip-dirs venv --skip-dirs .git .'
                // Mauvaises configurations (Dockerfile, Kubernetes) : rapport non bloquant
                sh 'trivy config --severity HIGH,CRITICAL --skip-dirs venv --skip-dirs .git --format table -o trivy-config-report.txt . || true'
            }
        }

        stage('Build image Docker') {
            steps {
                sh 'docker build -f Dockerfile.app -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest .'
            }
        }

        stage('Sécurité : Trivy (image)') {
            steps {
                // Rapport HIGH+CRITICAL puis blocage si CRITICAL corrigeable
                sh 'trivy image --severity HIGH,CRITICAL --ignore-unfixed --format table -o trivy-image-report.txt ${IMAGE_NAME}:${IMAGE_TAG} || true'
                sh 'trivy image --severity CRITICAL --ignore-unfixed --exit-code 1 ${IMAGE_NAME}:${IMAGE_TAG}'
            }
        }

        stage('Déploiement (kind)') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                script {
                    env.DEPLOY_IMAGE = params.SIMULATE_BAD_DEPLOY
                        ? "${env.IMAGE_NAME}:9.9.9"
                        : "${env.IMAGE_NAME}:${env.IMAGE_TAG}"
                }
                sh '''
                    set -e
                    echo "Image à déployer : ${DEPLOY_IMAGE}"

                    # Charger l'image dans le nœud kind (équivalent de "kind load docker-image")
                    if [ "${SIMULATE_BAD_DEPLOY}" != "true" ]; then
                        docker save ${DEPLOY_IMAGE} | docker exec --privileged -i ${KIND_NODE} \
                            ctr --namespace=k8s.io images import --all-platforms --digests --snapshotter=overlayfs -
                    fi

                    kubectl apply -f k8s/namespace.yaml
                    kubectl apply -f k8s/service.yaml
                    sed "s#image: tasks-api:.*#image: ${DEPLOY_IMAGE}#" k8s/deployment.yaml | kubectl apply -f -
                    kubectl -n ${K8S_NAMESPACE} annotate deployment/tasks-api \
                        kubernetes.io/change-cause="Jenkins build #${BUILD_NUMBER} -> ${DEPLOY_IMAGE}" --overwrite

                    if ! kubectl -n ${K8S_NAMESPACE} rollout status deployment/tasks-api --timeout=60s; then
                        echo "Déploiement KO : rollback automatique"
                        kubectl -n ${K8S_NAMESPACE} rollout undo deployment/tasks-api
                        kubectl -n ${K8S_NAMESPACE} rollout status deployment/tasks-api --timeout=90s
                        exit 1
                    fi
                '''
            }
        }

        stage('Test de fumée') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh 'curl -fsS http://${KIND_NODE}:30080/health'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'report.xml'
            archiveArtifacts artifacts: '*-report.json, *-report.txt', allowEmptyArchive: true, fingerprint: true
        }
        success {
            echo 'Pipeline OK : tout est vert !'
        }
        failure {
            echo 'Pipeline KO : regarde les logs de la stage en rouge.'
        }
    }
}
