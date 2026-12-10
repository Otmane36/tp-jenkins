pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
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
                    venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh 'venv/bin/flake8 app.py test_app.py --max-line-length=100'
            }
        }

        stage('Test') {
            steps {
                sh 'venv/bin/pytest --junitxml=report.xml'
            }
        }

        stage('Package') {
            steps {
                sh 'tar czf tasks-api-${BUILD_NUMBER}.tar.gz app.py requirements.txt'
                archiveArtifacts artifacts: '*.tar.gz', fingerprint: true
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'report.xml'
        }
        success {
            echo 'Pipeline OK : tout est vert !'
        }
        failure {
            echo 'Pipeline KO : regarde les logs de la stage en rouge.'
        }
    }
}
