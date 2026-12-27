param(
  [Parameter(Mandatory = $true)]
  [string]$Bvid,

  [int]$Page = 1,

  [switch]$ListEpisodes,

  [int]$StartEp = 1,

  [int]$EndEp = 30,

  [int]$BucketMinutes = 5
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
$headers = @{
  'User-Agent' = $ua
  'Referer'    = 'https://www.bilibili.com/'
}
if ($env:BILI_SESSDATA) {
  $headers['Cookie'] = "SESSDATA=$($env:BILI_SESSDATA)"
}

# Extract clean BV ID if full URL was passed
if ($Bvid -match '(BV[0-9A-Za-z]{10})') {
  $cleanBv = $Matches[1]
  if ($Page -eq 1 -and $Bvid -match '[?&]p=(\d+)') {
    $Page = [int]$Matches[1]
  }
  $Bvid = $cleanBv
}

$resp = Invoke-RestMethod -Uri "https://api.bilibili.com/x/web-interface/view?bvid=$Bvid" -Headers $headers -TimeoutSec 15
if ($resp.code -ne 0) {
  Write-Error "Bilibili API error ($($resp.code)): $($resp.message)"
  exit 1
}
$v = $resp.data

if ($ListEpisodes) {
  if ($v.ugc_season -and $v.ugc_season.sections) {
    Write-Host "=== UGC Season: $($v.ugc_season.title) ==="
    $idx = 0
    foreach ($sec in $v.ugc_season.sections) {
      Write-Host "-- Section: $($sec.title) --"
      foreach ($ep in $sec.episodes) {
        $idx++
        if ($idx -ge $StartEp -and $idx -le $EndEp) {
          $m = [math]::Round($ep.arc.duration / 60.0, 1)
          Write-Host ("  #{0:D2} | {1}m | {2} | https://www.bilibili.com/video/{3}/" -f $idx, $m, $ep.title, $ep.bvid)
        }
      }
    }
  } elseif ($v.pages -and $v.pages.Count -gt 1) {
    Write-Host "=== Multi-Part Video: $($v.title) (Total $($v.pages.Count) parts) ==="
    foreach ($p in $v.pages) {
      if ($p.page -ge $StartEp -and $p.page -le $EndEp) {
        $m = [math]::Round($p.duration / 60.0, 1)
        Write-Host ("  P{0} | {1}m | {2} | https://www.bilibili.com/video/{3}/?p={0}" -f $p.page, $m, $p.part, $v.bvid)
      }
    }
  } else {
    $m = [math]::Round($v.duration / 60.0, 1)
    Write-Host "Single Video: $($v.title) (${m}m) | https://www.bilibili.com/video/$($v.bvid)/"
  }
  exit 0
}

# Resolve target page / cid
$targetCid = $v.cid
$partTitle = $v.title
$durSec = $v.duration
if ($v.pages -and $v.pages.Count -ge $Page) {
  $pObj = $v.pages | Where-Object { $_.page -eq $Page } | Select-Object -First 1
  if ($pObj) {
    $targetCid = $pObj.cid
    $durSec = $pObj.duration
    if ($v.pages.Count -gt 1) {
      $partTitle = "P$Page - $($pObj.part) (in: $($v.title))"
    }
  }
}

$durMin = [math]::Round($durSec / 60.0, 1)
Write-Host "============================================================"
Write-Host "Title    : $partTitle"
Write-Host "BVID/CID : $Bvid (Page $Page, cid=$targetCid, aid=$($v.aid))"
Write-Host "Duration : ${durMin} min (1.25x = $([math]::Round($durMin/1.25, 1))m | 1.4x = $([math]::Round($durMin/1.4, 1))m)"
if ($v.desc) {
  $cleanDesc = ($v.desc -replace '\r?\n', ' ').Trim()
  if ($cleanDesc.Length -gt 240) { $cleanDesc = $cleanDesc.Substring(0, 240) + '...' }
  Write-Host "Desc     : $cleanDesc"
}
Write-Host "============================================================"

# 1. Chapters (view_points) & Subtitles via player/v2
try {
  $p2 = (Invoke-RestMethod -Uri "https://api.bilibili.com/x/player/v2?bvid=$Bvid&cid=$targetCid" -Headers $headers -TimeoutSec 12).data
  if ($p2.view_points -and $p2.view_points.Count -gt 0) {
    Write-Host "`n[Chapters / ViewPoints]"
    foreach ($vp in $p2.view_points) {
      $fMin = "{0:D2}:{1:D2}" -f [int][math]::Floor($vp.from / 60), [int]($vp.from % 60)
      $tMin = "{0:D2}:{1:D2}" -f [int][math]::Floor($vp.to / 60), [int]($vp.to % 60)
      Write-Host "  [$fMin - $tMin] $($vp.content)"
    }
  }
  if ($p2.subtitle -and $p2.subtitle.subtitles -and $p2.subtitle.subtitles.Count -gt 0) {
    Write-Host "`n[Subtitle Tracks Found: $($p2.subtitle.subtitles.Count)]"
    foreach ($sub in $p2.subtitle.subtitles) {
      $subUrl = $sub.subtitle_url
      if ($subUrl -match '^//') { $subUrl = "https:$subUrl" }
      Write-Host "  - $($sub.lan_doc) ($($sub.lan)): $subUrl"
      $subJson = Invoke-RestMethod -Uri $subUrl -Headers $headers -TimeoutSec 12
      if ($subJson.body) {
        $preview = ($subJson.body | Select-Object -First 25 | ForEach-Object {
          $ts = "{0:D2}:{1:D2}" -f [int][math]::Floor($_.from / 60), [int]($_.from % 60)
          "[$ts] $($_.content)"
        }) -join "`n    "
        Write-Host "    $preview"
      }
    }
  }
} catch {}

# 2. Hot / Study-Note Comments
try {
  $rep = (Invoke-RestMethod -Uri "https://api.bilibili.com/x/v2/reply?type=1&oid=$($v.aid)&sort=2&ps=8" -Headers $headers -TimeoutSec 12).data
  Write-Host "`n[Top Hot Comments & Study Notes]"
  if ($rep.upper -and $rep.upper.top -and $rep.upper.top.content.message) {
    $topMsg = ($rep.upper.top.content.message -replace '\r?\n', ' | ').Trim()
    if ($topMsg.Length -gt 220) { $topMsg = $topMsg.Substring(0, 220) + '...' }
    Write-Host "  [UP Pinned]: $topMsg"
  }
  foreach ($r in ($rep.replies | Select-Object -First 5)) {
    $msg = ($r.content.message -replace '\r?\n', ' ').Trim()
    if ($msg.Length -gt 180) { $msg = $msg.Substring(0, 180) + '...' }
    Write-Host "  [$($r.like) likes]: $msg"
  }
} catch {}

# 3. Knowledge-Filtered Danmaku Timeline
try {
  $req = [System.Net.HttpWebRequest]::Create("https://comment.bilibili.com/$targetCid.xml")
  $req.AutomaticDecompression = [System.Net.DecompressionMethods]::Deflate -bor [System.Net.DecompressionMethods]::GZip
  $req.UserAgent = $ua
  $res = $req.GetResponse()
  $sr = New-Object System.IO.StreamReader($res.GetResponseStream(), [System.Text.Encoding]::UTF8)
  $xml = $sr.ReadToEnd()
  $sr.Close(); $res.Close()

  $noiseRegex = '^(1+|2+|3+|6+|7+|c+|y+|打卡|已打卡|再来亿遍|开始打卡|完结撒花|谢谢|学长|老师好|前排|弹幕|哈哈|doge|妙啊|来了|留名|二刷|一刷)[\s!！。.~～\(\)（）\*]*$|^[─—\-_=\.\s⚆◕]+$|关注.*喵|咨询课程|收视长虹'

  $dms = [regex]::Matches($xml, '<d p="([\d\.]+),[^"]*">([^<]+)</d>') | ForEach-Object {
    [PSCustomObject]@{
      sec = [double]$_.Groups[1].Value
      txt = ($_.Groups[2].Value -replace '&#34;','"' -replace '&amp;','&').Trim()
    }
  } | Where-Object {
    $_.txt.Length -ge 4 -and $_.txt.Length -le 48 -and ($_.txt -notmatch $noiseRegex)
  }

  Write-Host "`n[Knowledge-Filtered Danmaku Timeline (${BucketMinutes}m buckets, filtered $($dms.Count) valid notes)]"
  $maxMin = [int][math]::Ceiling($durSec / 60.0)
  for ($m = 0; $m -lt $maxMin; $m += $BucketMinutes) {
    $endM = [math]::Min($maxMin, $m + $BucketMinutes)
    $slice = $dms | Where-Object { $_.sec -ge ($m * 60) -and $_.sec -lt ($endM * 60) } |
      Group-Object txt | Sort-Object Count -Descending | Select-Object -First 5 |
      ForEach-Object { if ($_.Count -gt 1) { "$($_.Name)(x$($_.Count))" } else { $_.Name } }
    if ($slice) {
      Write-Host ("  [{0:D2}m-{1:D2}m] {2}" -f $m, $endM, ($slice -join ' | '))
    }
  }
} catch {
  Write-Host "Danmaku parse skipped: $($_.Exception.Message)"
}
