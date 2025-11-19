pipeline {
  agent any

  environment {
    REGISTRY = "registry.example.com/code4cancer"
    APP_IMAGE = "/api"
    KUBE_CONTEXT = "your-kube-context"
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Build Image') {
      steps {
        script {
          sh 'docker build -t : -f backend/Dockerfile .'
        }
      }
    }

    stage('Test') {
      steps {
        sh 'docker run --rm : pytest'
      }
    }

    stage('Push Image') {
      when {
        branch 'main'
      }
      steps {
        withCredentials([usernamePassword(credentialsId: 'registry-credentials', usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
          sh 'echo  | docker login  -u  --password-stdin'
          sh 'docker push :'
          sh 'docker tag : :latest'
          sh 'docker push :latest'
        }
      }
    }

    stage('Deploy to Kubernetes') {
      when {
        branch 'main'
      }
      steps {
        withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG_CONTENT')]) {
          sh '''
            mkdir -p C:\Users\User/.kube
            cp  C:\Users\User/.kube/config
            kubectl config use-context 
            kubectl set image deployment/code4cancer-api api=: -n code4cancer-prod --record
          '''
        }
      }
    }
  }
}
