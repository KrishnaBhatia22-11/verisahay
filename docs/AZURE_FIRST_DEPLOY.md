# The first deployment, click by click

For Krishna, on Windows. About this file: the commands come from [AZURE.md](AZURE.md), which links the pages of Microsoft. **Nobody has run them yet.**
Expect that one step needs a correction. Every step says how you see that it worked. If it did not, stop there.

What you get: a public demo address with the page, without AI. What it should cost: nothing with the plan F1, and close to nothing for the vault.
Look at the costs after two days all the same.

## Before you start

1. The branch must be merged into `main`, and the tests on GitHub must be green.
2. You need an Azure account in which you are **Owner** of the subscription. Look in the [portal](https://portal.azure.com): Subscriptions > your subscription >
   Access control (IAM) > View my access.
3. Install the [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli), then open a **new** PowerShell window:

```powershell
cd C:\Users\krish\verisahay-public
git switch main
git pull
az version
```

It worked if you see a version number.

## 1. Sign in

```powershell
az login
az account show --query "{name:name, id:id, tenant:tenantId}" --output table
az bicep install
az bicep lint --file infra/main.bicep
```

A browser window opens for the sign-in. It worked if the table shows the subscription that you want to use, and the last command prints nothing.

A new subscription does not know every kind of resource yet. This is safe to run more than once:

```powershell
foreach ($name in "Microsoft.Web","Microsoft.KeyVault","Microsoft.ManagedIdentity","Microsoft.Consumption") { az provider register --namespace $name --wait }
```

## 2. Create everything

Put your own email address in the first line. It gets the warnings about costs.

```powershell
$email = "<your email>"
$group = "rg-verisahay-demo"
az group create --name $group --location centralindia --tags project=verisahay environment=demo
az deployment group what-if --resource-group $group --template-file infra/main.bicep --parameters budgetEmail=$email
```

`what-if` creates nothing. It lists what would be created: a plan (F1), a web app, a vault, a role, two password policies and a budget. If you see `B1` or something
that is not on this list, stop. Otherwise:

```powershell
az deployment group create --name first --resource-group $group --template-file infra/main.bicep --parameters budgetEmail=$email
$app = az deployment group show --name first --resource-group $group --query properties.outputs.appName.value --output tsv
$vault = az deployment group show --name first --resource-group $group --query properties.outputs.vaultName.value --output tsv
$address = az deployment group show --name first --resource-group $group --query properties.outputs.address.value --output tsv
$app; $vault; $address
```

It worked if the last line prints three values. The address does not show VeriSahay yet.

If it says that the region has no free capacity: delete the group (last chapter), then start step 2 again with `--location southindia`.

## 3. Let GitHub deploy, without a password

```powershell
az identity create --name id-verisahay-github --resource-group $group --tags project=verisahay environment=demo
az identity federated-credential create --name github --identity-name id-verisahay-github --resource-group $group --issuer https://token.actions.githubusercontent.com --subject repo:KrishnaBhatia22-11/verisahay:environment:azure --audiences api://AzureADTokenExchange
$principal = az identity show --name id-verisahay-github --resource-group $group --query principalId --output tsv
$site = az webapp show --name $app --resource-group $group --query id --output tsv
az role assignment create --role "Website Contributor" --assignee-object-id $principal --assignee-principal-type ServicePrincipal --scope $site
```

It worked if the last command prints a block with `"roleDefinitionName"` or `"roleDefinitionId"`. If it says that the principal does not exist, wait a minute and
run only the last command again.

Now print the four values for GitHub. They are no secrets:

```powershell
"AZURE_CLIENT_ID       " + (az identity show --name id-verisahay-github --resource-group $group --query clientId --output tsv)
"AZURE_TENANT_ID       " + (az account show --query tenantId --output tsv)
"AZURE_SUBSCRIPTION_ID " + (az account show --query id --output tsv)
"AZURE_WEBAPP_NAME     " + $app
```

## 4. Clicks on GitHub

1. Open the repository > **Settings** > **Environments** > **New environment**. Name: `azure` > **Configure environment**.
2. **Required reviewers**: tick it and add yourself. **Save protection rules**.
3. **Deployment branches and tags**: choose *Selected branches and tags* > **Add deployment branch or tag rule** > `main`.
4. **Environment variables** > **Add environment variable**, four times, with the names and values from step 3. Use *variables*, not *secrets*.

## 5. Deploy

1. Repository > **Actions** > **deploy-azure** > **Run workflow** > branch `main` > **Run workflow**.
2. GitHub asks you to approve the environment `azure`, at the first job and again before the deployment: **Review deployments** > tick `azure` > **Approve and deploy**.
3. Wait until all jobs are green. The tests take most of the time.

## 6. Look at it

Open the address from step 2, and `/v1/health` behind it. It worked if:

- the page opens and 112 is at the top,
- "my father has chest pain" (a made-up message) shows "Call 112" in step 1,
- `/v1/health` says `"ai_available": false`.

The first answer can be slow, because F1 sleeps when nobody uses it.

## 7. Optional: a key for AI agents

Without this step, `/mcp` does not exist. That is fine. With it, a program that has the key can use the three tools in [CONNECT.md](CONNECT.md).

1. Make a key. It is copied and not shown:

```powershell
$bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
-join ($bytes | ForEach-Object { $_.ToString("x2") }) | Set-Clipboard
```

2. Portal > your vault > **Access control (IAM)** > **Add role assignment** > *Key Vault Secrets Officer* > yourself > **Review + assign**. Wait a few minutes.
3. Your vault > **Secrets** > **Generate/Import**. Name `mcp-key`, paste the key as the value > **Create**.
4. Portal > your web app > **Restart**.

Do not store a Gemini key. `USE_AI` stays `0` on every public address, see [AZURE.md](AZURE.md).

## If something goes wrong

| What you see | What to do |
| --- | --- |
| The workflow stops in the first job | A variable is missing. The message names it. See step 4 |
| The sign-in from GitHub fails | The message names the *subject* that GitHub sent. It must be exactly the one in step 3. Delete the credential and create it again with the text from the message |
| The health check at the end fails | Portal > web app > **Log stream**. Or F1 has used up its 60 minutes for today |
| `RequestDisallowedByPolicy` | Your subscription allows only some regions, which is common for student accounts. Use an allowed region in step 2 |

## Delete everything

This cannot be undone. Look first:

```powershell
az resource list --resource-group rg-verisahay-demo --output table
az group delete --name rg-verisahay-demo
```

Then delete the environment `azure` on GitHub. The name of the vault stays taken for 7 days.
