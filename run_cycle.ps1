# MARKT Autonomous Local Cycle Runner ($0)
$ErrorActionPreference = 'Stop'
Set-Location 'c:\Users\Batuhan Acaloğlu\Desktop\markt'
python cli.py intel | Out-Null
python cli.py studio | Out-Null
python cli.py site | Out-Null
python cli.py dispatch --live
