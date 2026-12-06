# AGEN FortuneFolly - pekerja otomatis di laptop Farhan.
# Tiap 45 detik cek GitHub. Kalau Claude menaruh tugas baru di jobs/antrian.json, agen menjalankannya
# (hanya tugas yang ada di daftar di bawah, bukan perintah bebas), lalu mengirim hasilnya balik ke GitHub.
$ErrorActionPreference = 'Continue'
Set-Location (Split-Path $PSScriptRoot -Parent)
$Host.UI.RawUI.WindowTitle = 'AGEN FortuneFolly - jangan ditutup'
# satu agen saja: kalau sudah ada jendela AGEN lain yang jalan, jendela ini berhenti (dua render bersamaan saling merusak)
$script:mutex = New-Object System.Threading.Mutex($false, 'Global\FortuneFollyAgen_FF3')
if (-not $script:mutex.WaitOne(0)) { Write-Host 'AGEN sudah jalan di jendela lain. Jendela ini ditutup saja.' -ForegroundColor Yellow; Start-Sleep 8; exit }
New-Item -ItemType Directory -Force out, qa | Out-Null
$doneFile = 'out\.agen_done'
$script:selfHash = (Get-FileHash $PSCommandPath).Hash
function Log($m) { $l = '[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss'), $m; Write-Host $l; Add-Content -Path 'out\agen.log' -Value $l }
function Kirim($msg, $files) {
  git add -- $files
  git -c user.name=Farhan -c user.email=farhan@users.noreply.github.com commit -q -m $msg
  git pull --rebase --quiet origin main
  git push --quiet
  if (-not $?) { Log 'Push gagal, coba lagi...'; git pull --rebase --quiet origin main; git push --quiet }
}
function Status($id, $job, $state) {
  [ordered]@{ id = $id; job = $job; status = $state; waktu = (Get-Date -Format s) } | ConvertTo-Json | Set-Content 'qa\agen_status.json' -Encoding UTF8
}
function Video {
  python tools\campur_suara.py; if (-not $?) { return $false }
  python kecilkan.py; return $?
}
Log 'Agen jalan. Biarkan jendela ini terbuka dan laptop tetap menyala (colok charger).'
Log 'Claude mengirim tugas lewat GitHub; hasil dikirim balik otomatis.'
while ($true) {
  git fetch -q origin main 2>$null
  $raw = git show origin/main:jobs/antrian.json 2>$null
  if ($raw) {
    $j = ($raw -join "`n") | ConvertFrom-Json
    $done = if (Test-Path $doneFile) { (Get-Content $doneFile -Raw).Trim() } else { '' }
    if ($j.id -and $done -ne $j.id) {
      Log "Tugas baru dari Claude: $($j.job)  ($($j.id))"
      git pull --rebase --quiet
      # agen.ps1 diperbarui Claude: buka ulang agen versi baru, lalu dia yang mengerjakan tugas ini
      if ((Get-FileHash $PSCommandPath).Hash -ne $script:selfHash) {
        Log 'Agen diperbarui, membuka ulang...'
        $script:mutex.ReleaseMutex()
        Start-Process powershell -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $PSCommandPath
        exit
      }
      Set-Content $doneFile $j.id
      Status $j.id $j.job 'jalan'; Kirim "agen: mulai $($j.job)" @('qa/agen_status.json')
      $ok = $false; $files = @()
      switch ($j.job) {
        'cek'     { python render_local.py sheet; $ok = $?; if ($ok) { Copy-Item out\cek_glitch.jpg qa\cek_glitch.jpg -Force; $files = @('qa/cek_glitch.jpg') } }
        'preview' { python render_local.py preview; if ($?) { $ok = Video }; if ($ok) { $files = @('qa/video_kecil.mp4') } }
        'full'    { python render_local.py full; if ($?) { $ok = Video }; if ($ok) { $files = @('qa/video_kecil.mp4') } }
        'shorts'  { python tools\shorts.py; $ok = $?; if ($ok) { $files = @('qa/shorts') } }
        'suara'   { $ok = Video; if ($ok) { $files = @('qa/video_kecil.mp4') } }
        'ff3_sheet'   { python videos\03_grape_bricks\blender\render_ff3.py sheet; $ok = $?; $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_sheet_*.jpg, qa\ff3_thumb*.jpg | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_clip'    { python videos\03_grape_bricks\blender\render_ff3.py clip $j.a $j.b; $ok = $?; $files = @('qa/ff3_log.txt', 'qa/ff3_clip.mp4') }
        'ff3_preview' { python videos\03_grape_bricks\blender\render_ff3.py preview; $ok = $?; $files = @('qa/ff3_log.txt', 'qa/ff3_preview.mp4') }
        'ff3_shorts_sheet' { python videos\03_grape_bricks\blender\render_ff3.py shorts_sheet; $ok = $?; $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_shorts_sheet_*.jpg | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_shorts'  { python videos\03_grape_bricks\blender\render_ff3.py shorts; $ok = $?; $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_short_*.mp4 | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_gates'   { python videos\03_grape_bricks\blender\render_ff3.py gates $j.r; $ok = $?; $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_gate_*.mp4 | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_gates_post' { python videos\03_grape_bricks\blender\render_ff3.py gates $j.r post; $ok = $?; $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_gate_*.mp4 | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_check'   {   # lembar storyboard + thumbnail, lalu klip uji kualitas (Claude membaca lembar dari folder qa selagi klip dirender)
          python videos\03_grape_bricks\blender\render_ff3.py sheet; $ok = $?
          if ($ok) { python videos\03_grape_bricks\blender\render_ff3.py gates $j.r; $ok = $? }
          $files = @('qa/ff3_log.txt') + (Get-ChildItem qa\ff3_sheet_*.jpg, qa\ff3_thumb*.jpg, qa\ff3_gate_*.mp4 | ForEach-Object { 'qa/' + $_.Name }) }
        'ff3_patch'   { python videos\03_grape_bricks\blender\render_ff3.py patch $j.r; $ok = $?; $files = @('qa/ff3_log.txt', 'qa/video_kecil.mp4') }
        'ff3_full'    { python videos\03_grape_bricks\blender\render_ff3.py full; $ok = $?; $files = @('qa/ff3_log.txt', 'qa/video_kecil.mp4') + (Get-ChildItem qa\ff3_thumb*.jpg | ForEach-Object { 'qa/' + $_.Name }) }
        'aset'    { python tools\ambil_aset.py *> qa\ambil_aset_out.txt; $ok = $?; $files = @('videos/03_grape_bricks/assets3d', 'qa/ambil_aset_log.txt', 'qa/ambil_aset_out.txt') }
        'uji_blender' {
          $bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
          & $bl -b --factory-startup -P videos\03_grape_bricks\blender\test_look.py -- 1920 *> qa\uji_blender_log.txt; $ok = $?
          foreach ($n in 'wide', 'brick', 'guy') { Copy-Item "videos\03_grape_bricks\blender\out\look_$n.png" "qa\uji_blender_$n.png" -Force -ErrorAction SilentlyContinue }
          $files = @('qa/uji_blender_log.txt', 'qa/uji_blender_wide.png', 'qa/uji_blender_brick.png', 'qa/uji_blender_guy.png') }
        default   { Log "Tugas tidak dikenal, dilewati: $($j.job)" }
      }
      $state = if ($ok) { 'selesai' } else { 'gagal' }
      Status $j.id $j.job $state
      Kirim "agen: $($j.job) $state" (@('qa/agen_status.json') + $files)
      Log "Tugas $($j.job): $state. Menunggu tugas berikutnya..."
    }
  }
  Start-Sleep -Seconds 45
}
