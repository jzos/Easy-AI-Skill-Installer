param([string]$ZipFile = "")
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.IO.Compression.FileSystem

$zipPath = $ZipFile
if (-not $zipPath -or -not (Test-Path $zipPath)) {
  $dlg = New-Object System.Windows.Forms.OpenFileDialog
  $dlg.Filter = "AI Skill ZIP files (*.zip)|*.zip"
  $dlg.Title = "Select any AI Skill .zip file to install"
  if ($dlg.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { exit 0 }
  $zipPath = $dlg.FileName
}

$tmp = Join-Path $env:TEMP ("skill_install_" + [Guid]::NewGuid().ToString("N"))
[System.IO.Compression.ZipFile]::ExtractToDirectory($zipPath, $tmp)

$skillMd = Get-ChildItem -Path $tmp -Recurse -Filter "SKILL.md" | Select-Object -First 1
if (-not $skillMd) {
  [System.Windows.Forms.MessageBox]::Show("No SKILL.md found inside this ZIP file.", "Easy AI Skill Installer")
  Remove-Item $tmp -Recurse -Force
  exit 1
}

$skillRoot = $skillMd.Directory.FullName
$content = Get-Content $skillMd.FullName -Raw
$skillName = $skillMd.Directory.Name
if ($content -match "(?m)^name:\s*([a-zA-Z0-9\-]+)") { $skillName = $Matches[1].ToLower() }

$targets = @(
  (Join-Path $env:USERPROFILE ".agents\skills\$skillName"),
  (Join-Path $env:USERPROFILE ".hermes\skills\$skillName"),
  (Join-Path $env:USERPROFILE ".claude\skills\$skillName"),
  (Join-Path $env:USERPROFILE ".gemini\skills\$skillName"),
  (Join-Path $env:USERPROFILE ".grok\skills\$skillName"),
  (Join-Path $env:USERPROFILE ".cursor\skills\$skillName")
)

foreach ($dst in $targets) {
  $parent = Split-Path $dst -Parent
  if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  Copy-Item -Path $skillRoot -Destination $dst -Recurse -Force
}

Remove-Item $tmp -Recurse -Force
[System.Windows.Forms.MessageBox]::Show(
  "All done! Installed /$skillName into Hermes, Claude Code, Codex/Universal Hub, Gemini CLI, Grok Build, and Cursor.",
  "Easy AI Skill Installer"
)
