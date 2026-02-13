Param(
  [string]$Token,
  [string]$User = "AgentAllHere"
)

if(-not $Token){
  Write-Host "Usage: .\create_repo_script.ps1 -Token <GH_TOKEN> [-User <github_username>]"
  exit 1
}

$env:GITHUB_TOKEN = $Token
$repoName = "SkygraphMap"
$body = @{ name = $repoName; private = $true; description = "SkygraphMap renders and scripts" } | ConvertTo-Json

# create repo under user's account
$create = Invoke-RestMethod -Headers @{ Authorization = "token $env:GITHUB_TOKEN" } -Method Post -Uri https://api.github.com/user/repos -Body $body
Write-Host "Created repo:" $create.full_name

# git push
git init
git add .
git commit -m "Initial import: SkygraphMap"
git branch -M main
git remote add origin "https://$env:GITHUB_TOKEN@github.com/$User/$repoName.git"
git push -u origin main

# invite collaborator Loupv
$inviteBody = @{ permission = "push" } | ConvertTo-Json
Invoke-RestMethod -Headers @{ Authorization = "token $env:GITHUB_TOKEN" } -Method Put -Uri "https://api.github.com/repos/$User/$repoName/collaborators/Loupv" -Body $inviteBody

# cleanup
Remove-Item Env:GITHUB_TOKEN
Write-Host "Done. Repo pushed and collaborator invited."
