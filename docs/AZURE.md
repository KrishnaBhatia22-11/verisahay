# The app on Azure

**Nothing has been deployed or tested on Azure yet.** The files were written from the documentation of Microsoft, read on
24 December 2026. `infra/main.bicep` was checked with Bicep CLI 0.50.24 (last time on 1 January 2027): lint and build, no errors. That shows that the file is
well formed. It does not show that Azure accepts it, because it was never deployed.
Expect that something has to be fixed at the first try.

It would be a demo with made-up messages, not a service for emergencies. Every click for the first time: [AZURE_FIRST_DEPLOY.md](AZURE_FIRST_DEPLOY.md).

## What gets created

Everything is in one resource group, so it can be deleted together.

| Resource | What it is | Why this one |
| --- | --- | --- |
| [App Service plan](https://learn.microsoft.com/en-us/azure/templates/microsoft.web/serverfarms), Linux, F1 | The computer that the app runs on | F1 is free. Enough for a demo |
| [Web app](https://learn.microsoft.com/en-us/azure/app-service/configure-language-python), Python 3.12 | The app itself, with the page | No server to look after. HTTPS only |
| [Managed identity](https://learn.microsoft.com/en-us/azure/app-service/overview-managed-identity) | The app's own account in Azure | It opens the vault without a password |
| [Key Vault](https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references) | A safe place for the key for AI agents (`mcp-key`) and the Gemini key | The keys are in no file and not in GitHub. Without `mcp-key`, `/mcp` does not exist |
| [Role](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security) "Key Vault Secrets User" | Lets the app read secrets in this vault | It can read, not change |
| [Budget](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) | An email at 50 % and 100 % | A warning. **It does not stop anything** |

Sign-in with a password is [switched off](https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable)
for deployments and FTP. The AI is off (`useAi=false`).

**Limits of F1** ([list](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits)):
60 minutes of computing time a day, 1 GB of memory, no promise that it is up. When the time is used up, the app stops until
the next day. It also sleeps when nobody uses it, so the first answer is slow. That alone rules out real emergencies.

## Expected cost

| Resource | Expected |
| --- | --- |
| Plan F1 | [Free](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/) |
| Key Vault | Paid for each 10,000 reads. A demo makes very few, so close to nothing. We could not read the exact price: look at the [price page](https://azure.microsoft.com/en-us/pricing/details/key-vault/) |
| Identity, role, budget | We found no charge for them |
| Plan B1 instead of F1 | Costs money every hour, also when nobody uses it |
| Gemini | Free with a free key, within its limits. It is not part of Azure |

These are expectations and not a promise. Look at the real costs after one or two days.

## Deploy it

You need the [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) and an Azure account that may give roles (Owner of the
subscription). The commands are for PowerShell. Names in `<...>` are yours to fill in.

**1. Sign in, and check the file**

```powershell
az login
az bicep install
az bicep lint --file infra/main.bicep
```

**2. Create everything**

```powershell
az group create --name rg-verisahay-demo --location centralindia --tags project=verisahay environment=demo
az deployment group create --resource-group rg-verisahay-demo --template-file infra/main.bicep --parameters budgetEmail=<your email>
```

The answer ends with `appName`, `address`, `vaultName`, `secretName` and `mcpSecretName`. If the region has no F1 left, use another one.

**3. Give GitHub access without a password** ([OpenID Connect](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect))

```powershell
az identity create --name id-verisahay-github --resource-group rg-verisahay-demo --tags project=verisahay environment=demo
az identity federated-credential create --name github --identity-name id-verisahay-github --resource-group rg-verisahay-demo --issuer https://token.actions.githubusercontent.com --subject repo:KrishnaBhatia22-11/verisahay:environment:azure --audiences api://AzureADTokenExchange
az role assignment create --role "Website Contributor" --assignee-object-id <principalId of the identity> --assignee-principal-type ServicePrincipal --scope <resource ID of the web app>
```

A wrong subject gives no error here. It fails later, at the sign-in.

**4. Tell GitHub the four values.** On GitHub: Settings > Environments > New environment, name `azure`. Under "Deployment
branches" allow only `main`, and add yourself as "Required reviewer". Then add these **variables** (they are no secrets):
`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `AZURE_WEBAPP_NAME`.

**5. Start it.** GitHub > Actions > deploy-azure > Run workflow. It checks the values, runs all tests, signs in, sends the
app and asks `/v1/health`. If a value is missing, it stops and names it.

## The AI on Azure

**Decided: `USE_AI` stays `0` on every public address.** An address on Azure is public, so leave it off, and store no Gemini key.

These steps are only for the case that Krishna changes this decision later. Read [AI_GOVERNANCE.md](AI_GOVERNANCE.md) first.

1. Give yourself the role "Key Vault Secrets Officer" on the vault.
2. Add the key in the Azure portal: Key Vault > Secrets > Generate/Import, name `gemini-api-key`. A key in a command would
   stay in the history of the terminal.
3. Deploy again with `--parameters useAi=true`. If the app started before the secret was there, restart it.

## See the costs

Portal > Cost Management > [Cost analysis](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/quick-acm-cost-analysis), and choose the resource group. New costs appear after
8 to 24 hours, in a new account after up to 48 hours. The budget emails are just as late.

## Delete everything

Look first, because this cannot be undone:

```powershell
az resource list --resource-group rg-verisahay-demo --output table
az group delete --name rg-verisahay-demo
```

The vault stays [recoverable for 7 days](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), and its name stays taken. To remove it at once:

```powershell
az keyvault list-deleted --resource-type vault --output table
az keyvault purge --name <vault name>
```

Also delete the Gemini key in AI Studio and the environment `azure` on GitHub.

## If something goes wrong

| What you see | Look at |
| --- | --- |
| The workflow stops at once | A variable is missing. The message names it |
| The sign-in fails | The subject in step 3 must be exact, with the environment `azure` |
| The health check fails | Portal > web app > Log stream. F1 may have used up its 60 minutes |
| The AI never helps | The log says `GEMINI_API_KEY`: the vault reference does not work, or the secret is missing |
| 429 for everybody | Azure stands in front of the app, so all users share one limit, `REQUESTS_PER_MINUTE` |

## What we did not find out

- Whether every setting works on F1. The documentation does not say it for managed identity and Key Vault references.
- How to know the real address of a user behind Azure in a safe way. So the request limit counts all users together, and
  one person can use it up.
- How slow the first answer is after the app was asleep.
