"""Daftar shot video 3. Tiap shot mulai di kata `at` (dicari berurutan di vo_timeline.json), atau 'D:<id dialog>'.

S(at, set, eye, tgt, lens, mv, act, ov, dof)
  eye/tgt  : koordinat LOKAL set (lihat sets/world.py & sets/cast.py)
  mv       : gerak kamera 'push' | 'pull' | 'left' | 'right' | 'up' | 'down' | 'still' | 'orbit'
  act      : aksi, mis. ('talk', 'customer'), ('look', 'customer', 'salesman'), ('arm', 'agent', 'R', 70),
             ('show', 'KIT_butter'), ('door', 'RAID_door', 95), ('grow', 'OFF_stack'), ('swap', 'OFF_door_text')
  ov       : overlay 2D: ('cap', 'TEKS') label kuning, ('big', 'TEKS') angka besar, ('stamp', 'stamp_no.png')
  dof      : jarak fokus (m) untuk close-up, None = tanpa blur
"""
TOP = 0.772

def S(at, st, eye, tgt, lens=35, mv='push', act=(), ov=(), dof=None):
    return dict(at=at, set=st, eye=eye, tgt=tgt, lens=lens, mv=mv, act=list(act), ov=list(ov), dof=dof)

# ---- preset kamera
def brick(dx=0.0, dz=0.0, lens=55, mv='push'):            # close-up bata utama di meja dapur
    return dict(eye=(0.02 + dx, -0.2, 0.86 + dz), tgt=(0.05, 0.2, 0.808), lens=lens, mv=mv, dof=0.36)

def desk(k, lens=40, mv='push', h=0.55):                   # dokumen di meja insert, dilihat dari atas-depan
    pos = {'law': (-1.0, -0.55), 'check': (-0.34, -0.55), 'news_capone': (0.32, -0.55), 'news_vineglo': (0.98, -0.55),
           'news_ruling': (-1.0, 0.0), 'news_repeal': (-0.34, 0.0), 'telegram': (0.32, 0.0), 'graph': (0.98, 0.0),
           'map_chicago': (-1.0, 0.55), 'map_us': (-0.34, 0.55), 'ad': (0.32, 0.55), 'law25': (0.98, 0.0)}[k]
    x, y = pos
    return dict(eye=(x, y - 0.22, 0.79 + h), tgt=(x, y + 0.02, 0.79), lens=lens, mv=mv)

def cal(i, mv='push'):                                     # kalender berdiri: 0 nov1930 1 aug1931 2 dec1933 3 nov1927
    x = -1.2 + i * 0.8
    return dict(eye=(x, 0.55, 1.12), tgt=(x, 1.3, 1.1), lens=50, mv=mv)

def face(name, d=1.0, side=0.15, lens=50, mv='push', dz=0.0):   # close-up wajah: kamera di depan arah hadap karakter
    return dict(eye=(0, 0, 0), tgt=(0, 0, 0), lens=lens, mv=mv, dof=d, face=(name, d, side, dz))

def P(at, st, preset, act=(), ov=()):
    r = S(at, st, preset['eye'], preset['tgt'], preset['lens'], preset['mv'], act, ov, preset.get('dof'))
    if preset.get('face'): r['face'] = preset['face']
    return r

# naskah v4 (revisi audit luar 79/100): langkah terlarang diperagakan pelanggan, krisis harga didramatisasi, match cut kantor,
# progres gudang bawah tanah, suspense Capone (malam, sorot lampu), bukti niat dihubungkan di sidang, transisi Heatball.
# Gerak kamera: push hanya untuk reveal/punchline/tegang; dialog & reaksi diam. Label kuning hanya nama, tempat+tahun, perusahaan.
# Momen akting (sprites/sprite_main.js): present, wink, glance, react, facepalm, clap, nervous, slump, nod, headshake, expr.
SHOTS = [
    # ================= HOOK
    P('D:d01_salesman', 'KIT', brick(0.0, 0.0, 60, 'push'), ov=[('stamp', 'stamp_warning.png')]),
    S('D:d01_salesman@1.45', 'KIT', (-0.35, -0.95, 1.5), (-0.85, 0.75, 1.3), 38, 'still', act=[('present', 'salesman'), ('talk', 'salesman'), ('leanin', 'salesman'), ('shifty', 'salesman')]),
    P('D:d02_customer', 'KIT', face('customer', d=1.2, side=-0.2, mv='still'), act=[('talk', 'customer'), ('expr', 'customer', 'deadpan'), ('glance', 'customer'), ('slowblink', 'customer', 0.0)]),
    S('D:d02_customer@1.2', 'KIT', (-0.41, -0.72, 1.52), (-0.85, 0.75, 1.42), 45, 'still', act=[('wink', 'salesman', 0.12), ('present', 'salesman'), ('glance', 'salesman')], dof=1.5),
    S('D:d02_customer@1.8', 'KIT', (-0.06, -0.7, 0.98), (-0.1, 0.0, 0.93), 55, 'still', act=[('show', 'KIT_glass'), ('show', 'KIT_pour'), ('fill', 'KIT_glass', 0.0, 0.8)], dof=0.3),
    S('This was a real product', 'KIT', (-0.2, -1.2, 1.55), (-0.35, 0.9, 1.4), 32, 'pull', act=[('present', 'salesman'), ('toast', 'customer'), ('nod', 'customer')]),
    S('sold in America while', 'CAP', (0, -45, 4), (0, 60, 16), 30, 'right', ov=[('cap', 'WINE: ILLEGAL · 1920–1933')]),
    S('A block of pressed grapes', 'KIT', (0.3, -0.15, 0.95), (0.05, 0.2, 0.81), 45, 'orbit', dof=0.45),
    P('with a warning on the box', 'KIT', brick(-0.12, 0.02, 65, 'still'), ov=[('stamp', 'stamp_warning.png')]),
    # langkah terlarang: pelanggan melakukan persis yang dilarang label (bukan slide berstempel)
    S("Don't dissolve", 'KIT', (0.25, -0.6, 1.15), (0.05, 0.85, 1.05), 28, 'still',
      act=[('show', 'KIT_crock'), ('hideo', 'hero_brick'), ('drop', 'KIT_dropbrick', 0.3, 0.1, 0.3), ('hidek', 'KIT_crock_water', 0.45), ('showk', 'KIT_crock_juice', 0.45), ('innocent', 'customer')], dof=1.0),
    S("Don't add sugar", 'KIT', (-0.42, 0.05, 1.1), (0.0, 0.58, 0.86), 35, 'still',
      act=[('show', 'KIT_crock'), ('hideo', 'hero_brick'), ('show', 'KIT_spoon'), ('tilt', 'KIT_spoon', 0, 110, 0.15, 0.55), ('hidek', 'KIT_spoon_sugar', 0.5)], dof=0.75),
    S("Don't shake it", 'KIT', (0.0, -0.4, 1.35), (0.15, 1.0, 1.22), 28, 'still', act=[('show', 'KIT_crock'), ('hideo', 'hero_brick'), ('hideo', 'KIT_jug'), ('shakejug', 'customer')]),
    S("And don't pour it off", 'KIT', (1.2, 0.9, 1.62), (1.95, 1.97, 1.72), 40, 'still', act=[('flip', ['KIT_cal_w1', 'KIT_cal_w2', 'KIT_cal'])]),
    S("because then you'd have wine", 'KIT', (-0.02, -0.58, 0.92), (-0.02, 0.0, 0.89), 42, 'still',
      act=[('show', 'KIT_glass'), ('show', 'KIT_glass2'), ('show', 'KIT_pour'), ('fill', 'KIT_glass', 0.1, 0.75)], dof=0.58),
    S('Within a few years', 'STR', (-2, -10, 2.2), (8, 8, 15), 26, 'up'),
    S('And the United States government', 'CAP', (0, -30, 3), (0, 60, 18), 35, 'push'),
    S('had lent the industry', 'FRM', (0.1, -0.35, 1.3), (0.1, 0.05, 0.82), 40, 'still', act=[('slidefrom', 'FRM_check', (0, 0.45, 0), 0.05, 0.4)], ov=[('big', '$1,300,000'), ('tag', 'ILLUSTRATION')]),
    S('Everyone knew what customers', 'KIT', (-0.3, -0.5, 1.45), (0.15, 0.9, 1.3), 35, 'still', act=[('toast', 'customer'), ('smile', 'customer'), ('wink', 'customer', 0.7)]),
    S('Proving it in court', 'CRT', (0, -3.6, 1.6), (0, 2.6, 1.6), 28, 'push', act=[('hide', 'judge')], ov=[('big', '?')]),
    # ================= THE LOOPHOLE
    S('In 1920, America banned', 'KIT', (-0.08, -0.3, 0.88), (-0.1, 0.0, 0.88), 55, 'still', act=[('show', 'KIT_glass')], ov=[('stamp', 'stamp_no.png')], dof=0.3),
    P('But the law had a soft spot', 'DESK', desk('law', 35, 'push', 0.7), ov=[('tag', 'NATIONAL PROHIBITION ACT · 1919')]),
    S('Families could still make', 'KIT', (-1.6, -2.4, 1.55), (0.1, 0.6, 1.0), 28, 'right', act=[('smile', 'customer'), ('show', 'KIT_crock')]),
    P('non-intoxicating', 'DESK', desk('law', 60, 'still', 0.45), ov=[('tag', 'NATIONAL PROHIBITION ACT · SECTION 29')]),
    S('at home, for their own use', 'CEL', (1.9, -1.4, 1.7), (0.4, 1.2, 1.1), 30, 'right', act=[('hide', 'serviceman'), ('hide', 'homeowner')]),
    P('And unless liquor was being sold', 'DESK', desk('law25', 38, 'still', 0.62), ov=[('tag', 'NATIONAL PROHIBITION ACT · SECTION 25')]),
    P("agents couldn't even get", 'DESK', desk('law25', 70, 'still', 0.42), ov=[('tag', 'NATIONAL PROHIBITION ACT · SECTION 25')]),
    S('So a California company', 'VIN', (0, -14, 2.4), (0, 10, 1.2), 28, 'right', ov=[('cap', 'VINO SANO · CALIFORNIA')]),
    S('pressed grapes into solid', 'KIT', (0.3, -0.15, 0.95), (0.05, 0.2, 0.81), 45, 'orbit', dof=0.45),
    S('The size of a pound', 'KIT', (0.15, -0.25, 0.9), (0.15, 0.2, 0.81), 45, 'still', act=[('show', 'KIT_butter')], dof=0.45),
    S('Two dollars each', 'KIT', (0.05, -0.12, 0.92), (0.06, 0.12, 0.79), 50, 'still', act=[('show', 'KIT_price2')], dof=0.28),
    S('The flavors were printed', 'KIT', (-0.2, -0.65, 0.95), (-0.21, -0.05, 0.81), 45, 'right', act=[('flav',)], dof=0.6),
    S('Port.', 'KIT', (-0.45, -0.3, 0.84), (-0.45, -0.05, 0.81), 60, 'still', act=[('flav',)], dof=0.25),
    S('Sherry.', 'KIT', (-0.29, -0.3, 0.84), (-0.29, -0.05, 0.81), 60, 'still', act=[('flav',)], dof=0.25),
    S('Burgundy.', 'KIT', (-0.13, -0.3, 0.84), (-0.13, -0.05, 0.81), 60, 'still', act=[('flav',)], dof=0.25),
    S('Muscatel.', 'KIT', (0.03, -0.3, 0.84), (0.03, -0.05, 0.81), 60, 'still', act=[('flav',)], dof=0.25),
    S('In 1927, federal inspectors', 'WARE', (0.2, -3.4, 1.7), (0.0, 1.0, 1.8), 26, 'up', act=[('expr', 'inspector', 'stern')], ov=[('cap', 'NEW YORK · 1927')]),
    S('seized more than a thousand', 'WARE', (0.2, -1.0, 1.6), (0.2, -0.05, 1.6), 40, 'push'),
    P('Not for making wine', 'WARE', face('inspector', side=0.3, mv='still'), act=[('headshake', 'inspector')]),
    S('for the label', 'KIT', (0.05, 0.0, 1.05), (0.05, 0.2, 0.85), 50, 'push', dof=0.3),
    S('It promised vitamins', 'KIT', (0.15, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'left', ov=[('cap', 'VITAMINS A, B & E')], dof=0.25),
    S('It promised to fight', 'KIT', (-0.05, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'right', dof=0.25),
    P('D:d03_inspector', 'WARE', face('inspector', side=0.35, mv='still'), act=[('talk', 'inspector'), ('expr', 'inspector', 'doubt'), ('look', 'inspector', 0.015, 0)]),
    P('D:d04_clerk', 'WARE', face('clerk', side=-0.3, mv='still'), act=[('talk', 'clerk'), ('shrug', 'clerk')]),
    P('So Vino Sano fixed the label', 'KIT', brick(-0.04, 0.02, 50, 'pull')),
    S('and kept selling bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'left', act=[('hide', 'agent'), ('hide', 'partner'), ('smile', 'manager'), ('smile', 'sales1')]),
    # ================= THE BIG MONEY (krisis didramatisasi: peti menumpuk, anggur dibuang, tujuh koperasi menyatu)
    S('And a different, much bigger', 'VIN', (9, -6, 1.8), (6, -1.2, 1.4), 35, 'left', act=[('look', 'grower2', -0.01, 0)]),
    S('California had planted too many', 'VIN', (3.0, -5.6, 1.25), (5.6, -2.1, 1.05), 30, 'still', act=[('react', 'grower', 'worried', 0.25), ('headshake', 'grower')]),
    S('and prices were collapsing', 'VIN', (5.3, -7.0, 1.9), (4.65, -3.5, 0.7), 28, 'still', act=[('show', 'VIN_spill'), ('slump', 'grower'), ('expr', 'grower', 'sad')]),
    S('So in 1929, seven grape', 'VIN', (5.9, -9.4, 3.0), (5.9, -4.4, 0.4), 32, 'still',
      act=[('show', f'VIN_coop{k}') for k in range(7)] + [('slidefrom', f'VIN_coop{k}', d, 0.05, 0.7) for k, d in enumerate(
          [(-2.6, -0.6, 0), (-1.2, 1.2, 0), (1.3, 1.0, 0), (2.7, -0.5, 0), (-2.2, 1.6, 0), (0.2, -1.8, 0), (2.4, 1.5, 0)])],
      ov=[('big', '7 CO-OPS', 0.2)]),
    S('merged into one giant', 'VIN', (-18, 16, 3.0), (-18, 27, 3.4), 30, 'push', act=[('showk', 'VIN_fisign', 0.0)]),
    S('Then the federal government stepped in', 'FRM', (0.42, 1.45, 1.5), (0.5, -0.55, 1.2), 35, 'still', act=[('hatinhand', 'grower_frm')], ov=[('cap', 'FEDERAL FARM BOARD')]),
    P("President Hoover's new Farm Board", 'FRM', face('board2', side=0.25, mv='still'), act=[('hide', 'grower_frm'), ('arm', 'board2', 'R', 60), ('smile', 'board2'), ('nod', 'board2')]),
    S('one point three million', 'FRM', (0.1, -0.3, 1.2), (0.1, 0.05, 0.82), 45, 'still', act=[('slidefrom', 'FRM_check', (0, 0.45, 0), 0.05, 0.45)], ov=[('big', '$1,300,000'), ('tag', 'ILLUSTRATION')]),
    P('But their smartest move', 'VIN', face('grower', side=0.4, mv='still'), act=[('expr', 'grower', 'scheme'), ('nod', 'grower')]),
    S('It was the lawyer', 'OFF', (-1.3, 0.6, 1.62), (-2.48, 0.6, 1.6), 45, 'push'),
    S('For eight years, Mabel', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'still', act=[('expr', 'willebrandt', 'determined')], ov=[('cap', 'MABEL WALKER WILLEBRANDT')]),
    S("had led the government's Prohibition", 'OFF', (-0.45, -0.85, 1.05), (0.4, 0.55, 1.25), 30, 'up', act=[('grow', 'OFF_stack')], ov=[('cap', 'PROHIBITION PROSECUTOR · 1921–1929')]),
    S('She argued them all the way', 'CAP', (0, -30, 3), (0, 60, 18), 35, 'up', ov=[('cap', 'U.S. SUPREME COURT')]),
    P('The highest-ranking woman', 'OFF', face('willebrandt', side=-0.25, d=1.1, mv='still'), act=[('expr', 'willebrandt', 'determined')]),
    # MATCH CUT: kamera & pose sama persis, isi kantor berganti (DOJ -> Fruit Industries) tepat di potongan
    S('In 1929 she resigned', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'still', act=[('expr', 'willebrandt', 'determined')]),
    S('and went to work for the grape', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'still',
      act=[('swapgroup', ['OFF_plate_doj', 'OFF_plaque_doj', 'OFF_stack', 'OFF_flag'], ['OFF_plate_fi', 'OFF_poster_fi', 'OFF_keg_fi']), ('swap', 'OFF_door_text'), ('expr', 'willebrandt', 'smug')]),
    S('D:d05_neighbor', 'STR', (-3.0, 0.6, 1.65), (-4.3, 3.3, 1.5), 35, 'still', act=[('talk', 'neighbor'), ('react', 'neighbor', 'shock', 0.15)]),
    S('D:d06_friend', 'STR', (-5.2, 1.0, 1.6), (-4.0, 3.2, 1.5), 40, 'still', act=[('talk', 'friend'), ('expr', 'friend', 'deadpan')]),
    # ================= LEGAL IN YOUR HOME (gudang bawah tanah berubah: rak kosong -> setengah -> penuh; pemilik curiga -> penasaran -> senang)
    S('Their product was Vine-Glo', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'push', act=[('hide', 'serviceman'), ('hide', 'homeowner')], ov=[('cap', 'VINE-GLO · BY FRUIT INDUSTRIES')], dof=0.85),
    S('Not a brick', 'CEL', (-0.35, 0.6, 0.75), (-0.4, 1.6, 0.55), 40, 'pull', act=[('hide', 'serviceman'), ('hide', 'homeowner')], dof=1.0),
    S('You ordered it', 'STR', (1.8, 1.2, 1.6), (0.9, 4.4, 1.4), 40, 'still', act=[('walk', 'cust_str', (0.9, 3.6), (0.4, 5.0))]),
    S('a man carried the keg', 'CEL', (1.7, 0.4, 1.7), (-1.0, 0.2, 1.2), 30, 'left', act=[('hide_obj', 'CEL_stair_side'), ('walk', 'serviceman', (-1.8, -0.4), (-0.6, 0.9)), ('carry', 'serviceman'), ('place', 'homeowner', (0.0, -0.2), 2.4), ('arm', 'homeowner', 'R', 70)]),
    S('Then he kept coming back', 'CEL', (1.9, -1.3, 1.6), (0.0, 1.2, 1.1), 30, 'still', act=[('walk', 'serviceman', (-1.8, -0.4), (0.3, 0.9)), ('tex', 'CEL_calendar', 'cal_day1.png'), ('place', 'homeowner', (-1.1, 1.3), 0.6), ('crossarms', 'homeowner')]),
    S('To check on it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'still', act=[('bend', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day1.png'), ('crossarms', 'homeowner')]),
    S('To filter it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'still', act=[('filter', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day2.png'), ('showk', 'CEL_shelfbottles_a', 0.0), ('sniff', 'homeowner')]),
    S('To bottle it', 'CEL', (-0.6, -0.6, 1.35), (0.7, 1.3, 1.05), 35, 'still', act=[('bottle', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day3.png'), ('showk', 'CEL_shelfbottles_b', 0.0), ('smile', 'homeowner')]),
    S('After about sixty days', 'CEL', (0.25, 1.15, 1.5), (0.45, 2.23, 1.5), 30, 'push', act=[('tex', 'CEL_calendar', 'cal_day3.png')]),
    S('it was roughly fifteen percent', 'CEL', (-0.2, -0.6, 1.45), (-0.8, 0.7, 1.3), 35, 'still', act=[('toast', 'homeowner'), ('smile', 'homeowner'), ('hide', 'serviceman')], ov=[('big', '≈15%', 0.22)]),
    P("They weren't selling grape juice", 'CEL', face('serviceman', side=0.3, d=1.3, mv='still'), act=[('expr', 'serviceman', 'smug'), ('wink', 'serviceman', 0.9)]),
    S('They were selling what everyone', 'CEL', (0.0, -1.4, 1.5), (-0.1, 0.85, 1.3), 30, 'still', act=[('toast', 'homeowner'), ('toast', 'serviceman'), ('smile', 'serviceman')]),
    S('In November 1930 they launched', 'STR', (-6, -12, 2.0), (0, 6, 3), 28, 'push', ov=[('cap', 'MILWAUKEE · NOVEMBER 1930')]),
    S('and they did not whisper', 'STR', (4, -3, 1.6), (9, 8, 16), 24, 'up'),
    S('Billboards.', 'STR', (9, -2, 9), (9, 8, 16.5), 35, 'push', ov=[('tag', 'AD RECONSTRUCTED FROM 1930 REPORTS')]),
    P('Full-page ads', 'DESK', desk('ad', 40, 'still', 0.62), ov=[('tag', 'AD RECONSTRUCTED FROM 1930 REPORTS')]),
    S('Two glowing glasses', 'STR', (6.5, 1.5, 15.5), (6.5, 8, 16.6), 40, 'still', ov=[('tag', 'AD RECONSTRUCTED FROM 1930 REPORTS')]),
    S('And in huge black letters', 'STR', (11, 1.5, 16.8), (11.2, 8, 17.3), 40, 'right', ov=[('tag', 'AD RECONSTRUCTED FROM 1930 REPORTS')]),
    S('A five-gallon keg', 'STR', (1.4, 3.6, 0.85), (1.3, 4.95, 0.5), 45, 'push', act=[('hide', 'druggist'), ('hide', 'cust_str')], dof=1.2),
    S('Order it at your local', 'STR', (0.5, 1.0, 1.7), (0.6, 5.8, 2.0), 30, 'still', act=[('smile', 'druggist'), ('smile', 'cust_str')]),
    P('D:d07_druggist', 'STR', face('druggist', side=0.3, mv='still'), act=[('talk', 'druggist'), ('expr', 'druggist', 'excited'), ('arm', 'druggist', 'R', 50)]),
    P('The dry movement was furious', 'DESK', desk('news_vineglo', 50, 'left', 0.45), ov=[('tag', 'HEADLINE RECONSTRUCTED')]),
    S('Someone asked Willebrandt', 'CAP', (-2.8, -12.6, 1.75), (-1.2, -10.0, 1.5), 32, 'push'),
    P('D:d08_willebrandt', 'CAP', face('wb_cap', side=0.3, d=1.1, mv='still'), act=[('talk', 'wb_cap'), ('expr', 'wb_cap', 'deadpan')]),
    S('Of course they were', 'CEL', (-0.2, 0.9, 0.75), (-0.2, 1.48, 0.6), 50, 'push', act=[('hide', 'serviceman'), ('hide', 'homeowner')], dof=0.45),   # fokus di label (punchline), bukan di tengah tong
    S('Even the head of the Prohibition', 'CAP', (2.6, -13.4, 1.6), (2.0, -10.4, 1.6), 35, 'still', ov=[('cap', 'AMOS W. W. WOODCOCK · PROHIBITION DIRECTOR')]),
    P("couldn't give a straight answer", 'CAP', face('woodcock', side=0.35, d=1.3, mv='still'), act=[('expr', 'woodcock', 'thinking'), ('look', 'woodcock', 0.02, 0)]),
    P('D:d10_woodcock', 'CAP', face('woodcock', side=0.1, d=0.9, mv='still'), act=[('talk', 'woodcock'), ('expr', 'woodcock', 'doubt')]),
    P('Remember that word', 'DESK', desk('law', 45, 'push', 0.5), ov=[('stamp', 'stamp_intent.png')]),
    # ================= DANGER (malam: lampu jalan, sorot lampu mobil, wajah apoteker; ancaman tetap "dilaporkan", tidak terbukti)
    P('Then the newspapers reported', 'DESK', desk('news_capone', 40, 'still', 0.6), ov=[('tag', 'HEADLINE RECONSTRUCTED')]),
    S('from Chicago', 'CHI', (-6, -20, 6), (0, 40, 14), 24, 'pull', ov=[('cap', 'CHICAGO · 1930')]),
    S('Al Capone sold alcohol', 'CHI', (4.2, 2.6, 1.2), (3.0, 5.2, 1.9), 40, 'still', ov=[('cap', 'AL CAPONE')]),
    S('The illegal kind', 'CHI', (2, -2, 1.4), (6, 8, 1.2), 35, 'left'),
    P('And according to press reports', 'DESK', desk('news_capone', 55, 'push', 0.45), ov=[('tag', 'HEADLINE RECONSTRUCTED')]),
    S('any Chicago druggist', 'CHI', (-1.2, 5.2, 1.55), (-3.4, 8.3, 1.45), 35, 'still', act=[('nervous', 'druggist_chi'), ('sweep', 'CHI_headlight', -75, -32, 1600.0)]),
    P('would be killed', 'CHI', face('druggist_chi', side=0.25, d=1.0, mv='push'), act=[('nervous', 'druggist_chi'), ('sweep', 'CHI_headlight', -60, -40, 1200.0)]),
    S('Fruit Industries answered in public', 'STR', (7, -4, 1.5), (9, 8, 15), 28, 'up'),
    S('Was the threat real', 'CHI', (5, 2, 1.6), (3.0, 5.2, 1.6), 40, 'orbit', ov=[('big', '?')]),
    S('Nobody ever proved it', 'CHI', (1.0, -1.5, 1.6), (3.0, 5.6, 2.0), 30, 'still', act=[('flicker', 'CHI_lampL')], ov=[('stamp', 'stamp_unproven.png', 6)]),
    S('Some historians think', 'STR', (2.6, 2.0, 1.6), (0.6, 4.6, 1.5), 35, 'still', act=[('smile', 'cust_str'), ('smile', 'druggist')]),
    P('D:d11_customer', 'STR', face('cust_str', side=-0.45, mv='still'), act=[('talk', 'cust_str'), ('expr', 'cust_str', 'grin')]),
    S('But the real danger', 'CHI', (0, -6, 1.8), (0, 40, 10), 26, 'pull'),
    S('It was coming from Washington', 'CAP', (0, -20, 2.5), (0, 60, 20), 30, 'push'),
    P('In August 1931', 'DESK', cal(1, 'still')),
    S('federal agents raided', 'RAID', (0.6, 1.9, 2.1), (-1.2, -2.48, 1.1), 30, 'still', act=[('door', 'RAID_door', 100)]),
    S("Vino Sano's sales office", 'NYC', (-2, -14, 1.8), (6, 40, 20), 26, 'up', ov=[('cap', 'VINO SANO · FIFTH AVENUE, MANHATTAN')]),
    S('They arrested the manager', 'RAID', (-1.0, -1.7, 1.6), (-0.55, 0.7, 1.4), 35, 'still', act=[('hands_up', 'manager'), ('react', 'manager', 'shock', 0.1)]),
    S('and two salesmen', 'RAID', (-0.6, -0.6, 1.6), (-1.9, 1.1, 1.4), 35, 'right', act=[('hands_up', 'sales1'), ('hands_up', 'sales2'), ('hands_up', 'manager')]),
    S('and seized three thousand', 'RAID', (2.2, -1.6, 1.4), (0.6, 1.8, 0.8), 30, 'still', ov=[('count', '3000', 'BRICKS SEIZED')]),
    P('D:d12_agent', 'RAID', face('agent', side=0.35, mv='still'), act=[('talk', 'agent'), ('arm', 'agent', 'R', 80)]),
    P('D:d13_partner', 'RAID', face('partner', side=-0.3, mv='still'), act=[('talk', 'partner'), ('expr', 'partner', 'deadpan')]),
    S('Vino Sano asked Willebrandt', 'OFF', (-0.6, -0.9, 1.6), (0.2, 0.95, 1.45), 35, 'still', act=[('phone', 'willebrandt')]),
    P('D:d14_willebrandt', 'OFF', face('willebrandt', side=0.3, d=1.0, mv='still'), act=[('talk', 'willebrandt'), ('phone', 'willebrandt'), ('expr', 'willebrandt', 'smug')]),
    S("The lawyer for America's biggest", 'OFF', (1.8, -2.0, 1.6), (-0.2, 1.0, 1.2), 28, 'pull', ov=[('cap', 'COUNSEL FOR FRUIT INDUSTRIES')]),
    P("didn't take Prohibition cases", 'OFF', face('willebrandt', side=-0.2, d=0.9, mv='still'), act=[('wink', 'willebrandt', 0.5)]),
    # ================= INTENT (bukti menunjukkan niat: label -> janji salesman -> buku servis -> botol hasilnya)
    S('But a raid only takes bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'still', act=[('empty', 'RAID_stacks')]),
    P("It doesn't kill the idea", 'KIT', brick(0.0, 0.05, 40, 'pull')),
    S('That took a judge', 'CRT', (0, -2.4, 1.2), (0, 2.8, 2.4), 30, 'push'),
    S('October 1931, Kansas City', 'CRT', (3.5, -3.6, 2.4), (0, 2.6, 1.4), 26, 'left', ov=[('cap', 'KANSAS CITY · OCTOBER 1931')]),
    S('Another grape company, Ukiah', 'CRT', (-3.2, 2.3, 1.6), (-1.65, 0.95, 1.35), 35, 'still', act=[('nervous', 'defendant1')], ov=[('cap', 'UKIAH GRAPE PRODUCTS CO.')]),
    S('was on trial for the same', 'CRT', (-2.9, 2.5, 1.5), (-1.6, 0.95, 1.45), 35, 'still', act=[('expr', 'defendant2', 'worried')]),
    S('Juice sold unfermented', 'CRT', (0.5, -0.6, 1.4), (0.85, 0.6, 1.05), 40, 'still', dof=1.25),
    S('Salesmen promising', 'CRT', (1.16, 0.02, 1.12), (1.25, 0.38, 0.81), 50, 'push', ov=[('tag', 'EXHIBIT RECONSTRUCTED')], dof=0.48),
    S('Men visiting homes', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'still', act=[('bend', 'serviceman'), ('crossarms', 'homeowner')]),
    P('Judge Merrill Otis', 'CRT', face('judge', side=0.2, d=1.6, dz=-0.45, mv='still'), act=[('expr', 'judge', 'stern')], ov=[('cap', 'JUDGE MERRILL E. OTIS')]),
    S("didn't care what the label said", 'CRT', (0.6, -0.3, 1.35), (0.85, 0.6, 1.05), 45, 'still', act=[('rack', 0.99, 1.33)]),
    P('He looked at the result', 'CRT', face('judge', side=-0.2, d=1.6, dz=-0.4, mv='still'), act=[('holdbottle', 'judge')]),
    S('If your whole business', 'CRT', (1.2, -0.95, 1.62), (1.25, 0.55, 0.86), 35, 'still',
      ov=[('links', 'INTENT', [('CRT_keg', 0.24), ('CRT_pitch', 0.0), ('CRT_book', 0.0), ('CRT_bottle1', 0.16)])]),
    S('then you meant to make wine', 'CRT', (0.9, 1.0, 2.25), (0.25, 2.95, 2.2), 40, 'still', act=[('gavel', 'CRT_gavel'), ('expr', 'judge', 'determined'), ('slump', 'defendant1'), ('slump', 'defendant2')], dof=0.95),
    P('Fruit Industries read the ruling', 'DESK', desk('news_ruling', 40, 'push', 0.6), ov=[('tag', 'HEADLINE RECONSTRUCTED')]),
    S('A month later, it stopped selling', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'still', act=[('hide', 'serviceman'), ('hide', 'homeowner')], ov=[('stamp', 'stamp_discontinued.png')], dof=0.85),
    # ================= ENDING (satu kali kembali ke bata, lalu match cut ke kotak Heatball)
    P('Two years later, Prohibition ended', 'DESK', cal(2, 'still')),
    S('and wine was legal again', 'KIT', (-0.35, -0.75, 1.4), (0.15, 0.95, 1.2), 28, 'still', act=[('show', 'KIT_glass'), ('toast', 'customer'), ('smile', 'customer')]),
    S('But for more than a decade', 'STR', (11, 1.5, 16.8), (11.2, 8, 17.3), 40, 'left'),
    S('if the label says juice', 'KIT', (0.05, -0.12, 0.84), (0.05, 0.2, 0.81), 75, 'still', ov=[('stamp', 'stamp_recipe.png', 10)], dof=0.32),
    S('Eighty years later', 'KIT', (0.05, -0.12, 0.84), (0.05, 0.2, 0.81), 75, 'still', act=[('hideo', 'hero_brick'), ('show', 'KIT_heatball')], dof=0.32),
    S('with banned light bulbs', 'CEL', (0.3, 0.08, 1.6), (0.0, 0.5, 1.72), 45, 'push', act=[('hide', 'serviceman'), ('hide', 'homeowner')], dof=0.5),
    S("That story's right here", 'DESK', (0.0, -1.2, 2.6), (0.0, 0.0, 0.79), 28, 'still', ov=[('end', 'WATCH NEXT: THE MAN WHO SOLD BANNED LIGHT BULBS AS HEATERS')]),
]
