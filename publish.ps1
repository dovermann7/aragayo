param(
  [string]$Message = "Publish notes from Obsidian"
)

$ErrorActionPreference = "Stop"
Write-Host "1/3 Building aragayo.com..." -ForegroundColor Cyan
python build.py

Write-Host "2/3 Staging vault and site updates..." -ForegroundColor Cyan
git add vault src build.py .github publish.ps1 README.md

$status = git status --porcelain
if (-not $status) {
  Write-Host "No changes to publish." -ForegroundColor Yellow
  exit 0
}

Write-Host "3/3 Committing & pushing to Git..." -ForegroundColor Cyan
git commit -m $Message
git push
Write-Host "Done! GitHub Actions / Cloudflare Pages will deploy automatically." -ForegroundColor Green
