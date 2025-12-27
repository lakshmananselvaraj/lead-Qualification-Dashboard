# Git Push Instructions

## Step 1: Initialize Git Repository (if not already initialized)

```bash
cd "D:\Jaii's\Lead Generation Agent"
git init
```

## Step 2: Add Remote Repository

```bash
git remote add origin https://github.com/Jaisrinivasan23/Lead-Generation-Agent.git
```

## Step 3: Add All Files (excluding .gitignore patterns)

```bash
git add .
```

## Step 4: Check What Will Be Committed

```bash
git status
```

This should show files being added. Make sure .env is NOT in the list (it should be ignored).

## Step 5: Commit Your Changes

```bash
git commit -m "Initial commit: AI Lead Qualification Agent with Gmail and Instagram integration"
```

## Step 6: Set Default Branch to Main (if needed)

```bash
git branch -M main
```

## Step 7: Push to GitHub

```bash
git push -u origin main
```

If you get an authentication error, you may need to use a Personal Access Token:
- Go to GitHub → Settings → Developer settings → Personal access tokens
- Generate new token with 'repo' permissions
- Use the token as your password when prompted

## Alternative: Push with Token in URL

```bash
git push -u https://YOUR_TOKEN@github.com/Jaisrinivasan23/Lead-Generation-Agent.git main
```

Replace YOUR_TOKEN with your GitHub personal access token.

---

## Complete Command Sequence (Copy-Paste)

```bash
cd "D:\Jaii's\Lead Generation Agent"
git init
git remote add origin https://github.com/Jaisrinivasan23/Lead-Generation-Agent.git
git add .
git status
git commit -m "Initial commit: AI Lead Qualification Agent"
git branch -M main
git push -u origin main
```

---

## Verify .env is Ignored

Before pushing, verify .env is not included:

```bash
git status
```

You should NOT see `.env` in the list of files to be committed.

If you see .env, run:
```bash
git rm --cached .env
git commit -m "Remove .env from tracking"
```

---

## Future Updates

After making changes, use:

```bash
git add .
git commit -m "Description of changes"
git push
```

---

## Important Notes

⚠️ **NEVER commit .env file** - it contains secrets!
✅ **.gitignore is already configured** to exclude .env
✅ **All other necessary files will be included**
