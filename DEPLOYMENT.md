# GitHub and live demo setup

The core project is a command-line tool. The optional Streamlit demo is read-only and shows only the included sanitized sample. It doesn't accept customer inbox uploads or send replies.

## Publish the repository

1. Create a new repository at GitHub. Choose **Public**, name it (for example, `kha-inbox-triage`), and leave “Add a README,” `.gitignore`, and license unchecked because this project already has those files.
2. Open PowerShell in this project folder, `outputs/kha-triage`.
3. Run the local demo and tests:

   ```powershell
   python run.py tests/fixtures/client-inbox.json
   python -m pip install -r requirements.txt
   python -m pytest
   ```

4. Start Git and make the first commit:

   ```powershell
   git init
   git add .
   git commit -m "Build safe support inbox triage demo"
   git branch -M main
   ```

5. Connect the local project to the empty GitHub repository and push it. Replace the URL with the one GitHub displays for your new repository:

   ```powershell
   git remote add origin https://github.com/YOUR_USERNAME/kha-inbox-triage.git
   git push -u origin main
   ```

6. Open the repository page while signed out or in a private browser window and confirm it is public and the README loads. Submit that repository URL in the application.

## Deploy the optional public demo

1. Push the public GitHub repository first. Streamlit Community Cloud deploys from a GitHub repository and needs permission to access it.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and authorize the repository access you want it to use.
3. Choose **Create app**, then select the repository and `main` branch.
4. Set the app file path to `web/streamlit_app.py`. The app's dependency file is `web/requirements.txt`.
5. Optionally choose a public app subdomain, then deploy.
6. Wait for the build to finish. Open the resulting `*.streamlit.app` URL and check that the triage table, selected-message view, and JSON download work.
7. Submit both the GitHub repository URL and the Streamlit URL if you want to provide both links.

The live app uses only invented, sanitized fixture data. Keep it that way; do not upload real customer messages to this public demo.

