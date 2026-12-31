# Lab: A Grafana-managed alert with a webhook contact point

**Goal**: create an alert in Grafana itself: a webhook contact point, an alert rule on the shop's error ratio, and a notification policy that routes it by label. Then watch it fire next to the Prometheus alert from the Alertmanager lab, and export the rule as YAML.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, mostly in the Grafana web UI. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running, including the `webhook` receiver from the Alertmanager lab and the provisioned Prometheus data source. Open Grafana (port 3000) and log in. Menu names below are from Grafana 13; if a label differs slightly in your version, look for the same word in the same place.

## Step 1: Create a webhook contact point

A **contact point** says how and where to send notifications.

1. In the left menu select **Alerting > Notification configuration**, open the **Contact points** tab, then select **New contact point** (older versions: **Alerting > Contact points**).
2. **Name**: `shop-webhook`.
3. **Integration**: `Webhook`.
4. **URL**: `http://webhook:9000/` (the Grafana server sends it, so it uses the Compose service name).
5. Select **Test**, then **Send test notification**. In a terminal, run `docker compose logs webhook --tail 3`: you see a test notification with `status=firing` from Grafana.
6. Select **Save contact point**.

## Step 2: Create the alert rule

1. Select **Alerting > Alert rules**, then **+ New alert rule**.
2. **Enter alert rule name**: `Shop error ratio high`.
3. **Define query and alert condition**: choose the **Prometheus** data source, switch the query editor from **Builder** to **Code**, and enter:

```promql
sum(rate(shop_requests_total{service="shop", code=~"5.."}[2m])) / sum(rate(shop_requests_total{service="shop"}[2m]))
```

4. Under the query, set the **alert condition** to **IS ABOVE** `0.1`. In the advanced view this is two expressions: a **Reduce** (last value) and a **Threshold** (is above 0.1). Select **Preview** (or **Run queries**): the shop's current error ratio shows as about 0.02, and the condition as **Normal**.
5. **Add folder and labels**: create a new folder `Shop alerts`. Add two labels: `team` = `shop` and `severity` = `page`.
6. **Set evaluation behavior**: create a new evaluation group `shop` with an evaluation interval of `30s`. Set the **Pending period** to `1m`.
7. **Configure notifications**: turn on **Advanced options** in this section, so the rule uses the **Default policy** tree (not a contact point directly) and routing follows the policy you build next.
8. **Configure notification message**: **Summary** `More than 10% of shop requests are failing`.
9. Select **Save rule and exit**.

The rule list shows the new rule in the folder **Shop alerts**, group **shop**, in the state **Normal**.

## Step 3: Route it with a notification policy

**Notification policies** are a routing tree, like Alertmanager's `route`: alerts start at the default policy and go to the first child policy whose matchers fit.

1. Select **Alerting > Notification configuration** and open the **Notification policies** tab.
2. On the **Default policy**, select **Add route** (older versions: **New child policy**).
3. **Label** `team`, **Operator** `=`, **Value** `shop`.
4. **Contact point**: `shop-webhook`.
5. Open **Override general timings** and set **Group wait** to `10s` and **Group interval** to `1m`, so the lab doesn't make you wait long.
6. Select **Add route** at the bottom of the form.

Alerts with `team=shop` now go to the webhook. The Prometheus rules carry the same label, but Prometheus sends its alerts to its own Alertmanager, not to Grafana's, so this policy only routes Grafana-managed rules.

## Step 4: Make it fire

1. Add `ERROR_RATE: "0.5"` to the shop's `environment` in `compose.yaml` and recreate it:

```bash
docker compose up -d shop
docker compose logs -f webhook
```

2. Watch **Alerting > Alert rules**. Within about a minute the rule turns **Pending**; after the 1-minute pending period it turns **Firing** (the Alerting state).
3. The webhook prints Grafana's notification:

```text
notification: status=firing receiver=shop-webhook group={"alertname": "Shop error ratio high", "grafana_folder": "Shop alerts"}
  alert firing: {"alertname": "Shop error ratio high", "grafana_folder": "Shop alerts", "severity": "page", "team": "shop"} summary=More than 10% of shop requests are failing
```

Grafana groups by folder and alert name by default, so the group labels differ from Alertmanager's.

4. A minute or two later the Prometheus alert `ShopHighErrorRatio` also fires through Alertmanager, and the webhook prints a second notification for the **same problem**. In a real team that is two pages for one incident. Pick one system per alert: Prometheus rules and Alertmanager when rules live in Git next to the metrics, Grafana-managed rules when a rule mixes data sources or the team manages alerts in the UI.

5. Fix the shop: remove the `ERROR_RATE: "0.5"` line and run `docker compose up -d shop`. A few minutes later both alerts resolve.

## Step 5: Export the rule as YAML

1. In **Alerting > Alert rules**, open the menu of `Shop error ratio high` (**More**) and select **Export**. Choose **YAML**.
2. Read the result. It starts with `apiVersion: 1` and `groups:`, then the group `shop` with `folder: Shop alerts` and `interval: 30s`, and the rule with its three queries (`A` the PromQL, `B` the reduce, `C` the threshold), `for: 1m`, labels and annotations.

That file is exactly what file provisioning reads: saved under `grafana/provisioning/alerting/`, it creates the rule at start-up, as the dashboard lab did for dashboards. Contact points and policies export the same way.

You can also do Steps 1 to 3 through Grafana's HTTP API, which is how automation creates alerting resources. For example, the contact point (use your Grafana password if you changed it from `admin`):

```bash
curl -s -u admin:admin -H 'Content-Type: application/json' -H 'X-Disable-Provenance: true' \
  -X POST localhost:3000/api/v1/provisioning/contact-points \
  -d '{"name":"shop-webhook-api","type":"webhook","settings":{"url":"http://webhook:9000/"}}'
```

## Check your work

- The rule `Shop error ratio high` reached **Firing**.
- The webhook logs show a notification with `receiver=shop-webhook` and the summary from your rule.
- You exported the rule as YAML and can point to its query, threshold, pending period and labels.

## Clean up

Make sure the `ERROR_RATE` line is gone and the shop was recreated. To stop the Grafana rule from paging alongside the Prometheus one in later labs, open it in **Alerting > Alert rules** and select **Pause evaluation** (or delete it). If you created `shop-webhook-api` with the API, delete it on the **Contact points** tab. Grafana in this stack has no data volume, so objects made in its UI last only until the container is removed (`docker compose down` or a recreate); files under `grafana/provisioning` come back every time, which is one more reason to keep alerting as code. Keep the `obs-lab` folder; when you stop for the day, run `docker compose down` and stop the Codespace.
