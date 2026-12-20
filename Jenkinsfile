def services = ['web', 'queueapi', 'store']
pipeline {
  agent { label 'cq-linux' }
  triggers { githubPush() }
  options {
    skipDefaultCheckout()
    disableConcurrentBuilds()
    timeout(time: 90, unit: 'MINUTES')
  }
  parameters {
    string(name: 'HUB', defaultValue: 'abdulfatir', description: 'Docker Hub user')
  }
  environment {
    DB_PASSWORD = credentials('cq-db-password')
    PREFIX = "${params.HUB}/campusqueue"
  }
  stages {
    stage('Checkout') {
      steps {
        deleteDir()
        script {
          def revision = checkout scm
          env.TAG = revision.GIT_COMMIT.take(12) + '-' + env.BUILD_NUMBER
          echo "Checked out ${revision.GIT_URL} ${revision.GIT_BRANCH} ${env.TAG}"
          if (!(params.HUB ==~ /[a-z0-9][a-z0-9_-]+/)) {
            error 'Set HUB to the Docker Hub namespace'
          }
        }
        sh 'git status -sb && mkdir -p results'
      }
    }
    stage('Build') {
      steps {
        script {
          services.each { s ->
            docker.build("cq-${s}-ci:${env.TAG}",
              "--target test -f ${s}/Dockerfile .")
          }
        }
      }
    }
    stage('Unit tests') {
      steps {
        script {
          services.each { s ->
            docker.image("cq-${s}-ci:${env.TAG}").inside {
              sh """cd /app && python -m pytest -q \
                --junitxml="\$WORKSPACE/results/unit-${s}.xml" """
            }
          }
        }
      }
      post { always { junit 'results/unit-*.xml' } }
    }
    stage('Images') {
      steps {
        script {
          docker.withRegistry('https://index.docker.io/v1/', 'dockerhub') {
            docker.build("${env.PREFIX}-web:${env.TAG}-v2",
              "--build-arg RELEASE=v2 -f web/Dockerfile .").push()
            services.each { s ->
              docker.build("${env.PREFIX}-${s}:${env.TAG}",
                "-f ${s}/Dockerfile .").push()
            }
          }
        }
      }
    }
    stage('Selenium') {
      steps {
        sh '''
          docker compose up -d
          curl -fsS --retry 20 --retry-all-errors --retry-delay 2 \
            http://127.0.0.1:18029/ > /dev/null
          python3 -m pytest tests -q --junitxml=results/browser.xml
        '''
      }
      post { always { junit 'results/browser.xml' } }
    }
    stage('Minikube') {
      steps {
        sh 'bash ci/deploy.sh'
      }
    }
    stage('Monitoring') {
      steps { sh 'bash ci/monitor.sh' }
    }
    stage('Evaluation') {
      steps { sh 'bash ci/evaluate.sh' }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'results/**', allowEmptyArchive: true
    }
    cleanup {
      sleep time: 10, unit: 'MINUTES'
      sh 'if test -f ci/cleanup.sh; then bash ci/cleanup.sh; fi'
    }
  }
}
