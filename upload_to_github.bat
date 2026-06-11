@echo off
echo Initiating upload to GitHub...
git init
git add .
git commit -m "Initial commit: Telegram Circle Bot"
git branch -M main
git remote add origin https://github.com/azurebitcoin/circle_bot.git
git push -u origin main
pause
