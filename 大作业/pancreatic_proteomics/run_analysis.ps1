$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:LC_ALL = 'Chinese (Simplified)_China.utf8'
$env:MPLCONFIGDIR = Join-Path $PSScriptRoot '.matplotlib'
python pancreatic_proteomics/scripts/prepare_tissue.py
if ($LASTEXITCODE -ne 0) { throw 'Input preparation failed' }
& 'C:\Program Files\R\R-4.4.2\bin\Rscript.exe' pancreatic_proteomics/scripts/analyze_limma.R
if ($LASTEXITCODE -ne 0) { throw 'limma analysis failed' }
python pancreatic_proteomics/scripts/summarize_tissue.py
if ($LASTEXITCODE -ne 0) { throw 'Summary failed' }
python pancreatic_proteomics/scripts/pathway_ora.py
if ($LASTEXITCODE -ne 0) { throw 'Pathway analysis failed' }
python pancreatic_proteomics/scripts/build_review_html.py
if ($LASTEXITCODE -ne 0) { throw 'Review HTML failed' }
