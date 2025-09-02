This file helps you push the project to GitHub from Windows PowerShell.

Checklist (what I'll do for you locally):
- Create a repository on GitHub (you must do this or provide a remote URL).
- Initialize git locally, add files, commit, add remote, and push.

Quick steps (PowerShell):

1. Install Git for Windows if you don't have it: https://git-scm.com/download/win

2. From PowerShell in the project root run:

```powershell
cd "C:\Users\maymo\Documents\augment-projects\chatbot L-mobile"
git init
git add -A
git commit -m "Initial commit"
# replace <your-remote-url> with the GitHub repo URL (HTTPS or SSH)
git remote add origin <your-remote-url>
git branch -M main
git push -u origin main
```

Notes:
- If you prefer a different default branch name, replace `main` appropriately.
- If you use SSH, ensure your SSH keys are configured with GitHub.
- If the repo already exists and has commits, you may need to pull or force push carefully.

Optional: run the helper script `scripts\push_to_github.ps1` after you set the remote URL.
