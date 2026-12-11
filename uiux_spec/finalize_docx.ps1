param(
    [Parameter(Mandatory = $true)][string]$Docx,
    [Parameter(Mandatory = $true)][string]$Pdf
)

$ErrorActionPreference = 'Stop'

function Update-StoryFields {
    param([Parameter(Mandatory = $true)]$Document)
    foreach ($story in $Document.StoryRanges) {
        $range = $story
        while ($null -ne $range) {
            [void]$range.Fields.Update()
            $range = $range.NextStoryRange
        }
    }
}

$docxPath = (Resolve-Path -LiteralPath $Docx).Path
$pdfPath = [System.IO.Path]::GetFullPath($Pdf)
$word = $null
$document = $null

try {
    $word = New-Object -ComObject KWPS.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($docxPath, $false, $false)
    $document.Repaginate()

    $tocCount = $document.TablesOfContents.Count
    for ($i = 1; $i -le $tocCount; $i++) {
        [void]$document.TablesOfContents.Item($i).Update()
    }

    [void]$document.Fields.Update()
    Update-StoryFields -Document $document
    $document.Repaginate()

    for ($i = 1; $i -le $tocCount; $i++) {
        [void]$document.TablesOfContents.Item($i).UpdatePageNumbers()
    }
    Update-StoryFields -Document $document

    $pages = $document.ComputeStatistics(2)
    $words = $document.ComputeStatistics(0)
    $document.Save()
    $document.ExportAsFixedFormat($pdfPath, 17)

    [pscustomobject]@{
        Docx = $docxPath
        Pdf = $pdfPath
        Pages = $pages
        Words = $words
        TablesOfContents = $tocCount
        PdfBytes = (Get-Item -LiteralPath $pdfPath).Length
    } | ConvertTo-Json -Compress
}
finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($null -ne $word) { $word.Quit() }
    if ($null -ne $document) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($document) }
    if ($null -ne $word) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
