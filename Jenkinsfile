pipeline {
  agent any

  environment {
    VENV = ".venv"
    PIP_CACHE_DIR = "${WORKSPACE}/.pip-cache"
  }

  options {
    timestamps()
    ansiColor('xterm')
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Set up Python') {
      steps {
        sh '''
          python3 --version || true
          python3 -m venv ${VENV}
          . ${VENV}/bin/activate
          python -m pip install --upgrade pip
          pip install --cache-dir ${PIP_CACHE_DIR} -r requirements.txt
          pip install --cache-dir ${PIP_CACHE_DIR} pytest flake8
        '''
      }
    }

    stage('Lint') {
      steps {
        sh '''
          . ${VENV}/bin/activate
          flake8 .
        '''
      }
    }

    stage('Test') {
      steps {
        sh '''
          . ${VENV}/bin/activate
          pytest -q --junitxml=test-results/pytest-report.xml
        '''
      }
      post {
        always {
          junit 'test-results/pytest-report.xml'
        }
      }
    }

    stage('Package') {
      steps {
        sh '''
          mkdir -p build
          zip -r build/gifshop.zip * -x "build/*" ".venv/*" ".git/*" "__pycache__/*"
        '''
      }
      post {
        success {
          archiveArtifacts artifacts: 'build/gifshop.zip', fingerprint: true
        }
      }
    }
  }
}
