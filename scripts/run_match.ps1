param(
    [string]$Agent = "my_agent/player.py",
    [string]$Opponent = "grind",
    [int]$Port = 19921
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
& "$root/bvr-mission-20261126/.venv/Scripts/python.exe" "$PSScriptRoot/evaluate.py" --agent "$root/$Agent" --opponents $Opponent --repeats 1 --port $Port --label manual
exit $LASTEXITCODE
