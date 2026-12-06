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

# naskah v3 (revisi audit): hook diperagakan, bab uang dipadatkan, twist Willebrandt, klimaks sidang, ending pendek.
# Momen akting (sprites/sprite_main.js): present, wink, glance, react, facepalm, clap, nervous, slump, nod, headshake, expr.
SHOTS = [
    # ================= HOOK
    P('D:d01_salesman', 'KIT', brick(0.0, 0.0, 60, 'push'), ov=[('stamp', 'stamp_warning.png')]),
    S('D:d01_salesman@1.45', 'KIT', (-0.35, -0.95, 1.5), (-0.85, 0.75, 1.3), 38, 'push', act=[('present', 'salesman'), ('talk', 'salesman')]),
    P('D:d02_customer', 'KIT', face('customer', d=1.2, side=-0.2, mv='still'), act=[('talk', 'customer'), ('expr', 'customer', 'deadpan'), ('glance', 'customer')]),
    S('D:d02_customer@1.2', 'KIT', (-0.41, -0.72, 1.52), (-0.85, 0.75, 1.42), 45, 'push', act=[('wink', 'salesman', 0.12), ('present', 'salesman'), ('glance', 'salesman')], dof=1.5),
    S('D:d02_customer@1.8', 'KIT', (-0.08, -0.3, 0.88), (-0.1, 0.0, 0.88), 60, 'push', act=[('show', 'KIT_glass')], dof=0.3),
    S('This was a real product', 'KIT', (-0.2, -1.2, 1.55), (-0.35, 0.9, 1.4), 32, 'pull', act=[('present', 'salesman'), ('smile', 'customer')]),
    S('sold in America while', 'CAP', (0, -45, 4), (0, 60, 16), 30, 'push', ov=[('cap', 'WINE: ILLEGAL · 1920–1933')]),
    S('A block of pressed grapes', 'KIT', (0.3, -0.15, 0.95), (0.05, 0.2, 0.81), 45, 'orbit', dof=0.45),
    P('with a warning on the box', 'KIT', brick(0.02, 0.01, 65, 'push'), ov=[('stamp', 'stamp_warning.png')]),
    S("Don't dissolve", 'KIT', (0.25, -0.25, 1.0), (0.38, 0.45, 0.9), 45, 'push', ov=[('cap', '1 GALLON OF WATER'), ('stamp', 'stamp_no.png')], dof=0.75),
    S("Don't add sugar", 'KIT', (-0.3, -0.25, 0.95), (-0.2, 0.15, 0.8), 50, 'push', ov=[('cap', 'SUGAR'), ('stamp', 'stamp_no.png')], dof=0.45),
    S("Don't shake it", 'KIT', (0.5, -0.1, 1.05), (0.38, 0.45, 0.95), 45, 'right', act=[('wobble', 'KIT_jug')], ov=[('cap', 'SHAKE DAILY'), ('stamp', 'stamp_no.png')], dof=0.6),
    S("And don't pour it off", 'KIT', (1.6, 1.2, 1.7), (1.95, 1.97, 1.75), 45, 'push', ov=[('cap', '3 WEEKS'), ('stamp', 'stamp_no.png')]),
    S("because then you'd have wine", 'KIT', (-0.02, -0.58, 0.92), (-0.02, 0.0, 0.89), 42, 'push', act=[('show', 'KIT_glass'), ('show', 'KIT_glass2')], ov=[('cap', '≈ 13% ALCOHOL')], dof=0.58),
    S('Within a few years', 'STR', (-2, -10, 2.2), (8, 8, 15), 26, 'up'),
    S('The woman who had led', 'CAP', (-1.0, -14.5, 1.5), (-1.2, -10, 1.6), 40, 'push', act=[('look', 'wb_cap', 0, 0)]),
    P("became the industry's lawyer", 'CAP', face('wb_cap', side=0.3, d=1.2), act=[('expr', 'wb_cap', 'smug')], ov=[('cap', "THE INDUSTRY'S LAWYER")]),
    S('And the United States government', 'FRM', (0.1, -0.35, 1.3), (0.1, 0.05, 0.82), 40, 'push', ov=[('big', '$1,300,000')]),
    S('Everyone knew what customers', 'KIT', (-0.3, -0.5, 1.45), (0.15, 0.9, 1.3), 35, 'push', act=[('show', 'KIT_glass'), ('toast', 'customer'), ('smile', 'customer')]),
    S('Proving it in court', 'CRT', (0, -3.6, 1.6), (0, 2.6, 1.6), 28, 'push', act=[('hide', 'judge')], ov=[('big', '?')]),
    # ================= THE LOOPHOLE
    S('In 1920, America banned', 'KIT', (-0.08, -0.3, 0.88), (-0.1, 0.0, 0.88), 55, 'push', act=[('show', 'KIT_glass')], ov=[('cap', 'PROHIBITION · 1920'), ('stamp', 'stamp_no.png')], dof=0.3),
    P('But the law had a soft spot', 'DESK', desk('law', 35, 'push', 0.7)),
    S('Families could still make', 'KIT', (-1.6, -2.4, 1.55), (0.1, 0.6, 1.0), 28, 'push', act=[('smile', 'customer')]),
    P('non-intoxicating', 'DESK', desk('law', 60, 'push', 0.45), ov=[('cap', 'SECTION 29')]),
    S('at home, for their own use', 'CEL', (1.9, -1.4, 1.7), (0.4, 1.2, 1.1), 30, 'right', act=[('hide', 'serviceman')]),
    S('And nobody came to check', 'CEL', (0.2, -1.0, 1.1), (-0.2, 1.7, 0.6), 35, 'push', act=[('hide', 'serviceman')], ov=[('cap', 'NOBODY CHECKED')]),
    S('So a California company', 'VIN', (0, -14, 2.4), (0, 10, 1.2), 28, 'push', ov=[('cap', 'CALIFORNIA')]),
    S('pressed grapes into solid', 'KIT', (0.3, -0.15, 0.95), (0.05, 0.2, 0.81), 45, 'orbit', dof=0.45),
    S('The size of a pound', 'KIT', (0.15, -0.25, 0.9), (0.15, 0.2, 0.81), 45, 'push', act=[('show', 'KIT_butter')], ov=[('cap', 'BRICK = 1 LB OF BUTTER')], dof=0.45),
    S('Two dollars each', 'KIT', (0.05, -0.12, 0.92), (0.06, 0.12, 0.79), 50, 'push', act=[('show', 'KIT_price2')], ov=[('cap', '$2 A BRICK')], dof=0.28),
    S('The flavors were printed', 'KIT', (-0.2, -0.65, 0.95), (-0.21, -0.05, 0.81), 45, 'right', act=[('flav',)], dof=0.6),
    S('Port.', 'KIT', (-0.45, -0.3, 0.84), (-0.45, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'PORT')], dof=0.25),
    S('Sherry.', 'KIT', (-0.29, -0.3, 0.84), (-0.29, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'SHERRY')], dof=0.25),
    S('Burgundy.', 'KIT', (-0.13, -0.3, 0.84), (-0.13, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'BURGUNDY')], dof=0.25),
    S('Muscatel.', 'KIT', (0.03, -0.3, 0.84), (0.03, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'MUSCATEL')], dof=0.25),
    S('In 1927, federal inspectors', 'WARE', (0.2, -3.4, 1.7), (0.0, 1.0, 1.8), 26, 'up', act=[('expr', 'inspector', 'stern')], ov=[('cap', 'NEW YORK · 1927')]),
    S('seized more than a thousand', 'WARE', (0.2, -1.0, 1.6), (0.2, -0.05, 1.6), 40, 'push', ov=[('cap', 'SEIZED IN NEW YORK')]),
    P('Not for making wine', 'WARE', face('inspector', side=0.3, mv='push'), act=[('headshake', 'inspector')]),
    S('for the label', 'KIT', (0.05, 0.0, 1.05), (0.05, 0.2, 0.85), 50, 'push', dof=0.3),
    S('It promised vitamins', 'KIT', (0.15, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'left', ov=[('cap', 'VITAMINS A, B & E')], dof=0.25),
    S('It promised to fight', 'KIT', (-0.05, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'right', ov=[('cap', '"OLD AGE GERMS"')], dof=0.25),
    P('D:d03_inspector', 'WARE', face('inspector', side=0.35), act=[('talk', 'inspector'), ('expr', 'inspector', 'doubt'), ('look', 'inspector', 0.015, 0)]),
    P('D:d04_clerk', 'WARE', face('clerk', side=-0.3), act=[('talk', 'clerk'), ('shrug', 'clerk')]),
    P('So Vino Sano fixed the label', 'KIT', brick(-0.04, 0.02, 50, 'pull'), ov=[('cap', 'NEW LABEL')]),
    S('and kept selling bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'left', act=[('hide', 'agent'), ('hide', 'partner'), ('smile', 'manager'), ('smile', 'sales1')]),
    # ================= THE BIG MONEY
    S('And a different, much bigger', 'VIN', (9, -6, 1.8), (6, -1.2, 1.4), 35, 'push', act=[('look', 'grower2', -0.01, 0)]),
    P('California had planted too many', 'VIN', face('grower', side=0.35, d=1.3), act=[('react', 'grower', 'worried', 0.25), ('facepalm', 'grower')], ov=[('cap', 'TOO MANY GRAPES')]),
    P('and prices were collapsing', 'DESK', desk('graph', 45, 'right', 0.5), ov=[('cap', 'PRICES COLLAPSED')]),
    S('So in 1929, seven grape', 'VIN', (5.9, -7.6, 1.3), (5.9, 0.0, 1.6), 24, 'push', act=[('smile', 'grower'), ('smile', 'grower2')], ov=[('big', '7 CO-OPS')]),
    S('merged into one giant', 'VIN', (-18, 16, 3.0), (-18, 27, 3.4), 30, 'push', ov=[('cap', 'FRUIT INDUSTRIES · 1929')]),
    S('Then the federal government stepped in', 'FRM', (0, -2.4, 1.7), (0, 1.0, 1.2), 28, 'push', ov=[('cap', 'FEDERAL FARM BOARD')]),
    P("President Hoover's new Farm Board", 'FRM', face('board2', side=0.25), act=[('arm', 'board2', 'R', 60), ('smile', 'board2')]),
    S('one point three million', 'FRM', (0.1, -0.3, 1.2), (0.1, 0.05, 0.82), 45, 'push', ov=[('big', '$1,300,000')]),
    P("But their smartest move", 'VIN', face('grower', side=0.4), act=[('expr', 'grower', 'scheme'), ('nod', 'grower')]),
    S('It was the lawyer', 'OFF', (-1.3, 0.6, 1.62), (-2.48, 0.6, 1.6), 45, 'push'),
    S('For eight years, Mabel', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'push', act=[('expr', 'willebrandt', 'determined')], ov=[('cap', 'MABEL WALKER WILLEBRANDT')]),
    S("had led the government's Prohibition", 'OFF', (-0.45, -0.85, 1.05), (0.4, 0.55, 1.25), 30, 'up', act=[('grow', 'OFF_stack')], ov=[('cap', 'PROHIBITION PROSECUTOR · 1921–1929')]),
    S('She argued them all the way', 'CAP', (0, -30, 3), (0, 60, 18), 35, 'push', ov=[('cap', 'U.S. SUPREME COURT')]),
    P('The highest-ranking woman', 'OFF', face('willebrandt', side=-0.25, d=1.1), act=[('expr', 'willebrandt', 'determined')], ov=[('cap', 'HIGHEST-RANKING WOMAN IN GOVERNMENT')]),
    S('In 1929 she resigned', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'still', ov=[('cap', 'RESIGNED · 1929')]),
    S('and went to work for the grape', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'push', act=[('swap', 'OFF_door_text'), ('expr', 'willebrandt', 'smug')], ov=[('cap', 'COUNSEL · FRUIT INDUSTRIES')]),
    S('D:d05_neighbor', 'STR', (-3.0, 0.6, 1.65), (-4.3, 3.3, 1.5), 35, 'still', act=[('talk', 'neighbor'), ('react', 'neighbor', 'shock', 0.15)]),
    S('D:d06_friend', 'STR', (-5.2, 1.0, 1.6), (-4.0, 3.2, 1.5), 40, 'still', act=[('talk', 'friend'), ('expr', 'friend', 'deadpan')]),
    # ================= LEGAL IN YOUR HOME
    S('Their product was Vine-Glo', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'push', act=[('hide', 'serviceman')], ov=[('cap', 'VINE-GLO')], dof=0.85),
    S('Not a brick', 'CEL', (-0.35, 0.6, 0.75), (-0.4, 1.6, 0.55), 40, 'pull', act=[('hide', 'serviceman')], ov=[('cap', 'BRICK  vs  5-GALLON KEG')], dof=1.0),
    S('You ordered it', 'STR', (1.8, 1.2, 1.6), (0.9, 4.4, 1.4), 40, 'push', act=[('walk', 'cust_str', (0.9, 3.6), (0.4, 5.0))]),
    S('a man carried the keg', 'CEL', (1.7, 0.4, 1.7), (-1.0, 0.2, 1.2), 30, 'left', act=[('hide_obj', 'CEL_stair_side'), ('walk', 'serviceman', (-1.8, -0.4), (-0.6, 0.9)), ('carry', 'serviceman')]),
    S('Then he kept coming back', 'CEL', (1.9, -1.3, 1.6), (0.0, 1.2, 1.1), 30, 'push', act=[('walk', 'serviceman', (-1.8, -0.4), (0.3, 0.9)), ('tex', 'CEL_calendar', 'cal_day1.png')]),
    S('To check on it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'push', act=[('bend', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day1.png')], ov=[('cap', 'DAY 1')]),
    S('To filter it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'right', act=[('bend', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day2.png')], ov=[('cap', 'DAY 30')]),
    S('To bottle it', 'CEL', (1.2, 0.8, 0.8), (1.0, 1.95, 0.3), 40, 'push', act=[('tex', 'CEL_calendar', 'cal_day3.png')], ov=[('cap', 'DAY 60')], dof=1.2),
    S('After about sixty days', 'CEL', (1.0, 1.5, 1.9), (1.0, 2.23, 1.9), 50, 'push', act=[('tex', 'CEL_calendar', 'cal_day3.png')], ov=[('cap', '60 DAYS')]),
    S('it was roughly fifteen percent', 'KIT', (0.14, -0.55, 0.95), (-0.02, 0.0, 0.89), 42, 'left', act=[('show', 'KIT_glass'), ('show', 'KIT_glass2')], ov=[('cap', 'VINE-GLO ≈ 15%   ·   BRICK ≈ 13%')], dof=0.57),
    P("They weren't selling grape juice", 'CEL', face('serviceman', side=0.3, d=1.3), act=[('expr', 'serviceman', 'smug'), ('wink', 'serviceman', 0.9)]),
    S('They were selling what everyone', 'KIT', (0.55, -0.45, 1.4), (0.15, 1.0, 1.28), 30, 'push', act=[('show', 'KIT_glass'), ('toast', 'customer')]),
    S('In November 1930 they launched', 'STR', (-6, -12, 2.0), (0, 6, 3), 28, 'push', ov=[('cap', 'MILWAUKEE · NOVEMBER 1930')]),
    S('and they did not whisper', 'STR', (4, -3, 1.6), (9, 8, 16), 24, 'up'),
    S('Billboards.', 'STR', (9, -2, 9), (9, 8, 16.5), 35, 'push'),
    P('Full-page ads', 'DESK', desk('ad', 40, 'push', 0.62)),
    S('Two glowing glasses', 'STR', (6.5, 1.5, 15.5), (6.5, 8, 16.6), 40, 'push'),
    S('And in huge black letters', 'STR', (11, 1.5, 16.8), (11.2, 8, 17.3), 40, 'right', ov=[('cap', '"LEGAL IN YOUR HOME"')]),
    S('A five-gallon keg', 'STR', (1.4, 3.6, 0.85), (1.3, 4.95, 0.5), 45, 'push', dof=1.2),
    S('Order it at your local', 'STR', (0.5, 1.0, 1.7), (0.6, 5.8, 2.0), 30, 'push', act=[('smile', 'druggist'), ('smile', 'cust_str')], ov=[('cap', 'SOLD AT DRUGSTORES')]),
    P('D:d07_druggist', 'STR', face('druggist', side=0.3), act=[('talk', 'druggist'), ('expr', 'druggist', 'excited'), ('arm', 'druggist', 'R', 50)]),
    P('The dry movement was furious', 'DESK', desk('news_vineglo', 50, 'left', 0.45), ov=[('cap', 'DRYS FURIOUS')]),
    S('Someone asked Willebrandt', 'CAP', (-2.8, -12.6, 1.75), (-1.2, -10.0, 1.5), 32, 'push'),
    P('D:d08_willebrandt', 'CAP', face('wb_cap', side=0.3, d=1.1), act=[('talk', 'wb_cap'), ('expr', 'wb_cap', 'deadpan')]),
    S('Of course they were', 'CEL', (-0.2, 0.9, 0.75), (-0.2, 1.7, 0.6), 50, 'push', act=[('hide', 'serviceman')], dof=0.8),
    S('Even the head of the Prohibition', 'CAP', (2.6, -13.4, 1.6), (2.0, -10.4, 1.6), 35, 'push', ov=[('cap', 'AMOS W. W. WOODCOCK · PROHIBITION DIRECTOR')]),
    P("couldn't give a straight answer", 'CAP', face('woodcock', side=0.35, d=1.3), act=[('expr', 'woodcock', 'thinking'), ('look', 'woodcock', 0.02, 0)]),
    P('D:d10_woodcock', 'CAP', face('woodcock', side=0.1, d=0.9), act=[('talk', 'woodcock'), ('expr', 'woodcock', 'doubt')], ov=[('cap', '"A QUESTION OF INTENT"')]),
    P('Remember that word', 'DESK', desk('law', 45, 'push', 0.5), ov=[('stamp', 'stamp_intent.png')]),
    # ================= DANGER
    P('Then the newspapers reported', 'DESK', desk('news_capone', 40, 'push', 0.6)),
    S('from Chicago', 'CHI', (-6, -20, 6), (0, 40, 14), 24, 'pull', ov=[('cap', 'CHICAGO · 1930')]),
    S('Al Capone sold alcohol', 'CHI', (4.2, 2.6, 1.2), (3.0, 5.2, 1.9), 40, 'push', ov=[('cap', 'AL CAPONE')]),
    S('The illegal kind', 'CHI', (2, -2, 1.4), (6, 8, 1.2), 35, 'left'),
    P('And according to press reports', 'DESK', desk('news_capone', 55, 'push', 0.45), ov=[('cap', 'REPORTED THREAT')]),
    P('any Chicago druggist', 'STR', face('druggist', side=-0.3, d=1.2), act=[('nervous', 'druggist')]),
    S('would be killed', 'CHI', (3.4, 3.8, 1.5), (3.0, 5.2, 1.95), 50, 'push', dof=1.4),
    S('Fruit Industries answered in public', 'STR', (7, -4, 1.5), (9, 8, 15), 28, 'up', ov=[('cap', 'NOT BACKING DOWN')]),
    S('Was the threat real', 'CHI', (5, 2, 1.6), (3.0, 5.2, 1.6), 40, 'orbit', ov=[('big', '?')]),
    P('Nobody ever proved it', 'DESK', desk('news_capone', 55, 'pull', 0.4), ov=[('cap', 'NEVER PROVEN')]),
    S('Some historians think', 'STR', (2.6, 2.0, 1.6), (0.6, 4.6, 1.5), 35, 'push', ov=[('cap', 'FREE ADVERTISING?')]),
    P('D:d11_customer', 'STR', face('cust_str', side=-0.45), act=[('talk', 'cust_str'), ('expr', 'cust_str', 'grin')]),
    S('But the real danger', 'CHI', (0, -6, 1.8), (0, 40, 10), 26, 'pull'),
    S('It was coming from Washington', 'CAP', (0, -20, 2.5), (0, 60, 20), 30, 'push'),
    P('In August 1931', 'DESK', cal(1)),
    S('federal agents raided', 'RAID', (0.6, 1.9, 2.1), (-1.2, -2.48, 1.1), 30, 'still', act=[('door', 'RAID_door', 100)]),
    S("Vino Sano's sales office", 'NYC', (-2, -14, 1.8), (6, 40, 20), 26, 'up', ov=[('cap', 'FIFTH AVENUE · MANHATTAN')]),
    S('They arrested the manager', 'RAID', (-1.0, -1.7, 1.6), (-0.55, 0.7, 1.4), 35, 'push', act=[('hands_up', 'manager'), ('react', 'manager', 'shock', 0.1)]),
    S('and two salesmen', 'RAID', (-0.6, -0.6, 1.6), (-1.9, 1.1, 1.4), 35, 'right', act=[('hands_up', 'sales1'), ('hands_up', 'sales2'), ('hands_up', 'manager')]),
    S('and seized three thousand', 'RAID', (2.2, -1.6, 1.4), (0.6, 1.8, 0.8), 30, 'left', ov=[('count', '3000', 'BRICKS SEIZED')]),
    P('D:d12_agent', 'RAID', face('agent', side=0.35), act=[('talk', 'agent'), ('arm', 'agent', 'R', 80)]),
    P('D:d13_partner', 'RAID', face('partner', side=-0.3), act=[('talk', 'partner'), ('expr', 'partner', 'deadpan')]),
    S('The company asked Willebrandt', 'OFF', (-0.6, -0.9, 1.6), (0.2, 0.95, 1.45), 35, 'push', act=[('phone', 'willebrandt')]),
    P('D:d14_willebrandt', 'OFF', face('willebrandt', side=0.3, d=1.0), act=[('talk', 'willebrandt'), ('phone', 'willebrandt'), ('expr', 'willebrandt', 'smug')]),
    S("The lawyer for America's biggest", 'OFF', (1.8, -2.0, 1.6), (-0.2, 1.0, 1.2), 28, 'pull', ov=[('cap', 'COUNSEL · FRUIT INDUSTRIES')]),
    P("didn't take Prohibition cases", 'OFF', face('willebrandt', side=-0.2, d=0.9), act=[('wink', 'willebrandt', 0.5)]),
    # ================= INTENT
    S('But a raid only takes bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'push', act=[('empty', 'RAID_stacks')]),
    P("It doesn't kill the idea", 'KIT', brick(0.0, 0.05, 40, 'pull')),
    S('That took a judge', 'CRT', (0, -2.4, 1.2), (0, 2.8, 2.4), 30, 'push'),
    S('October 1931, Kansas City', 'CRT', (3.5, -3.6, 2.4), (0, 2.6, 1.4), 26, 'left', ov=[('cap', 'KANSAS CITY · OCTOBER 1931')]),
    S('Another grape company, Ukiah', 'CRT', (-3.2, 2.3, 1.6), (-1.65, 0.95, 1.35), 35, 'push', act=[('nervous', 'defendant1')], ov=[('cap', 'UKIAH GRAPE PRODUCTS CO.')]),
    S('was on trial for the same', 'CRT', (-2.9, 2.5, 1.5), (-1.6, 0.95, 1.45), 35, 'push', act=[('expr', 'defendant2', 'worried')]),
    S('Juice sold unfermented', 'CRT', (0.5, -0.6, 1.4), (0.85, 0.6, 1.05), 40, 'push', ov=[('cap', '"UNFERMENTED"')], dof=1.25),
    S('Salesmen promising', 'CRT', (-3.0, 1.9, 1.55), (-1.9, 0.95, 1.45), 40, 'right', act=[('nervous', 'defendant2')], ov=[('cap', 'PROMISED: "PRE-WAR WINE"')]),
    S('Men visiting homes', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'push', act=[('bend', 'serviceman')], ov=[('cap', '"SERVICE" VISITS')]),
    P('Judge Merrill Otis', 'CRT', face('judge', side=0.2, d=1.6, dz=-0.45), act=[('expr', 'judge', 'stern')], ov=[('cap', 'JUDGE MERRILL E. OTIS')]),
    S("didn't care what the label said", 'CRT', (0.6, -0.3, 1.35), (0.85, 0.6, 1.05), 45, 'push', dof=0.95),
    S('He looked at the result', 'CRT', (0.7, -1.2, 1.6), (1.52, 0.65, 1.0), 40, 'push', dof=1.1),
    P('If your whole business', 'CRT', face('judge', side=-0.25, d=1.8, dz=-0.35, mv='push'), act=[('expr', 'judge', 'stern')]),
    S('then you meant to make wine', 'CRT', (0.9, 1.0, 2.25), (0.25, 2.95, 2.2), 40, 'still', act=[('gavel', 'CRT_gavel'), ('expr', 'judge', 'determined'), ('slump', 'defendant1'), ('slump', 'defendant2')], dof=0.95),
    P('Fruit Industries read the ruling', 'DESK', desk('news_ruling', 40, 'push', 0.6), ov=[('stamp', 'stamp_intent.png')]),
    S('A month later, it stopped selling', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'pull', act=[('hide', 'serviceman')], ov=[('stamp', 'stamp_discontinued.png')], dof=0.85),
    # ================= ENDING
    P('Two years later, Prohibition ended', 'DESK', cal(2), ov=[('cap', 'DECEMBER 5, 1933')]),
    S('and wine was legal again', 'KIT', (-0.35, -0.75, 1.4), (0.15, 0.95, 1.2), 28, 'push', act=[('show', 'KIT_glass'), ('toast', 'customer'), ('smile', 'customer')]),
    P('But for more than a decade', 'KIT', brick(0.08, 0.06, 35, 'push')),
    S('if the label says juice', 'KIT', (0.05, -0.12, 0.84), (0.05, 0.2, 0.81), 75, 'push', ov=[('cap', 'JUICE?'), ('stamp', 'stamp_recipe.png')], dof=0.32),
    S('Eighty years later', 'DESK', (0.0, -1.2, 2.6), (0.0, 0.0, 0.79), 28, 'pull', ov=[('end', 'WATCH NEXT: THE MAN WHO SOLD BANNED LIGHT BULBS AS HEATERS')]),
]
