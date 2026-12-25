# Lab: Patch VMs and read their OS inventory with VM Manager

**Goal:** operate a fleet of VMs without logging in to each one. You turn on VM Manager, read a VM's OS inventory and vulnerability report, run a patch job against VMs selected by label, and schedule a weekly patch deployment.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. Two `e2-small` VMs for under an hour cost a few cents. VM Manager has no charge for a handful of VMs. Delete the VMs at the end.

**Before you start:** watch the lesson "VM Manager in practice: OS patch management, OS inventory and OS policies". Continue in the project from the first lab, with the Compute Engine API enabled. The VMs need outbound internet access to download updates, so they get external addresses here; in the networking section you will use Cloud NAT instead.

## Step 1: Turn on VM Manager

VM Manager needs its API and the `enable-osconfig` metadata key. The OS Config agent is already installed on Google's Debian images.

```bash
export ZONE=us-central1-a
gcloud services enable osconfig.googleapis.com
gcloud compute project-info add-metadata --metadata=enable-osconfig=TRUE
```

The last command prints `Updated [.../projects/...]`. Setting it on the project turns VM Manager on for every VM in the project; you can also set it per VM.

## Step 2: Create two labelled VMs

```bash
gcloud compute instances create web-1 web-2 --zone=$ZONE \
  --machine-type=e2-small --image-family=debian-12 --image-project=debian-cloud \
  --labels=env=dev,patch-group=web
```

The output lists both VMs as `RUNNING`. They use the Compute Engine default service account, which the agent uses to report to VM Manager.

## Step 3: Read the OS inventory and vulnerability report

The agent reports a few minutes after boot. Wait about five minutes, then:

```bash
gcloud compute os-config inventories describe web-1 --location=$ZONE \
  --format="yaml(osInfo)"
```

You see `osInfo` with the long name (Debian GNU/Linux 12), kernel version and hostname. Now count the packages it reports:

```bash
gcloud compute os-config inventories describe web-1 --location=$ZONE --view=full \
  --format=json | grep -c '"installedPackage"'
```

The number is in the hundreds: every installed package, collected without SSH.

Read the vulnerability report:

```bash
gcloud compute os-config vulnerability-reports describe web-1 --location=$ZONE \
  --format="value(vulnerabilities.len())"
```

The number of known vulnerabilities in the installed packages. The count varies with the image and the day, even on a current image, because unfixed low-severity issues are listed too; look at the severities rather than the total.

**UI alternative:** **Compute Engine > VM Manager > OS inventory** shows the same data for all VMs; open `web-1` for packages and vulnerabilities.

If either command says the inventory isn't found, wait a few more minutes: the first report can take up to ten.

## Step 4: Run a patch job on VMs selected by label

Patch only the VMs in the `web` patch group, with no reboot, as you would during working hours:

```bash
gcloud compute os-config patch-jobs execute \
  --instance-filter-group-labels=patch-group=web \
  --display-name="web patch now" \
  --reboot-config=never \
  --description="Apply OS updates to the web group"
```

The command waits and prints the job's progress, then a summary. When it ends, the job's `state` is `SUCCEEDED` and `instanceDetailsSummary` shows two VMs in `succeededInstanceCount` (or `succeededRebootRequiredInstanceCount` if updates need a reboot).

List the result per VM:

```bash
JOB=$(gcloud compute os-config patch-jobs list --sort-by=~createTime --limit=1 --format="value(name.basename())")
gcloud compute os-config patch-jobs list-instance-details $JOB
```

Each VM shows the state `SUCCEEDED` or `SUCCEEDED_REBOOT_REQUIRED`. The second means the VM needs a reboot to finish, which you would plan for a maintenance window.

## Step 5: Schedule a weekly patch deployment

A patch deployment repeats a patch job on a schedule. Create one for every Sunday at 03:00 UTC that may reboot when needed:

```bash
cat > weekly-patch.yaml <<'EOF'
instanceFilter:
  groupLabels:
  - labels:
      patch-group: web
patchConfig:
  rebootConfig: DEFAULT
recurringSchedule:
  timeZone:
    id: UTC
  timeOfDay:
    hours: 3
  frequency: WEEKLY
  weekly:
    dayOfWeek: SUNDAY
duration: 3600s
EOF
gcloud compute os-config patch-deployments create weekly-web --file=weekly-patch.yaml
gcloud compute os-config patch-deployments describe weekly-web --format="yaml(recurringSchedule.nextExecuteTime)"
```

The last command shows the next Sunday at 03:00 UTC.

**UI alternative:** **Compute Engine > VM Manager > Patch > Schedule patch** builds the same deployment.

## Check your work

- The inventory for `web-1` shows Debian 12 and hundreds of packages.
- The patch job ended `SUCCEEDED` for both VMs.
- `weekly-web` exists with a next run on a Sunday.

## Clean up

```bash
gcloud compute os-config patch-deployments delete weekly-web --quiet
gcloud compute instances delete web-1 web-2 --zone=$ZONE --quiet
rm -f weekly-patch.yaml
```

You can leave `enable-osconfig=TRUE` on the project; it costs nothing. To remove it: `gcloud compute project-info remove-metadata --keys=enable-osconfig`.

## Troubleshooting

- **The inventory is never found.** Check that `enable-osconfig` is `TRUE` with `gcloud compute project-info describe --format="value(commonInstanceMetadata.items)"`, and that the VMs have a service account and internet access. Restarting the VM makes the agent re-read the metadata.
- **The patch job shows `NO_AGENT_DETECTED` for a VM.** The agent hasn't reported yet. Wait a few minutes and run the job again.
- **Creating the patch job is refused, or VM Manager says it is in limited mode.** Patch jobs need the full feature set: run `gcloud compute os-config project-feature-settings update --patch-and-config-feature-set=full` and try again.
- **The patch job fails with a permission error.** The VM's service account needs to reach the OS Config API; the default service account with default scopes works. If you created VMs with no service account, recreate them with the default one.
