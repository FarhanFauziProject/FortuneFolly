"""Paket ZIP review V4 (untuk penilai luar).

  python review_zip3.py <folder_bahan> <keluar.zip>

folder_bahan berisi file hasil render yang sudah diambil dari laptop:
  video3_V4_1080p_review.mp4, before_after_*.mp4, ff3_sheet_*.jpg, ff3_thumb_*.jpg, ff3_thumbs_hp.jpg,
  ff3_short_*.mp4, ff3_gate_*.mp4 (opsional)
Dokumen (naskah, daftar shot, log koreksi, laporan QA, SRT, deskripsi) diambil langsung dari repo.
"""
import glob, os, shutil, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.join(HERE, '..')
NAME = 'FortuneFolly_Video3_V4_review'

LAYOUT = {
    '1_video': ['video3_V4_1080p_review.mp4'],
    '2_before_after': ['before_after_*.mp4'],
    '3_storyboard_and_shotlist': ['ff3_sheet_*.jpg'],
    '4_thumbnails': ['ff3_thumb_*.jpg', 'ff3_thumbs_hp.jpg'],
    '5_shorts': ['ff3_short_*.mp4'],
    '7_qa/quality_gate_clips': ['ff3_gate_*.mp4'],
}
DOCS = {
    '3_storyboard_and_shotlist': ['reports/shotlist_v4.csv', 'naskah.md'],
    '5_shorts': ['shorts/README.md'],
    '6_historical_accuracy': ['audit/historical_correction_log_v4.md', 'audit/historical_fact_check.md', 'riset.md'],
    '7_qa': ['reports/qa_report_v4.md'],
    '8_upload': ['upload/deskripsi.md', 'subtitles/video3_en.srt'],
}
RENAME = {'ff3_sheet_': 'storyboard_v4_page', 'ff3_thumb_': 'thumbnail_', 'ff3_thumbs_hp': 'thumbnails_phone_size_check',
          'ff3_short_': 'short_', 'ff3_gate_': 'quality_gate_clip_', 'naskah.md': 'script_v4.md', 'README.md': 'shorts_plan.md',
          'deskripsi.md': 'upload_description.md', 'riset.md': 'research_notes.md'}

def nice(fn):
    for a, b in RENAME.items():
        if fn.startswith(a) or fn == a: return fn.replace(a, b, 1)
    return fn

def main(src, out):
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), NAME)
    if os.path.isdir(tmp): shutil.rmtree(tmp)
    os.makedirs(tmp)
    n = 0
    for sub, pats in LAYOUT.items():
        for pat in pats:
            for f in sorted(glob.glob(os.path.join(src, pat))):
                os.makedirs(os.path.join(tmp, sub), exist_ok=True); shutil.copy(f, os.path.join(tmp, sub, nice(os.path.basename(f)))); n += 1
    for sub, files in DOCS.items():
        for f in files:
            p = os.path.join(PROJ, f)
            if os.path.exists(p):
                os.makedirs(os.path.join(tmp, sub), exist_ok=True); shutil.copy(p, os.path.join(tmp, sub, nice(os.path.basename(p)))); n += 1
    readme = os.path.join(src, '00_READ_FIRST.md')
    if os.path.exists(readme): shutil.copy(readme, os.path.join(tmp, '00_READ_FIRST.md')); n += 1
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(tmp):
            for f in sorted(files):
                p = os.path.join(root, f); z.write(p, os.path.relpath(p, os.path.dirname(tmp)))
    print(f'{out}: {n} file, {os.path.getsize(out) / 1e6:.1f} MB')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
