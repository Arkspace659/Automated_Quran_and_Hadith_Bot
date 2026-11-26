# Facebook Page & GitHub Actions Setup Guide

Follow these steps to connect your automated publisher to your Facebook Page and run it 24/7 for free on GitHub Actions.

---

## Step 1: Create a Meta Developer App
1. Go to [Meta for Developers](https://developers.facebook.com/) and log in with the Facebook account that manages your Page.
2. Click **My Apps** → **Create App**.
3. Choose **Other** → **Business** as the app type, give it a name (e.g., `Daily Quran Hadith Bot`), and create it.

---

## Step 2: Generate a Never-Expiring Page Access Token
1. Open the [Graph API Explorer](https://developers.facebook.com/tools/explorer/).
2. Select your newly created **Meta App** in the top-right dropdown.
3. Under **User or Page**, select **Get Page Access Token** and choose the Facebook Page you want to automate.
4. Grant the following permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
5. Click **Generate Access Token** and copy the short-lived token.
6. Exchange it for a **Long-Lived User Token** using the [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/) (click **Extend Access Token** at the bottom), then query:
   ```
   GET https://graph.facebook.com/v21.0/me/accounts?access_token=YOUR_LONG_LIVED_USER_TOKEN
   ```
   The `access_token` returned inside your Page's object is a **never-expiring Page Access Token**, and the `id` field is your `FB_PAGE_ID`.

---

## Step 3: Add Secrets to GitHub
1. Push this repository to GitHub (private or public).
2. In your GitHub repository, go to **Settings** → **Secrets and variables** → **Actions**.
3. Click **New repository secret** and add:
   - `FB_PAGE_ID` = your Page ID
   - `FB_ACCESS_TOKEN` = your never-expiring Page Access Token

---

## Step 4: Test & Customize the Schedule
1. Go to the **Actions** tab in GitHub → **Publish Quran & Hadith Post** → **Run workflow**.
2. First run with `dry_run = true` to inspect the generated image artifact (`output/latest_post.png`) and caption.
3. Then run with `dry_run = false` to verify the first live post on your Facebook Page.
4. To change the posting frequency, edit `cron` in `.github/workflows/publish.yml`:
   - Every hour: `"0 * * * *"`
   - Every 3 hours: `"0 */3 * * *"`
   - Twice daily (08:00 & 20:00 UTC): `"0 8,20 * * *"`
