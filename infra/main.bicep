// VeriSahay on Azure: everything that goes into one resource group. Steps and costs: docs/AZURE.md
//
// Checked with Bicep CLI 0.50.24 (lint and build, no errors). It has never been deployed.
// There is no secret in it. The Gemini key and the key for agents are written into the Key Vault by hand.
//
// Pages of Microsoft that it was written from (read on 24 December 2026):
//   plan        https://learn.microsoft.com/en-us/azure/templates/microsoft.web/serverfarms
//   web app     https://learn.microsoft.com/en-us/azure/templates/microsoft.web/sites
//   passwords   https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable
//   Python      https://learn.microsoft.com/en-us/azure/app-service/configure-language-python
//   vault       https://learn.microsoft.com/en-us/azure/templates/microsoft.keyvault/vaults
//   reference   https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references
//   role        https://learn.microsoft.com/en-us/azure/templates/microsoft.authorization/roleassignments
//   budget      https://learn.microsoft.com/en-us/azure/templates/microsoft.consumption/budgets

targetScope = 'resourceGroup'

@description('The region. By default the one of the resource group.')
param location string = resourceGroup().location

@description('The size of the plan. F1 is free. Every other size costs money.')
@allowed(['F1', 'B1'])
param planSize string = 'F1'

@description('Stays off: USE_AI is 0 on every public address, see docs/DECISIONS.md.')
param useAi bool = false

@description('The Gemini model. Empty: the default of the app.')
param geminiModel string = ''

@description('An email goes to this address when the cost gets close to the budget.')
param budgetEmail string

@description('The budget for a month, in the currency of the subscription. It only sends emails. It stops nothing.')
@minValue(1)
param budgetAmount int = 1

@description('The first day of a month. Give the same day again when you deploy again.')
param budgetStart string = utcNow('yyyy-MM-01')

var ending = uniqueString(resourceGroup().id) // always the same for one resource group
var secretName = 'gemini-api-key'
var mcpSecretName = 'mcp-key'
var tags = {
  project: 'verisahay'
  environment: 'demo'
  managedBy: 'bicep'
}
// "Key Vault Secrets User": may read the value of a secret, and nothing else
// https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security
var secretsUser = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')

resource plan 'Microsoft.Web/serverfarms@2025-03-01' = {
  name: 'plan-verisahay-${ending}'
  location: location
  tags: tags
  kind: 'linux'
  sku: {
    name: planSize
  }
  properties: {
    reserved: true // means Linux
  }
}

resource vault 'Microsoft.KeyVault/vaults@2026-05-15' = {
  name: 'kv-${ending}'
  location: location
  tags: tags
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: 7 // the shortest time. Purge protection stays off, so that everything can be deleted
  }
}

resource app 'Microsoft.Web/sites@2025-03-01' = {
  name: 'app-verisahay-${ending}'
  location: location
  tags: tags
  kind: 'app,linux'
  identity: {
    type: 'SystemAssigned' // the app reads the vault as itself, so there is no password anywhere
  }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      // One process, because the sessions are in its memory.
      appCommandLine: 'python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log'
      alwaysOn: planSize != 'F1' // the free size does not have it
      minTlsVersion: '1.2'
      ftpsState: 'Disabled'
      http20Enabled: true
      appSettings: [
        {
          name: 'SCM_DO_BUILD_DURING_DEPLOYMENT'
          value: 'true' // installs requirements.txt
        }
        {
          name: 'SERVE_PAGE'
          value: '1'
        }
        {
          // Azure stands between the users and the app, so all users together count as one client.
          name: 'REQUESTS_PER_MINUTE'
          value: '600'
        }
        {
          name: 'USE_AI'
          value: useAi ? '1' : '0'
        }
        {
          name: 'GEMINI_MODEL'
          value: geminiModel
        }
        {
          // Without the secret, this text itself reaches the app. The app sees that it is no key and uses only the rules.
          name: 'GEMINI_API_KEY'
          value: '@Microsoft.KeyVault(VaultName=${vault.name};SecretName=${secretName})'
        }
        {
          // The key for AI agents, see docs/CONNECT.md. Without the secret, the app sees that this is no key and /mcp does not exist.
          name: 'MCP_KEY'
          value: '@Microsoft.KeyVault(VaultName=${vault.name};SecretName=${mcpSecretName})'
        }
      ]
    }
  }
}

// No sign-in with a password, neither for a deployment nor for FTP.
resource noPasswordForDeployment 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2022-09-01' = {
  parent: app
  name: 'scm'
  properties: {
    allow: false
  }
}

resource noPasswordForFtp 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2022-09-01' = {
  parent: app
  name: 'ftp'
  properties: {
    allow: false
  }
}

resource appMayReadSecrets 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(vault.id, app.id, secretsUser)
  scope: vault
  properties: {
    principalId: app.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: secretsUser
  }
}

resource budget 'Microsoft.Consumption/budgets@2026-06-01' = {
  name: 'budget-verisahay'
  properties: {
    category: 'Cost'
    amount: budgetAmount
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: budgetStart
    }
    notifications: {
      half: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 50
        thresholdType: 'Actual'
        contactEmails: [budgetEmail]
      }
      all: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 100
        thresholdType: 'Actual'
        contactEmails: [budgetEmail]
      }
      soon: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 100
        thresholdType: 'Forecasted'
        contactEmails: [budgetEmail]
      }
    }
  }
}

output appName string = app.name
output address string = 'https://${app.properties.defaultHostName}'
output vaultName string = vault.name
output secretName string = secretName
output mcpSecretName string = mcpSecretName
