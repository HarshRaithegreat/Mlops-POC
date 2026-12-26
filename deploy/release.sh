#!/bin/bash
set -euo pipefail
# Arguments: resource group, workspace, endpoint name, build ID
RG="$1"; WS="$2"; ENDPOINT="$3"; BUILD_ID="$4"
DROP="$(cd "$(dirname "$0")/.." && pwd)"
SCOPE=(--resource-group "$RG" --workspace-name "$WS")

az extension add --name ml --upgrade

JOB_NAME="$(cat "$DROP/job_name.txt")"

# 1. Register the model produced by the training job
if ! az ml model show --name diabetes-model --version "$BUILD_ID" "${SCOPE[@]}" >/dev/null 2>&1; then
  az ml model create --name diabetes-model --version "$BUILD_ID" --type custom_model \
    --path "azureml://jobs/$JOB_NAME/outputs/model_output/paths/outputs/models/" "${SCOPE[@]}"
fi

# 2. Create the endpoint once
if ! az ml online-endpoint show --name "$ENDPOINT" "${SCOPE[@]}" >/dev/null 2>&1; then
  az ml online-endpoint create --name "$ENDPOINT" --auth-mode key "${SCOPE[@]}"
fi

# 3. Remove a failed deployment left by an earlier run
STATE="$(az ml online-deployment show --name blue --endpoint-name "$ENDPOINT" "${SCOPE[@]}" \
  --query provisioning_state -o tsv 2>/dev/null || true)"
if [ "$STATE" = "Failed" ]; then
  az ml online-deployment delete --name blue --endpoint-name "$ENDPOINT" --yes "${SCOPE[@]}"
fi

# 4. Deploy the model
az ml online-deployment create --file "$DROP/deploy/deployment.yml" \
  --set endpoint_name="$ENDPOINT" model="azureml:diabetes-model:$BUILD_ID" \
  --all-traffic "${SCOPE[@]}"

# 5. Smoke test
az ml online-endpoint invoke --name "$ENDPOINT" \
  --request-file "$DROP/deploy/sample.json" "${SCOPE[@]}"