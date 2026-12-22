# Lab: Ground answers in your own documents with Agent Search

**Goal:** Put three short policy documents in Cloud Storage, index them with Agent Search, and check that the search app answers questions with citations to your documents. You will also check that it does not invent an answer when the documents have no answer.

**Where and cost:** Your Google Cloud lab project, in the console and Cloud Shell. Allow about 15 minutes, plus indexing time. Cloud Storage for three small text files costs almost nothing. Agent Search charges for indexed data and for queries, and generative answers can add cost. A free trial may cover this lab. Check the current Agent Search pricing page before you start. The clean-up step removes everything this lab creates.

**Before you start:**

- Use your `agent-lab-<your initials>` project from the earlier labs, with its budget alert in place.
- The console changes often. If a menu or field name differs from these steps, search for the product name in the console's top search bar, and check the current Agent Search documentation.

## Create the bucket and upload the documents

1. Open Cloud Shell from the console toolbar. Confirm that the project is your lab project:

   ```bash
   gcloud config get-value project
   ```

   The output is your lab project ID.

2. Create a bucket. Its name uses your project ID, so it is unique worldwide:

   ```bash
   BUCKET="$(gcloud config get-value project)-policies"
   gcloud storage buckets create "gs://${BUCKET}" --location=us-central1 --uniform-bucket-level-access
   echo "${BUCKET}"
   ```

   Use your lab region instead of `us-central1` if it is different. The command prints a "Creating" line, and `echo` shows the bucket name. Note the name, because you need it later.

   *Console alternative:* Go to **Cloud Storage > Buckets > Create**, enter the same name, choose **Region** and your lab region, and keep the other defaults.

3. Create the three sample documents. Paste this whole block:

   ```bash
   mkdir -p ~/policies && cd ~/policies
   cat > refund-policy.txt <<'EOF'
   Example Ltd Refund Policy
   Customers can request a refund within 30 days of delivery.
   Items must be unused and in their original packaging.
   Refunds go back to the original payment method within 10 working days.
   EOF
   cat > shipping-policy.txt <<'EOF'
   Example Ltd Shipping Policy
   We ship to India, the United Kingdom and Singapore only.
   Standard delivery takes 5 to 7 working days.
   Orders over the free-shipping threshold shown at checkout ship free.
   EOF
   cat > account-security-policy.txt <<'EOF'
   Example Ltd Account Security Policy
   Customers must change their password every 90 days.
   Two-step verification is required for all business accounts.
   We never ask for your password by email or chat.
   EOF
   ls
   ```

   `ls` lists the three `.txt` files.

4. Upload the files to a `policies/` folder in the bucket:

   ```bash
   gcloud storage cp ~/policies/*.txt "gs://${BUCKET}/policies/"
   ```

   The output shows one copy line for each file and ends with the three files completed.

## Create the search app and data store

**Cost warning:** The next steps create Agent Search resources that bill while they exist. Complete the clean-up when you finish.

5. In the console search bar, type **Agent Search** and open it. If the console asks you to enable an API or accept terms, select **Enable** or **Continue**.

   *CLI alternative:* `gcloud services enable discoveryengine.googleapis.com`. This is the API that has served Agent Search. If the documentation lists a different API name, use that name.

6. Go to **Apps > Create app**. Choose the general **Custom search** (or **Search**) app type, then select **Create**.

7. Fill in the app details:
   - **App name:** `policy-search`
   - **Company or organisation name:** `Example Ltd`
   - **Location:** `global`
   - Turn on the options that enable generative answers with citations. They may be labelled **Enterprise edition features** and **Advanced LLM features**. These options can add cost, so check the pricing page.

   Select **Continue**.

8. On the data store step, select **Create data store**. Then choose:
   - **Source:** **Cloud Storage**
   - **Data kind:** **Unstructured documents**
   - **Sync frequency:** one-time import
   - **Folder:** browse to your bucket and select `policies`

   Select **Continue**.

9. Set **Data store name:** `policy-docs`, keep the default location and parsing options, and select **Create**. Back on the app page, select `policy-docs` and select **Create**.

10. Open **Data stores > policy-docs** and look at the **Activity** and **Documents** tabs. Wait until the import shows as complete and the three documents are listed. For three small files this usually takes a few minutes, but it can take longer.

## Ask grounded questions

11. Open **Apps > policy-search > Preview**. Ask these questions one at a time and look at the answer and its citations:

    | Question | Expected source |
    |---|---|
    | `How many days do I have to request a refund?` | `refund-policy.txt` (30 days) |
    | `Which countries do you ship to?` | `shipping-policy.txt` |
    | `How often must I change my password?` | `account-security-policy.txt` (90 days) |

    Select each citation marker or result link to confirm that it opens the right document.

12. Ask a question the documents do not answer: `What is your phone support number?`

    The app should say that it cannot find an answer, or it should show no summary. It should not give you a phone number. Note how the app responds. This is grounding at work: the answer can only use what the data store holds.

## Check your work

- The preview answers all three questions, and each answer cites the correct document.
- The fourth question gets no invented answer.

## Clean up

Delete the resources in this order. You must delete the app before you can delete a data store that it uses.

1. **Agent Search > Apps:** open the actions menu for `policy-search`, select **Delete**, and confirm.
2. **Agent Search > Data stores:** open the actions menu for `policy-docs`, select **Delete**, and confirm.
3. Delete the bucket and its files in Cloud Shell:

   ```bash
   gcloud storage rm --recursive "gs://$(gcloud config get-value project)-policies"
   rm -r ~/policies
   ```

Keep the lab project and your saved prompt from the earlier lab, because later labs use them.
