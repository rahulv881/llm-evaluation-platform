targetScope = 'resourceGroup'
@description('Name of a previously created shared Consumption Container Apps environment.')
param environmentName string
@description('Application name.')
@minLength(3)
@maxLength(32)
param appName string
@description('Reviewed immutable container image reference, preferably pinned by digest.')
param image string
@description('Location of the existing environment.')
param location string = resourceGroup().location
resource environment 'Microsoft.App/managedEnvironments@2025-01-01' existing = {
  name: environmentName
}
resource app 'Microsoft.App/containerApps@2025-01-01' = {
  name: appName
  location: location
  tags: {
    project: 'ai-portfolio'
    environment: 'dev'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    managedEnvironmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: false
        allowInsecure: false
        targetPort: 8000
        transport: 'auto'
      }
    }
    template: {
      containers: [
        {
          name: 'api'
          image: image
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          probes: [
            {
              type: 'Liveness'
              httpGet: {
                path: '/healthz'
                port: 8000
              }
              initialDelaySeconds: 5
              periodSeconds: 10
            }
          ]
        }
      ]
      scale: {
        minReplicas: 0
        maxReplicas: 1
      }
    }
  }
}
output appId string = app.id
output runtimePrincipalId string = app.identity.principalId
