# 🚀 Diabetes MLOps Pipeline, Explained

> 🎯 **What it does:** on each push, `azure-pipelines.yml` tests the code, versions the data, trains a model on Azure ML and publishes what the release needs.

```mermaid
flowchart LR
  A[📥 Commit]:::blue --> B[🧪 Test]:::purple --> C[🗂️ Data]:::orange --> D[🤖 Train]:::green --> E[📦 Artifact]:::orange --> F[🚀 Release]:::red
  classDef blue fill:#1e88e5,color:#fff
  classDef purple fill:#8e24aa,color:#fff
  classDef orange fill:#fb8c00,color:#000
  classDef green fill:#43a047,color:#fff
  classDef red fill:#e53935,color:#fff
```

---

## 🔵 1. Trigger and machine

```yaml
trigger:
  - master          # use "main" if that is your branch

pool:
  vmImage: ubuntu-latest   # temporary Linux machine (the "agent")
```

## 🟣 2. Variables
Values defined once and used as `$(name)`.

| Group | Variables | Purpose |
|---|---|---|
| 🔑 Connection | `azureServiceConnection` | How Azure DevOps signs in to Azure |
| 🏠 Location | `resourceGroup`, `workspaceName` | Where resources live |
| 🖥️ Compute | `computeClusterName`, `computeVMSize`, min/max, idle | Training cluster settings |
| 🤖 Training | `dataName`, `experimentName`, `trainingScript`, `condaFile` | What to train and with what |
| 📁 Repo | `testFolder`, `artifactName` | Tests and output name |

## 🟢 3. Steps

| # | Step | What the code does |
|---|---|---|
| 1 | `checkout: self` | Downloads a clean copy of the repo |
| 2 | `UsePythonVersion@0` | Selects Python 3.10 |
| 3 | Install requirements | `pip install` on the **agent** (not the cluster) |
| 4 | Run unit tests | `pytest` writes results as JUnit XML |
| 5 | `PublishTestResults@2` | Shows results in the **Tests** tab, even after failures |
| 6 | Configure CLI | Adds the `ml` extension and checks the workspace |
| 7 | Compute | `az ml compute show` first, `create` only if missing |
| 8 | Data | Registers `data/` with the build ID as version |
| 9 | Train | Python SDK builds and submits a `command` job |
| 10 | Publish | Saves the repo files and `job_name.txt` as `drop` |

### 🔍 Inside the training step

```python
training_environment = Environment(image=..., conda_file=conda_file)  # cluster packages
command(code=".", ...)                   # upload the repo and set the command
ml_client.jobs.create_or_update(job)     # submit
ml_client.jobs.stream(name)              # wait; a failed job fails the step
```

`"$" + "{{inputs.training_data}}"` stops Azure DevOps from reading it as its own expression.

---

## 🟠 4. Better alternatives

| Today | Alternative | Why |
|---|---|---|
| Python inside YAML | `training/submit_job.py` or a `job.yml` with `az ml job create` | Easier to read and test |
| Packages listed in YAML | `requirements-ci.txt` | One place to edit |
| Classic release | YAML stages | Versioned and reviewable |
| Pickle plus `score.py` | MLflow model format | Simpler deployment |
| Random `alpha` | Cross-validation or a sweep job | Better, repeatable choice |
| Portal-made resources | Bicep or Terraform | Repeatable environments |

## ✅ 5. Best practices with examples

**Run only when relevant files change**
```yaml
trigger:
  branches:
    include: [master]
  paths:
    include: [training, tests, data, deploy, azure-pipelines.yml]
```

**Cache packages (add before the install step)**
```yaml
variables:
  PIP_CACHE_DIR: $(Pipeline.Workspace)/.pip

steps:
- task: Cache@2
  inputs:
    key: 'pip | "$(Agent.OS)" | requirements-ci.txt'
    path: $(PIP_CACHE_DIR)
- script: python -m pip install -r requirements-ci.txt
```

**Quality gate (in the training script, after calculating `mse`)**
```python
if mse > 4000:
    raise SystemExit(f"Quality gate failed: mse={mse:.0f}")
```

**Test the data (`tests/test_data.py`)**
```python
import pandas as pd

def test_data():
    df = pd.read_csv("data/diabetes.csv")
    assert df.shape[1] == 11
    assert "Y" in df.columns
    assert not df.isnull().any().any()
```

**Keep clutter out of the job upload (`.amlignore`)**
```
.git/
tests/
*.ipynb
```

---

## 🌍 6. Multiple environments (dev, test, prod)

> 💡 **You do not need a CI pipeline per environment.** Use **one CI** and **one CD with a stage per environment**. Build once, then promote the same model.

```mermaid
flowchart LR
  CI[🔨 One CI]:::blue --> D[🟢 Dev]:::green --> T[🟡 Test]:::yellow --> P[🔴 Prod]:::red
  classDef blue fill:#1e88e5,color:#fff
  classDef green fill:#43a047,color:#fff
  classDef yellow fill:#fdd835,color:#000
  classDef red fill:#e53935,color:#fff
```

### Option A: one workspace, one endpoint per environment (for learning)
Your `release.sh` works unchanged. Only the endpoint name differs.

`deploy-stage.yml`:
```yaml
parameters:
- name: env
  type: string
- name: serviceConnection
  type: string

stages:
- stage: deploy_${{ parameters.env }}
  jobs:
  - deployment: deploy
    pool:
      vmImage: ubuntu-latest
    environment: diabetes-${{ parameters.env }}
    strategy:
      runOnce:
        deploy:
          steps:
          - download: current
            artifact: drop
          - task: AzureCLI@2
            inputs:
              azureSubscription: ${{ parameters.serviceConnection }}
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: >
                bash "$(Pipeline.Workspace)/drop/deploy/release.sh"
                mlops-rg mlops-diabetes-ws
                diabetes-${{ parameters.env }}-7351 $(Build.BuildId)
```

In `azure-pipelines.yml`, put your current `steps` inside a build stage, then add the others:
```yaml
stages:
- stage: build
  jobs:
  - job: ci
    steps: []        # replace [] with your existing steps
- template: deploy-stage.yml
  parameters: { env: dev, serviceConnection: AzureML-ServiceConnection }
- template: deploy-stage.yml
  parameters: { env: prod, serviceConnection: AzureML-ServiceConnection }
```

Add approval under **Pipelines → Environments → diabetes-prod → Approvals and checks**.

### Option B: one workspace per environment (for real projects)
Each environment has its own resource group, workspace and service connection, ideally in separate subscriptions. The prod workspace **cannot read the dev job**, so `release.sh` must change: share the model through an **Azure ML registry**.

```bash
# after registering in dev
az ml model share --name diabetes-model --version $VERSION \
  --resource-group $DEV_RG --workspace-name $DEV_WS \
  --registry-name <registry> \
  --share-with-name diabetes-model --share-with-version $VERSION

# in test and prod, deploy this reference
# azureml://registries/<registry>/models/diabetes-model/versions/$VERSION
```

| Question | Answer |
|---|---|
| Separate CI per env? | ❌ No |
| Separate CD per env? | ❌ No, use separate **stages** |
| Retrain in each env? | Usually no. Retrain only if policy or data access requires it |
| What differs per env? | Names, service connection, VM size, instance count, approvals |

> ⚠️ **Your quota:** with 6 cores, and each `Standard_DS2_v2` deployment needing 4, you cannot run dev and prod endpoints at the same time. Delete one first or request more quota. Each endpoint also adds cost.
