$projectRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $projectRoot '胰腺癌类器官药物响应_中文论文.docx'
$target = Join-Path $projectRoot '胰腺癌类器官药物响应_中文论文.pdf'
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($source, $false, $true)
    Start-Sleep -Seconds 3
    $exported = $false
    for ($attempt = 1; $attempt -le 8; $attempt++) {
        try {
            $doc.ExportAsFixedFormat($target, 17)
            $exported = $true
            break
        } catch {
            if ($attempt -eq 8) { throw }
            Start-Sleep -Seconds 3
        }
    }
    if (-not $exported -or -not (Test-Path -LiteralPath $target)) { throw 'PDF export did not create the output file.' }
    Write-Output "PDF exported: $target"
} finally {
    if ($null -ne $doc) { try { $doc.Close(0) } catch { Write-Warning "Document close failed: $_" } }
    if ($null -ne $word) { try { $word.Quit() } catch { Write-Warning "Word quit failed: $_" } }
}
