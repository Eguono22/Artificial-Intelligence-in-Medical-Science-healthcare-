// Azure Bicep template for AI Healthcare Platform
// Deploys: App Service Plan, App Service (Python), Azure SQL Database

@description('Name prefix for all resources')
param appName string = 'ai-healthcare'

@description('Azure region for all resources')
param location string = resourceGroup().location

@description('App Service SKU')
@allowed(['B1', 'B2', 'S1', 'S2'])
param appServiceSku string = 'B1'

@description('Secret key for JWT signing — provide via Key Vault reference in production')
@secure()
param secretKey string

@description('Azure SQL administrator login')
param sqlAdminLogin string = 'sqladmin'

@description('Azure SQL administrator password')
@secure()
param sqlAdminPassword string

// Azure SQL Server
resource sqlServer 'Microsoft.Sql/servers@2022-05-01-preview' = {
  name: '${appName}-sql'
  location: location
  properties: {
    administratorLogin: sqlAdminLogin
    administratorLoginPassword: sqlAdminPassword
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Disabled'
  }
}

// Azure SQL Database
resource sqlDatabase 'Microsoft.Sql/servers/databases@2022-05-01-preview' = {
  parent: sqlServer
  name: '${appName}-db'
  location: location
  sku: {
    name: 'GP_S_Gen5_1'
    tier: 'GeneralPurpose'
  }
  properties: {
    zoneRedundant: false
    requestedBackupStorageRedundancy: 'Local'
  }
}

// App Service Plan
resource appServicePlan 'Microsoft.Web/serverfarms@2022-03-01' = {
  name: '${appName}-plan'
  location: location
  sku: {
    name: appServiceSku
  }
  kind: 'linux'
  properties: {
    reserved: true
  }
}

// App Service (Web App)
resource appService 'Microsoft.Web/sites@2022-03-01' = {
  name: '${appName}-app'
  location: location
  properties: {
    serverFarmId: appServicePlan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      appCommandLine: 'uvicorn app.main:app --host 0.0.0.0 --port 8000'
      appSettings: [
        {
          name: 'SECRET_KEY'
          value: secretKey
        }
        {
          name: 'DATABASE_URL'
          value: 'mssql+pyodbc://${sqlAdminLogin}:${sqlAdminPassword}@${sqlServer.properties.fullyQualifiedDomainName}/${sqlDatabase.name}?driver=ODBC+Driver+18+for+SQL+Server'
        }
        {
          name: 'DEBUG'
          value: 'false'
        }
        {
          name: 'SCM_DO_BUILD_DURING_DEPLOYMENT'
          value: '1'
        }
      ]
      minTlsVersion: '1.2'
      ftpsState: 'Disabled'
      http20Enabled: true
    }
  }
  dependsOn: [sqlDatabase]
}

output appServiceUrl string = 'https://${appService.properties.defaultHostName}'
