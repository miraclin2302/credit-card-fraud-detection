# ===================================================
# Git Update Script - For Pushing Changes
# ===================================================
# Use this script after making changes to push updates
# ===================================================

# Navigate to project
cd "d:\credit card\fraudnet-x"

# Show current status
Write-Host "`n📊 Current Git Status:" -ForegroundColor Cyan
git status

# Ask for commit message
Write-Host "`n💬 Enter commit message (or press Enter for default):" -ForegroundColor Yellow
$commitMsg = Read-Host

if ([string]::IsNullOrWhiteSpace($commitMsg)) {
    $commitMsg = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
}

# Add all changes
Write-Host "`n➕ Adding all changes..." -ForegroundColor Cyan
git add .

# Commit
Write-Host "💾 Creating commit..." -ForegroundColor Cyan
git commit -m "$commitMsg"

# Push
Write-Host "🚀 Pushing to GitHub..." -ForegroundColor Cyan
git push

Write-Host "`n✅ Changes pushed successfully!" -ForegroundColor Green
Write-Host "📌 View at: " -NoNewline
git remote get-url origin
