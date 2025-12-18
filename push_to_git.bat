@echo off
git init
git add .
git commit -m "Initial commit of Background Check Agent v1.0"
git branch -M main
git remote remove origin
git remote add origin https://github.com/ujjwaltiwari01/legal-research-and-background-check-automation-.git
git push -u origin main
pause
