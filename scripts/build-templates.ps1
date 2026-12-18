<#
.SYNOPSIS
    Generates 4 clean, 100% pure-black (#000000) 4-slot Times New Roman OOXML .docx starter templates
    in templates/ (usable directly in Word or as Pandoc/Quarto --reference-doc templates).
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$repoRoot = Split-Path -Parent $PSScriptRoot
$tplDir = Join-Path $repoRoot "templates"
New-Item -ItemType Directory -Force -Path $tplDir | Out-Null

function New-CleanDocxTemplate {
    param(
        [string]$OutPath,
        [int]$PageW,
        [int]$PageH,
        [int]$Top,
        [int]$Right,
        [int]$Bottom,
        [int]$Left,
        [int]$BodyHalfPt,
        [int]$LineTwips,
        [int]$Cols = 1,
        [int]$ColSpace = 454,
        [string]$HeadingSample = "BAB I PENDAHULUAN",
        [string]$BodySample = "Paragraf isi standar Times New Roman hitam pekat (#000000) siap dipakai sebagai reference-doc Pandoc/Quarto atau template Microsoft Word."
    )

    $contentTypes = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
</Types>
'@

    $rootRels = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
'@

    $docRels = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>
'@

    $settingsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:updateFields w:val="true"/>
</w:settings>
'@

    $h1HalfPt = $BodyHalfPt + 4
    $stylesXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
        <w:color w:val="000000"/>
        <w:sz w:val="$BodyHalfPt"/>
        <w:szCs w:val="$BodyHalfPt"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:before="0" w:after="0" w:line="$LineTwips" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr>
      <w:widowControl/>
      <w:spacing w:before="0" w:after="0" w:line="$LineTwips" w:lineRule="auto"/>
      <w:jc w:val="both"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
      <w:color w:val="000000"/>
      <w:sz w:val="$BodyHalfPt"/>
      <w:szCs w:val="$BodyHalfPt"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:pPr>
      <w:keepNext/>
      <w:keepLines/>
      <w:spacing w:before="0" w:after="240" w:line="240" w:lineRule="auto"/>
      <w:jc w:val="center"/>
      <w:outlineLvl w:val="0"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
      <w:b/>
      <w:color w:val="000000"/>
      <w:sz w:val="$h1HalfPt"/>
      <w:szCs w:val="$h1HalfPt"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:pPr>
      <w:keepNext/>
      <w:spacing w:before="120" w:after="60" w:line="$LineTwips" w:lineRule="auto"/>
      <w:jc w:val="left"/>
      <w:outlineLvl w:val="1"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
      <w:b/>
      <w:color w:val="000000"/>
      <w:sz w:val="$BodyHalfPt"/>
      <w:szCs w:val="$BodyHalfPt"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:pPr>
      <w:keepNext/>
      <w:spacing w:before="60" w:after="0" w:line="$LineTwips" w:lineRule="auto"/>
      <w:jc w:val="left"/>
      <w:outlineLvl w:val="2"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
      <w:b/>
      <w:color w:val="000000"/>
      <w:sz w:val="$BodyHalfPt"/>
      <w:szCs w:val="$BodyHalfPt"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Caption">
    <w:name w:val="caption"/>
    <w:basedOn w:val="Normal"/>
    <w:pPr>
      <w:keepNext/>
      <w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>
      <w:jc w:val="left"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
      <w:color w:val="000000"/>
      <w:sz w:val="20"/>
      <w:szCs w:val="20"/>
    </w:rPr>
  </w:style>
</w:styles>
"@

    $colsAttr = if ($Cols -gt 1) { "w:num=`"$Cols`" w:space=`"$ColSpace`"" } else { "w:num=`"1`"" }
    $docXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p>
      <w:pPr><w:pStyle w:val="Heading1"/></w:pPr>
      <w:r><w:t>$HeadingSample</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:pStyle w:val="Normal"/><w:ind w:firstLine="709"/></w:pPr>
      <w:r><w:t>$BodySample</w:t></w:r>
    </w:p>
    <w:sectPr>
      <w:pgSz w:w="$PageW" w:h="$PageH"/>
      <w:pgMar w:top="$Top" w:right="$Right" w:bottom="$Bottom" w:left="$Left" w:header="708" w:footer="708" w:gutter="0"/>
      <w:cols $colsAttr/>
    </w:sectPr>
  </w:body>
</w:document>
"@

    if (Test-Path $OutPath) { Remove-Item $OutPath -Force }
    $zip = [System.IO.Compression.ZipFile]::Open($OutPath, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        $entries = @{
            "[Content_Types].xml"          = $contentTypes
            "_rels/.rels"                  = $rootRels
            "word/_rels/document.xml.rels" = $docRels
            "word/settings.xml"            = $settingsXml
            "word/styles.xml"              = $stylesXml
            "word/document.xml"            = $docXml
        }
        foreach ($kv in $entries.GetEnumerator()) {
            $entry = $zip.CreateEntry($kv.Key, [System.IO.Compression.CompressionLevel]::Optimal)
            $sw = New-Object System.IO.StreamWriter($entry.Open(), (New-Object System.Text.UTF8Encoding($false)))
            $sw.Write($kv.Value)
            $sw.Dispose()
        }
    }
    finally {
        $zip.Dispose()
    }
    Write-Host "Built starter template: $OutPath"
}

# 1 cm = 566.93 twips; A4 = 11906 x 16838 twips; UNESCO B5 (15.5 x 23 cm) = 8787 x 13039 twips
New-CleanDocxTemplate -OutPath (Join-Path $tplDir "skripsi-indonesia-4433.docx") `
    -PageW 11906 -PageH 16838 -Top 2268 -Right 1701 -Bottom 1701 -Left 2268 -BodyHalfPt 24 -LineTwips 480 `
    -HeadingSample "BAB I PENDAHULUAN"

New-CleanDocxTemplate -OutPath (Join-Path $tplDir "pkm-belmawa-4333.docx") `
    -PageW 11906 -PageH 16838 -Top 1701 -Right 1701 -Bottom 1701 -Left 2268 -BodyHalfPt 24 -LineTwips 276 `
    -HeadingSample "BAB 1. PENDAHULUAN"

New-CleanDocxTemplate -OutPath (Join-Path $tplDir "buku-unesco-b5.docx") `
    -PageW 8787 -PageH 13039 -Top 1417 -Right 1134 -Bottom 1417 -Left 1417 -BodyHalfPt 22 -LineTwips 276 `
    -HeadingSample "BAB 1 — KERANGKA KONSEPTUAL"

New-CleanDocxTemplate -OutPath (Join-Path $tplDir "jurnal-2kolom-ojs.docx") `
    -PageW 11906 -PageH 16838 -Top 1417 -Right 1134 -Bottom 1134 -Left 1134 -BodyHalfPt 20 -LineTwips 276 -Cols 2 -ColSpace 454 `
    -HeadingSample "1. PENDAHULUAN"
