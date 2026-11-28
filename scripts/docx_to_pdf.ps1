# Convierte un DOCX a PDF con Microsoft Word (respaldo del informe). Uso: pwsh scripts/docx_to_pdf.ps1 ruta.docx
param([Parameter(Mandatory=$true)][string]$Docx)
$src = (Resolve-Path $Docx).Path
$pdf = $src -replace '\.docx$', '.pdf'
$job = Start-Job -ScriptBlock { param($s, $p)
  $w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0
  try { $d = $w.Documents.Open($s, $false, $true); $d.SaveAs([ref]$p, [ref]17); $n = $d.ComputeStatistics(2); $d.Close([ref]0); "paginas=$n" }
  finally { $w.Quit() } } -ArgumentList $src, $pdf
if (Wait-Job $job -Timeout 150) { Receive-Job $job; "pdf=$pdf" } else { Stop-Job $job; throw "Tiempo de espera agotado" }
