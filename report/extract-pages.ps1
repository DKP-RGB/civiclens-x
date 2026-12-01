param(
  [Parameter(Mandatory = $true)][string]$InPath,
  [Parameter(Mandatory = $true)][string]$OutPath
)

# Extracts the printed page number of every non-empty paragraph in the built
# report, using Word's own pagination. The Abstract page is printed page 1, so
# printed = physical - (abstractPhysical - 1); Word's adjusted page information
# already accounts for the section's pgNumType start value.
$ErrorActionPreference = 'Stop'

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($InPath, $false, $true)
  $doc.Fields.Update() | Out-Null
  $doc.Repaginate()

  $abstractPhysical = $null
  foreach ($p in $doc.Paragraphs) {
    $text = $p.Range.Text
    if ($null -eq $text) { continue }
    $text = $text.Trim([char]13, [char]10, [char]7, ' ')
    if ($text -eq 'ABSTRACT') {
      $abstractPhysical = [int]$p.Range.Information(3)
      break
    }
  }
  if ($null -eq $abstractPhysical) { throw 'ABSTRACT page not found' }

  $offset = $abstractPhysical - 1
  $map = [ordered]@{}
  $seen = @{}

  foreach ($p in $doc.Paragraphs) {
    $text = $p.Range.Text
    if ($null -eq $text) { continue }
    $text = $text.Trim([char]13, [char]10, [char]7, ' ')
    if ($text.Length -eq 0) { continue }
    if ($seen.ContainsKey($text)) { continue }
    $physical = [int]$p.Range.Information(3)
    $seen[$text] = $true
    $map[$text] = $physical - $offset
  }

  $json = $map | ConvertTo-Json -Depth 3
  [System.IO.File]::WriteAllText($OutPath, $json, (New-Object System.Text.UTF8Encoding($false)))

  "abstract_physical=$abstractPhysical offset=$offset entries=$($map.Count)"
  $doc.Close($false)
}
finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
