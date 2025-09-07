# Cloud Automation (GitHub Actions)

This repo runs `Run.py` on a schedule **for free** using GitHub Actions.

## How to deploy in ~2 minutes
1. Create a **new GitHub repository** (public is 100% free; private has generous free minutes).
2. Upload these files to the repo (drag-drop the ZIP contents).
3. If your automation needs credentials, go to **Settings → Secrets and variables → Actions** and add them.
4. The workflow runs **Mon & Thu at 18:00 UTC** by default. Edit `.github/workflows/run.yml` to change the cron.
5. You can also click **Actions → automation-runner → Run workflow** to run it on demand.

### Next steps
- Replace `functions.py` with your **real** module (or make `functions/` a package and fix the import).
- Add your Python dependencies to `requirements.txt`.
- Check the run logs in **Actions** after it executes.
