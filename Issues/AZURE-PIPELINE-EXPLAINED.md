# 📘 `azure-pipelines.yml`, Line by Line

> 🎯 One CI pipeline: **test → register data → train → publish** for the release.
>
> Line numbers match the last full version of the file we made. If you added `mlflow` packages or changed the branch to `main`, your copy differs slightly. Comment and blank lines are skipped.

---

## 🔵 Trigger and agent

```yaml
trigger:
  - master

pool:
  vmImage: ubuntu-latest
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 1 | `trigger:` | Starts the list of branches that run CI |
| 2 | `- master` | A push to `master` starts it |
| 4 | `pool:` | Which machine runs the steps |
| 5 | `vmImage: ubuntu-latest` | A Microsoft-hosted Linux agent |

---

## 🟣 Variables

```yaml
variables:
  pythonVersion: '3.10'

  # Azure DevOps service connection name
  azureServiceConnection: 'AzureML-ServiceConnection'

  # Existing Azure resources
  resourceGroup: 'mlops-rg'
  workspaceName: 'mlops-diabetes-ws'

  # Azure ML compute
  computeClusterName: 'cpu-cluster'
  computeVMSize: 'Standard_DS2_v2'
  computeMinNodes: '0'
  computeMaxNodes: '3'
  computeIdleSeconds: '300'

  # Data and training
  dataName: 'diabetes-data'
  experimentName: 'mlops-experiment'
  trainingScript: 'training/train_diabetes_v2.py'
  condaFile: 'training/conda.yml'

  # Repository folders
  testFolder: 'tests'
  artifactName: 'drop'
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 7 | `variables:` | Named values, used as `$(name)` |
| 8 | `pythonVersion: '3.10'` | Python version for the agent |
| 11 | `azureServiceConnection: 'AzureML-ServiceConnection'` | Azure connection stored in Azure DevOps |
| 14 | `resourceGroup: 'mlops-rg'` | Azure resource group |
| 15 | `workspaceName: 'mlops-diabetes-ws'` | Azure ML workspace |
| 18 | `computeClusterName: 'cpu-cluster'` | Training cluster name |
| 19 | `computeVMSize: 'Standard_DS2_v2'` | VM size (used when creating the cluster) |
| 20 | `computeMinNodes: '0'` | Scales down to zero when idle |
| 21 | `computeMaxNodes: '3'` | At most three nodes |
| 22 | `computeIdleSeconds: '300'` | Idle seconds before scaling down |
| 25 | `dataName: 'diabetes-data'` | Data asset name |
| 26 | `experimentName: 'mlops-experiment'` | Groups the training runs |
| 27 | `trainingScript: 'training/train_diabetes_v2.py'` | Script to train with |
| 28 | `condaFile: 'training/conda.yml'` | Packages for the training job |
| 31 | `testFolder: 'tests'` | Where the tests are |
| 32 | `artifactName: 'drop'` | Name of the published artifact |

---

## 🟢 Checkout and Python

```yaml
steps:

# 1. Get source code
- checkout: self
  clean: true

# 2. Configure Python
- task: UsePythonVersion@0
  inputs:
    versionSpec: '$(pythonVersion)'
    addToPath: true
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 34 | `steps:` | Starts the list of steps, run in order |
| 37 | `- checkout: self` | Download this repository |
| 38 | `clean: true` | Remove leftovers first |
| 41 | `- task: UsePythonVersion@0` | Built-in task to choose Python |
| 42 | `inputs:` | Task settings |
| 43 | `versionSpec: '$(pythonVersion)'` | Use `pythonVersion` |
| 44 | `addToPath: true` | Make `python` available to later steps |

---

## 🟠 Install packages on the agent

```yaml
- bash: |
    set -e
    python -m pip install --upgrade pip

    python -m pip install \
      scikit-learn==1.3.2 \
      joblib==1.3.2 \
      scipy==1.11.4 \
      numpy==1.26.4 \
      pandas==2.1.4 \
      pytest==7.4.4 \
      pytest-cov==4.1.0 \
      matplotlib \
      azure-ai-ml \
      azure-identity

    python -c "import azure.ai.ml; print('Azure ML SDK:', azure.ai.ml.__version__)"
  displayName: 'Install Python Requirements'
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 47 | `- bash: \|` | Run a multi-line Bash script |
| 48 | `set -e` | Stop at the first failing command |
| 49 | `python -m pip install --upgrade pip` | Upgrade pip |
| 51 | `python -m pip install \` | Install packages; `\` continues the line |
| 52 | `scikit-learn==1.3.2 \` | Machine learning library |
| 53 | `joblib==1.3.2 \` | Saves and loads Python objects |
| 54 | `scipy==1.11.4 \` | Scientific computing |
| 55 | `numpy==1.26.4 \` | Numerical arrays |
| 56 | `pandas==2.1.4 \` | Data tables |
| 57 | `pytest==7.4.4 \` | Test runner |
| 58 | `pytest-cov==4.1.0 \` | Test coverage plugin |
| 59 | `matplotlib \` | Plotting |
| 60 | `azure-ai-ml \` | Azure ML Python SDK v2 |
| 61 | `azure-identity` | Azure sign-in library (last line, no `\`) |
| 63 | `python -c "import azure.ai.ml; print('Azure ML SDK:', azure.ai.ml.__version__)"` | Check the SDK imports, print its version |
| 64 | `displayName: 'Install Python Requirements'` | Step name shown in logs |

---

## 🔴 Unit tests and results

```yaml
- script: |
    mkdir -p test-results
    python -m pytest $(testFolder) \
      --junitxml=test-results/test-results.xml
  displayName: 'Run unit tests'

# 5. Publish test results
- task: PublishTestResults@2
  condition: succeededOrFailed()
  inputs:
    testResultsFormat: 'JUnit'
    testResultsFiles: 'test-results/test-results.xml'
    failTaskOnFailedTests: true
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 67 | `- script: \|` | Run a multi-line script |
| 68 | `mkdir -p test-results` | Create the results folder |
| 69 | `python -m pytest $(testFolder) \` | Run the tests |
| 70 | `--junitxml=test-results/test-results.xml` | Save results as JUnit XML |
| 71 | `displayName: 'Run unit tests'` | Step name |
| 74 | `- task: PublishTestResults@2` | Task that publishes test results |
| 75 | `condition: succeededOrFailed()` | Runs even if tests failed |
| 76 | `inputs:` | Task settings |
| 77 | `testResultsFormat: 'JUnit'` | Result format |
| 78 | `testResultsFiles: 'test-results/test-results.xml'` | Result file |
| 79 | `failTaskOnFailedTests: true` | Fail the pipeline on failed tests |

---

## 🔷 Azure CLI setup

```yaml
- task: AzureCLI@2
  displayName: 'Configure Azure ML CLI'
  inputs:
    azureSubscription: '$(azureServiceConnection)'
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -e
      az extension add --name ml --upgrade
      az account show

      az ml workspace show \
        --name "$(workspaceName)" \
        --resource-group "$(resourceGroup)"
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 82 | `- task: AzureCLI@2` | Run Azure commands, signed in |
| 83 | `displayName: 'Configure Azure ML CLI'` | Step name |
| 84 | `inputs:` | Task settings |
| 85 | `azureSubscription: '$(azureServiceConnection)'` | Connection to sign in with |
| 86 | `scriptType: bash` | Use Bash |
| 87 | `scriptLocation: inlineScript` | The script is written here |
| 88 | `inlineScript: \|` | Script starts |
| 89 | `set -e` | Stop on errors |
| 90 | `az extension add --name ml --upgrade` | Install or update the `ml` extension |
| 91 | `az account show` | Show the active subscription |
| 93 | `az ml workspace show \` | Check the workspace exists |
| 94 | `--name "$(workspaceName)" \` | Workspace name |
| 95 | `--resource-group "$(resourceGroup)"` | Its resource group |

---

## 🖥️ Compute cluster

```yaml
- task: AzureCLI@2
  displayName: 'Configure Azure ML compute'
  inputs:
    azureSubscription: '$(azureServiceConnection)'
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -e
      if ! az ml compute show \
        --name "$(computeClusterName)" \
        --resource-group "$(resourceGroup)" \
        --workspace-name "$(workspaceName)" \
        >/dev/null 2>&1; then

        az ml compute create \
          --name "$(computeClusterName)" \
          --type amlcompute \
          --size "$(computeVMSize)" \
          --min-instances "$(computeMinNodes)" \
          --max-instances "$(computeMaxNodes)" \
          --idle-time-before-scale-down "$(computeIdleSeconds)" \
          --resource-group "$(resourceGroup)" \
          --workspace-name "$(workspaceName)"
      fi
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 98 | `- task: AzureCLI@2` | Another Azure CLI task |
| 99 | `displayName: 'Configure Azure ML compute'` | Step name |
| 100 | `inputs:` | Task settings |
| 101 | `azureSubscription: '$(azureServiceConnection)'` | Azure connection |
| 102 | `scriptType: bash` | Bash |
| 103 | `scriptLocation: inlineScript` | Inline script |
| 104 | `inlineScript: \|` | Script starts |
| 105 | `set -e` | Stop on errors |
| 106 | `if ! az ml compute show \` | If looking up the cluster fails... |
| 107 | `--name "$(computeClusterName)" \` | cluster name |
| 108 | `--resource-group "$(resourceGroup)" \` | resource group |
| 109 | `--workspace-name "$(workspaceName)" \` | workspace |
| 110 | `>/dev/null 2>&1; then` | hide output; then continue |
| 112 | `az ml compute create \` | create the cluster |
| 113 | `--name "$(computeClusterName)" \` | its name |
| 114 | `--type amlcompute \` | Azure ML managed compute |
| 115 | `--size "$(computeVMSize)" \` | VM size |
| 116 | `--min-instances "$(computeMinNodes)" \` | minimum nodes |
| 117 | `--max-instances "$(computeMaxNodes)" \` | maximum nodes |
| 118 | `--idle-time-before-scale-down "$(computeIdleSeconds)" \` | scale-down delay |
| 119 | `--resource-group "$(resourceGroup)" \` | resource group |
| 120 | `--workspace-name "$(workspaceName)"` | workspace |
| 121 | `fi` | End of `if` |

---

## 🗂️ Register the data

```yaml
- task: AzureCLI@2
  displayName: 'Register and verify Azure ML training data'
  inputs:
    azureSubscription: '$(azureServiceConnection)'
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -e

      DATA_PATH="$(Build.SourcesDirectory)/data"

      if [ ! -f "$DATA_PATH/diabetes.csv" ]; then
        echo "ERROR: diabetes.csv not found at $DATA_PATH/diabetes.csv"
        exit 1
      fi

      # A new version per build; skip if this build already registered it
      if ! az ml data show \
        --name "$(dataName)" \
        --version "$(Build.BuildId)" \
        --resource-group "$(resourceGroup)" \
        --workspace-name "$(workspaceName)" \
        >/dev/null 2>&1; then

        az ml data create \
          --name "$(dataName)" \
          --version "$(Build.BuildId)" \
          --type uri_folder \
          --path "$DATA_PATH" \
          --resource-group "$(resourceGroup)" \
          --workspace-name "$(workspaceName)"
      fi

      az ml data show \
        --name "$(dataName)" \
        --version "$(Build.BuildId)" \
        --resource-group "$(resourceGroup)" \
        --workspace-name "$(workspaceName)" \
        --output json
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 124 | `- task: AzureCLI@2` | Azure CLI task |
| 125 | `displayName: 'Register and verify Azure ML training data'` | Step name |
| 126 | `inputs:` | Task settings |
| 127 | `azureSubscription: '$(azureServiceConnection)'` | Azure connection |
| 128 | `scriptType: bash` | Bash |
| 129 | `scriptLocation: inlineScript` | Inline script |
| 130 | `inlineScript: \|` | Script starts |
| 131 | `set -e` | Stop on errors |
| 133 | `DATA_PATH="$(Build.SourcesDirectory)/data"` | Data folder in the checked-out code |
| 135 | `if [ ! -f "$DATA_PATH/diabetes.csv" ]; then` | If the CSV is missing... |
| 136 | `echo "ERROR: diabetes.csv not found at $DATA_PATH/diabetes.csv"` | print why |
| 137 | `exit 1` | and fail |
| 138 | `fi` | End of check |
| 141 | `if ! az ml data show \` | If this version is not registered yet... |
| 142 | `--name "$(dataName)" \` | data name |
| 143 | `--version "$(Build.BuildId)" \` | build ID as version |
| 144 | `--resource-group "$(resourceGroup)" \` | resource group |
| 145 | `--workspace-name "$(workspaceName)" \` | workspace |
| 146 | `>/dev/null 2>&1; then` | hide output; then continue |
| 148 | `az ml data create \` | register it |
| 149 | `--name "$(dataName)" \` | data name |
| 150 | `--version "$(Build.BuildId)" \` | version |
| 151 | `--type uri_folder \` | a folder of files |
| 152 | `--path "$DATA_PATH" \` | upload from this path |
| 153 | `--resource-group "$(resourceGroup)" \` | resource group |
| 154 | `--workspace-name "$(workspaceName)"` | workspace |
| 155 | `fi` | End of `if` |
| 157 | `az ml data show \` | Show the asset to confirm |
| 158 | `--name "$(dataName)" \` | data name |
| 159 | `--version "$(Build.BuildId)" \` | version |
| 160 | `--resource-group "$(resourceGroup)" \` | resource group |
| 161 | `--workspace-name "$(workspaceName)" \` | workspace |
| 162 | `--output json` | Output as JSON |

---

## 🤖 Submit the training job

```yaml
- task: AzureCLI@2
  displayName: 'Submit Azure ML training job'
  inputs:
    azureSubscription: '$(azureServiceConnection)'
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -e

      export SUBSCRIPTION_ID="$(az account show --query id -o tsv)"

      python - <<'PY'
      import os

      from azure.ai.ml import MLClient, command, Input, Output
      from azure.ai.ml.entities import Environment
      from azure.identity import AzureCliCredential

      training_script = os.environ["TRAINING_SCRIPT"]
      conda_file = os.environ["CONDA_FILE"]
      data_name = os.environ["DATA_NAME"]
      data_version = os.environ["DATA_VERSION"]

      for path in (training_script, conda_file):
          if not os.path.isfile(path):
              raise FileNotFoundError(f"File not found: {path}")

      ml_client = MLClient(
          AzureCliCredential(),
          os.environ["SUBSCRIPTION_ID"],
          os.environ["RESOURCE_GROUP"],
          os.environ["WORKSPACE_NAME"],
      )

      # Anonymous environment: rebuilt only when its definition changes
      training_environment = Environment(
          image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu22.04:latest",
          conda_file=conda_file,
      )

      # Built this way so Azure DevOps does not treat it as an expression
      training_data = "$" + "{{inputs.training_data}}"
      model_output = "$" + "{{outputs.model_output}}"

      training_job = command(
          code=".",
          command=(
              f'python "{training_script}" '
              f'--training-data "{training_data}" '
              f'--output-dir "{model_output}"'
          ),
          inputs={
              "training_data": Input(
                  type="uri_folder",
                  path=f"azureml:{data_name}:{data_version}",
              )
          },
          outputs={"model_output": Output(type="uri_folder")},
          environment=training_environment,
          compute=os.environ["COMPUTE_NAME"],
          experiment_name=os.environ["EXPERIMENT_NAME"],
          display_name="azure-devops-training",
      )

      submitted_job = ml_client.jobs.create_or_update(training_job)
      print(f"Submitted Azure ML job: {submitted_job.name}")

      ml_client.jobs.stream(submitted_job.name)

      # The release reads this to find the trained model
      with open("job_name.txt", "w") as f:
          f.write(submitted_job.name)
      print("Azure ML training job completed.")
      PY
  env:
    RESOURCE_GROUP: $(resourceGroup)
    WORKSPACE_NAME: $(workspaceName)
    COMPUTE_NAME: $(computeClusterName)
    EXPERIMENT_NAME: $(experimentName)
    TRAINING_SCRIPT: $(trainingScript)
    CONDA_FILE: $(condaFile)
    DATA_NAME: $(dataName)
    DATA_VERSION: $(Build.BuildId)
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 165 | `- task: AzureCLI@2` | Azure CLI task |
| 166 | `displayName: 'Submit Azure ML training job'` | Step name |
| 167 | `inputs:` | Task settings |
| 168 | `azureSubscription: '$(azureServiceConnection)'` | Azure connection |
| 169 | `scriptType: bash` | Bash |
| 170 | `scriptLocation: inlineScript` | Inline script |
| 171 | `inlineScript: \|` | Script starts |
| 172 | `set -e` | Stop on errors |
| 174 | `export SUBSCRIPTION_ID="$(az account show --query id -o tsv)"` | Pass the subscription ID to Python |
| 176 | `python - <<'PY'` | Run the following as Python, up to `PY` |
| 177 | `import os` | Read environment variables, check files |
| 179 | `from azure.ai.ml import MLClient, command, Input, Output` | Client, job builder, input and output types |
| 180 | `from azure.ai.ml.entities import Environment` | Environment type |
| 181 | `from azure.identity import AzureCliCredential` | Reuse the Azure CLI sign-in |
| 183 | `training_script = os.environ["TRAINING_SCRIPT"]` | Script path |
| 184 | `conda_file = os.environ["CONDA_FILE"]` | Conda file path |
| 185 | `data_name = os.environ["DATA_NAME"]` | Data name |
| 186 | `data_version = os.environ["DATA_VERSION"]` | Data version |
| 188 | `for path in (training_script, conda_file):` | For both required files... |
| 189 | `if not os.path.isfile(path):` | if one is missing |
| 190 | `raise FileNotFoundError(f"File not found: {path}")` | stop with an error |
| 192 | `ml_client = MLClient(` | Connect to the workspace |
| 193 | `AzureCliCredential(),` | with the CLI sign-in |
| 194 | `os.environ["SUBSCRIPTION_ID"],` | subscription |
| 195 | `os.environ["RESOURCE_GROUP"],` | resource group |
| 196 | `os.environ["WORKSPACE_NAME"],` | workspace |
| 197 | `)` | End of connection |
| 200 | `training_environment = Environment(` | Describe the cluster environment |
| 201 | `image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu22.04:latest",` | Base container image |
| 202 | `conda_file=conda_file,` | Packages to install |
| 203 | `)` | End of environment |
| 206 | `training_data = "$" + "{{inputs.training_data}}"` | Placeholder for the input path |
| 207 | `model_output = "$" + "{{outputs.model_output}}"` | Placeholder for the output path |
| 209 | `training_job = command(` | Define the job |
| 210 | `code=".",` | Upload the repo |
| 211 | `command=(` | Command to run on the cluster |
| 212 | `f'python "{training_script}" '` | run the training script |
| 213 | `f'--training-data "{training_data}" '` | pass the data location |
| 214 | `f'--output-dir "{model_output}"'` | pass the output location |
| 215 | `),` | End of command |
| 216 | `inputs={` | Job inputs |
| 217 | `"training_data": Input(` | the training data |
| 218 | `type="uri_folder",` | as a folder |
| 219 | `path=f"azureml:{data_name}:{data_version}",` | this exact version |
| 220 | `)` | End of input |
| 221 | `},` | End of inputs |
| 222 | `outputs={"model_output": Output(type="uri_folder")},` | Folder where the model is saved |
| 223 | `environment=training_environment,` | Use that environment |
| 224 | `compute=os.environ["COMPUTE_NAME"],` | Run on this cluster |
| 225 | `experiment_name=os.environ["EXPERIMENT_NAME"],` | Experiment name |
| 226 | `display_name="azure-devops-training",` | Name shown in studio |
| 227 | `)` | End of job |
| 229 | `submitted_job = ml_client.jobs.create_or_update(training_job)` | Submit the job |
| 230 | `print(f"Submitted Azure ML job: {submitted_job.name}")` | Print its name |
| 232 | `ml_client.jobs.stream(submitted_job.name)` | Wait and stream logs; fail if the job fails |
| 235 | `with open("job_name.txt", "w") as f:` | Open a file for the job name |
| 236 | `f.write(submitted_job.name)` | Write it for the release |
| 237 | `print("Azure ML training job completed.")` | Success message |
| 238 | `PY` | End of the Python block |
| 239 | `env:` | Values handed to the script |
| 240 | `RESOURCE_GROUP: $(resourceGroup)` | resource group |
| 241 | `WORKSPACE_NAME: $(workspaceName)` | workspace |
| 242 | `COMPUTE_NAME: $(computeClusterName)` | cluster |
| 243 | `EXPERIMENT_NAME: $(experimentName)` | experiment |
| 244 | `TRAINING_SCRIPT: $(trainingScript)` | script |
| 245 | `CONDA_FILE: $(condaFile)` | conda file |
| 246 | `DATA_NAME: $(dataName)` | data name |
| 247 | `DATA_VERSION: $(Build.BuildId)` | data version |

---

## 📦 Publish the artifact

```yaml
- task: PublishPipelineArtifact@1
  displayName: 'Publish build artifacts'
  inputs:
    targetPath: '$(Build.SourcesDirectory)'
    artifact: '$(artifactName)'
    publishLocation: 'pipeline'
```

| Line | Code | 💬 Meaning |
|---|---|---|
| 250 | `- task: PublishPipelineArtifact@1` | Task that saves files from the run |
| 251 | `displayName: 'Publish build artifacts'` | Step name |
| 252 | `inputs:` | Task settings |
| 253 | `targetPath: '$(Build.SourcesDirectory)'` | Publish the repo folder, including `job_name.txt` |
| 254 | `artifact: '$(artifactName)'` | Call it `drop` |
| 255 | `publishLocation: 'pipeline'` | Store it in Azure Pipelines |

---

## 🧠 Remember

- 🖥️ The **agent** runs these steps; the **cluster** runs the training.
- 🔁 Every run retrains the model.
- 🚀 Deployment happens in the release, not here.
