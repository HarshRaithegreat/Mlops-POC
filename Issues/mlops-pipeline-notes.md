# 📘 Azure MLOps Pipeline Notes: Diabetes Model

**Flow:** commit → CI (test, register data, train) → release (register model, deploy) → REST endpoint

**Status when written:** CI passing ✅ · model version 36 registered ✅ · endpoint creation worked ✅ · model deployment ⏳ not yet confirmed (last run shown failed on quota)

---

## 1. 🙋 Your mistakes

| # | What happened | Fix | Lesson |
|---|---|---|---|
| 1 | Added `matplotlib` to the agent's `pip install`, not the training environment | Add it to the training conda list | The agent and the Azure ML cluster are **separate machines** |
| 2 | Left a trailing `\` after the last package | Remove it | `\` joins the next line to the command |
| 3 | Environment bumped to version 3 while the job still referenced `:2` | Stop hard-coding versions | A definition and its reference must match |
| 4 | Pipeline still pointed at `train_diabetes.py` (old SDK v1 script) | Use `train_diabetes_v2.py` | Check which file the log actually runs |
| 5 | Release ran on a Windows agent | Choose `ubuntu-latest` | Bash scripts need a Linux agent |
| 6 | Endpoint names that don't suit a work project | Use `diabetes-ep-<number>` | Names are visible in URLs, logs and billing |

## 2. 🤖 My (Claude’s) mistakes

| # | What I got wrong | What I should have done |
|---|---|---|
| 1 | Named the missing `dataName` as the most likely failure, though you had defined it | Asked for the error log first |
| 2 | Didn't ask to see the training script early, so missing packages surfaced one by one | Checked all imports at the start |
| 3 | Gave partial snippets, which made it easy to edit the wrong section | Given the full file or exact locations sooner |
| 4 | My full YAML still pointed to `train_diabetes.py` without checking its contents | Verified the script matched the arguments |
| 5 | Didn't warn about Windows line endings | Added `.gitattributes` with the deploy files |
| 6 | Didn't mention resource provider registration up front | Listed it as a prerequisite |
| 7 | Chose `Standard_DS3_v2` without checking your quota | Asked you to check quota first |

## 3. 🛠️ Errors and solutions

| Error | Cause | Solution |
|---|---|---|
| `404 ... diabetes-data/versions/29 was not found` | Data checked before it was registered | Remove the diagnose step |
| `No module named 'matplotlib'` / `'seaborn'` | Old script, packages not in training environment | `conda.yml` and the v2 script |
| `ENOENT ... D:\a\...\release.sh` | Windows agent, file not found at that path | Linux agent, check the artifact |
| `set: pipefail: invalid option name` | CRLF line endings | `sed -i 's/\r$//'`, then commit as LF |
| `SubscriptionNotRegistered` | Resource provider not registered | `az provider register` |
| `Not enough quota ... Standard_DS3_v2` | Needs 8 cores, limit is 6 | `Standard_DS2_v2` (needs 4) |

## 4. ✅ Best practices

**Code and repo**
- Keep packages in `conda.yml` files and pin versions, including the inference server.
- Use the same `scikit-learn` version for training and serving.
- Add `.gitattributes` containing `*.sh text eol=lf`.
- Add `.amlignore` so data, secrets and unneeded files aren't uploaded with the job.
- Never commit keys or passwords.

**Pipeline**
- Make failing tests stop the build: remove `continueOnError: true`, set `failTaskOnFailedTests: true`.
- Move the quick fixes from the release's inline script into the repo.
- Test in staging, then require approval before production.

**Model**
- Fix the random `alpha` or log it, so results can be reproduced.
- Set a quality gate, for example deploy only if MSE is below an agreed limit.

**Cost**
- Delete unused endpoints. Keep the compute cluster's minimum at 0.

## 5. ⚠️ What can still go wrong

| Risk | Sign | What to do |
|---|---|---|
| Failed `blue` deployment left behind | Retry fails to update it | Delete the deployment, then rerun |
| `DS2_v2` too small | Out of memory, crashes, timeouts | Request quota for a larger size |
| Sample input doesn't match the columns | Smoke test reports a shape error | Send one value per training feature |
| `job_name.txt` missing | Release fails at `cat` | Add the line in CI and rebuild |
| Package version mismatch | Model fails to load | Align both `conda.yml` files |
| Service connection lacks permission | `AuthorizationFailed` | Check its role on the resource group |
| Endpoint name taken | Creation fails | Pick another name |

## 6. 🔮 What would have gone wrong later

- **Old script fixed only by adding packages:** it would likely have failed next on `azureml.core`, and it read data from the wrong place.
- **Old script's model deployed:** the release looks for the model in the job's `model_output`, which that script never writes to.
- **Weak tests left as they are:** broken code could be trained and deployed despite failures.
- **Endpoints forgotten:** charges continue even with no traffic.

## 7. 📋 Checklist before the next release

- [ ] Latest CI build is green and `drop` has `job_name.txt` and `deploy/`
- [ ] Agent is `ubuntu-latest`
- [ ] Resource providers show `Registered`
- [ ] `instance_type` is `Standard_DS2_v2`
- [ ] Endpoint name is `diabetes-ep-7351` or similar
- [ ] Old unused endpoints are deleted
