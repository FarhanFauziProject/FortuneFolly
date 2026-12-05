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
           'map_chicago': (-1.0, 0.55), 'map_us': (-0.34, 0.55), 'ad': (0.32, 0.55)}[k]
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

SHOTS = [
    # ================= COLD OPEN
    P('This brick came', 'KIT', brick(), ov=[('stamp', 'stamp_warning.png')]),
    S('Do not dissolve', 'KIT', (0.25, -0.25, 1.0), (0.38, 0.45, 0.9), 45, 'push', ov=[('cap', '1 GALLON OF WATER'), ('stamp', 'stamp_no.png')], dof=0.75),
    S('Do not add sugar', 'KIT', (-0.3, -0.25, 0.95), (-0.2, 0.15, 0.8), 50, 'push', ov=[('cap', 'SUGAR'), ('stamp', 'stamp_no.png')], dof=0.45),
    S('Do not shake', 'KIT', (0.5, -0.1, 1.05), (0.38, 0.45, 0.95), 45, 'right', act=[('wobble', 'KIT_jug')], ov=[('cap', 'SHAKE DAILY'), ('stamp', 'stamp_no.png')], dof=0.6),
    S('And whatever you do', 'KIT', (1.6, 1.2, 1.7), (1.95, 1.97, 1.75), 45, 'push', ov=[('cap', '3 WEEKS')]),
    S('do not pour', 'KIT', (0.0, -0.35, 0.95), (-0.02, 0.0, 0.86), 50, 'push', act=[('show', 'KIT_glass'), ('show', 'KIT_glass2')], dof=0.4),
    S('Because if you did', 'KIT', (-0.08, -0.3, 0.88), (-0.1, 0.0, 0.88), 60, 'push', act=[('show', 'KIT_glass')], ov=[('cap', '≈ 13% ALCOHOL')], dof=0.3),
    P('you got wine', 'KIT', face('customer', mv='push'), act=[('look', 'customer', 0.0, -0.02), ('smile', 'customer')]),
    S('D:d01_customer', 'KIT', (-0.2, -1.2, 1.55), (-0.35, 0.9, 1.4), 32, 'still', act=[('talk', 'customer'), ('turn', 'customer', -0.5)]),
    P('D:d02_salesman', 'KIT', face('salesman', side=0.4, mv='push'), act=[('talk', 'salesman'), ('wink', 'salesman')]),
    S('This was America during Prohibition', 'CAP', (0, -45, 4), (0, 60, 16), 30, 'push', ov=[('cap', 'PROHIBITION · 1920–1933')]),
    S('Wine was a federal crime', 'WARE', (0.3, -3.2, 1.6), (0.0, 0.5, 1.2), 30, 'left', act=[('arm', 'inspector', 'R', 60)], ov=[('cap', 'FEDERAL CRIME')]),
    P('And this little brick was legal', 'KIT', brick(0.06, 0.02, 45, 'pull'), ov=[('cap', 'LEGAL')]),
    S('Within a few years', 'STR', (-2, -10, 2.2), (8, 8, 15), 26, 'up', ov=[]),
    S('A man in a uniform', 'CEL', (1.9, -1.4, 1.7), (0.4, 1.2, 1.1), 30, 'right', act=[('carry', 'serviceman')]),
    S('The woman who used to run', 'CAP', (-1.0, -14.5, 1.5), (-1.2, -10, 1.6), 40, 'push', act=[('look', 'wb_cap', 0, 0)]),
    S('And the United States government', 'FRM', (0.1, -0.35, 1.3), (0.1, 0.05, 0.82), 40, 'push', ov=[('big', '$1,300,000')]),
    S('So who finally shut it down', 'CRT', (0, -3.6, 1.6), (0, 2.6, 1.6), 28, 'push', act=[('hide', 'judge')], ov=[('big', '?')]),
    S("It wasn't the police", 'RAID', (2.8, -3.6, 1.75), (0.5, -0.3, 1.35), 35, 'push', ov=[('stamp', 'stamp_no.png')]),
    P("And it wasn't the label", 'KIT', brick(-0.03, 0.03, 70, 'right'), ov=[('stamp', 'stamp_no.png')]),
    # ================= CH1
    P('The ban on alcohol', 'DESK', desk('law', 35, 'push', 0.7)),
    S('A farmer could still', 'VIN', (2.9, -5.6, 1.7), (4.4, -3.2, 1.45), 40, 'push', act=[('look', 'grower', -0.01, 0)]),
    P('non-intoxicating', 'DESK', desk('law', 60, 'push', 0.45), ov=[('cap', 'SECTION 29')]),
    S('at home, for his own use', 'KIT', (-1.6, -2.4, 1.55), (0.1, 0.6, 1.0), 28, 'push'),
    S('Nobody checked', 'CEL', (0.2, -1.0, 1.1), (-0.2, 1.7, 0.6), 35, 'push', act=[('hide', 'serviceman')], ov=[('cap', 'NOBODY CHECKED')]),
    S('So a California company', 'VIN', (0, -14, 2.4), (0, 10, 1.2), 28, 'push', ov=[('cap', 'CALIFORNIA')]),
    S('pressed grapes into solid', 'KIT', (0.3, -0.15, 0.95), (0.05, 0.2, 0.81), 45, 'orbit', dof=0.45),
    S('About the size of a pound', 'KIT', (0.15, -0.25, 0.9), (0.15, 0.2, 0.81), 45, 'push', act=[('show', 'KIT_butter')], ov=[('cap', 'BRICK = 1 LB OF BUTTER')], dof=0.45),
    S('Two dollars each', 'KIT', (0.05, -0.12, 0.92), (0.06, 0.12, 0.79), 50, 'push', act=[('show', 'KIT_price2')], ov=[('cap', 'TWO DOLLARS A BRICK')], dof=0.28),
    S('The flavors were printed', 'KIT', (-0.2, -0.65, 0.95), (-0.21, -0.05, 0.81), 45, 'right', act=[('flav',)], dof=0.6),
    S('Port.', 'KIT', (-0.45, -0.3, 0.84), (-0.45, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'PORT')], dof=0.25),
    S('Sherry.', 'KIT', (-0.29, -0.3, 0.84), (-0.29, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'SHERRY')], dof=0.25),
    S('Burgundy.', 'KIT', (-0.13, -0.3, 0.84), (-0.13, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'BURGUNDY')], dof=0.25),
    S('Muscatel.', 'KIT', (0.03, -0.3, 0.84), (0.03, -0.05, 0.81), 60, 'push', act=[('flav',)], ov=[('cap', 'MUSCATEL')], dof=0.25),
    S('But in 1927, federal inspectors', 'WARE', (0.2, -3.4, 1.7), (0.0, 1.0, 1.8), 26, 'up', ov=[('cap', 'NEW YORK · 1927')]),
    S('seized more than a thousand', 'WARE', (0.2, -1.0, 1.6), (0.2, -0.05, 1.6), 40, 'push', ov=[('cap', 'SEIZED IN NEW YORK')]),
    P('Not for making wine', 'WARE', face('inspector', side=0.3, mv='push'), act=[('shake', 'inspector')]),
    S('For the label', 'KIT', (0.05, 0.0, 1.05), (0.05, 0.2, 0.85), 50, 'push', ov=[], dof=0.3),
    S('It promised vitamins', 'KIT', (0.15, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'left', ov=[('cap', 'VITAMINS A, B & E')], dof=0.25),
    S('It promised to fight', 'KIT', (-0.05, 0.05, 1.0), (0.05, 0.2, 0.85), 55, 'right', ov=[('cap', '"OLD AGE GERMS"')], dof=0.25),
    P('And the name, Vino Sano', 'KIT', brick(0.0, 0.0, 65, 'push'), ov=[('cap', 'VINO SANO = "WHOLESOME WINE"')]),
    P('D:d03_inspector', 'WARE', face('inspector', side=0.35), act=[('talk', 'inspector'), ('look', 'inspector', 0.015, 0)]),
    P('D:d04_clerk', 'WARE', face('clerk', side=-0.3), act=[('talk', 'clerk'), ('shrug', 'clerk')]),
    P('So Vino Sano changed', 'KIT', brick(-0.04, 0.02, 50, 'pull'), ov=[('stamp', 'stamp_recipe.png')]),
    S('and kept selling bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'left', act=[('hide', 'agent'), ('hide', 'partner')]),
    S('And somebody much bigger', 'VIN', (9, -6, 1.8), (6, -1.2, 1.4), 35, 'push', act=[('look', 'grower2', -0.01, 0)]),
    # ================= CH2
    S('California had a grape problem', 'VIN', (-2, -8, 3.5), (2, 8, 0.8), 30, 'right'),
    P('Home winemakers had sent', 'DESK', desk('graph', 35, 'push', 0.6), ov=[('cap', 'PRICES SOARED')]),
    S('so growers planted more', 'VIN', (-1.3, -2, 1.4), (-1.3, 20, 0.9), 30, 'push'),
    S('By the late twenties', 'VIN', (9.5, -8.5, 2.2), (6.5, -2.0, 0.8), 35, 'up', ov=[('cap', 'TOO MANY GRAPES')]),
    P('and prices were collapsing', 'DESK', desk('graph', 50, 'right', 0.45), ov=[('cap', 'PRICES COLLAPSED')]),
    S('So in 1929, seven grape', 'VIN', (4, -6, 2.0), (6, -1.5, 0.6), 30, 'pull', ov=[('big', '7 CO-OPS')]),
    S('and became Fruit Industries', 'VIN', (-18, 16, 3.0), (-18, 27, 3.4), 30, 'push', ov=[('cap', 'FRUIT INDUSTRIES · 1929')]),
    S("That same summer, President Hoover", 'FRM', (0, -2.4, 1.7), (0, 1.0, 1.2), 28, 'push', ov=[('cap', 'FEDERAL FARM BOARD')]),
    P('started lending money', 'FRM', face('board2', side=0.25), act=[('arm', 'board2', 'R', 60)]),
    S('Fruit Industries got one', 'FRM', (0.1, -0.3, 1.2), (0.1, 0.05, 0.82), 45, 'push', ov=[('big', '$1,300,000')]),
    P("But the money wasn't", 'VIN', face('grower', side=0.4), act=[('smile', 'grower')]),
    S('The hire was', 'OFF', (-1.3, 0.6, 1.62), (-2.48, 0.6, 1.6), 45, 'push'),
    S('Mabel Walker Willebrandt', 'OFF', (0.9, -1.6, 1.55), (0.2, 0.9, 1.35), 35, 'push', ov=[('cap', 'MABEL WALKER WILLEBRANDT')]),
    S('For eight years', 'OFF', (1.5, -0.6, 1.3), (0.75, 0.45, 1.1), 40, 'up', act=[('grow', 'OFF_stack')], ov=[('cap', '1921 → 1929')]),
    P('The highest-ranking woman', 'OFF', face('willebrandt', side=-0.25, d=1.1), ov=[('cap', 'HIGHEST-RANKING WOMAN IN GOVERNMENT')]),
    S('She had worked on more', 'OFF', (1.2, -0.3, 1.5), (0.75, 0.45, 1.25), 40, 'pull', ov=[('big', '2,000+ CASES')]),
    P('She knew every word', 'DESK', desk('law', 55, 'left', 0.4)),
    S('In 1929 she resigned', 'OFF', (-1.5, 0.6, 1.62), (-2.48, 0.6, 1.6), 50, 'push', ov=[('cap', 'RESIGNED · 1929')]),
    S('And soon, her new client', 'OFF', (-1.5, 0.6, 1.62), (-2.48, 0.6, 1.6), 50, 'pull', act=[('swap', 'OFF_door_text')], ov=[('cap', 'NEW CLIENT: THE GRAPE GROWERS')]),
    S('D:d05_neighbor', 'STR', (-3.0, 0.6, 1.65), (-4.3, 3.3, 1.5), 35, 'still', act=[('talk', 'neighbor'), ('turn', 'neighbor', 0.9)]),
    S('D:d06_friend', 'STR', (-5.2, 1.0, 1.6), (-4.0, 3.2, 1.5), 40, 'still', act=[('talk', 'friend')]),
    S('And with her on the team', 'FRM', (-1.4, -1.6, 1.6), (-1.6, 0.8, 1.3), 30, 'right'),
    # ================= CH3
    S('Their product was called', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'push', act=[('hide', 'serviceman')], ov=[('cap', 'VINE-GLO')], dof=0.85),
    S('Not a brick', 'CEL', (-0.35, 0.6, 0.75), (-0.4, 1.6, 0.55), 40, 'pull', ov=[('cap', 'BRICK  vs  5-GALLON KEG')], dof=1.0),
    S('You ordered it', 'STR', (1.8, 1.2, 1.6), (0.9, 4.4, 1.4), 40, 'push', act=[('walk', 'cust_str', (0.9, 3.6), (0.4, 5.0))]),
    S('A man carried the keg', 'CEL', (1.7, 0.4, 1.7), (-1.0, 0.2, 1.2), 30, 'left', act=[('hide_obj', 'CEL_stair_side'), ('walk', 'serviceman', (-1.8, -0.4), (-0.6, 0.9)), ('carry', 'serviceman')]),
    S('Then he kept coming back', 'CEL', (1.9, -0.6, 1.8), (0.9, 2.2, 1.6), 40, 'push', act=[('tex', 'CEL_calendar', 'cal_day1.png')]),
    S('To check on it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'push', act=[('bend', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day1.png')], ov=[('cap', 'DAY 1')]),
    S('To filter it', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'right', act=[('bend', 'serviceman'), ('tex', 'CEL_calendar', 'cal_day2.png')], ov=[('cap', 'DAY 30')]),
    S('To bottle it', 'CEL', (1.2, 0.8, 0.8), (1.0, 1.95, 0.3), 40, 'push', act=[('tex', 'CEL_calendar', 'cal_day3.png')], ov=[('cap', 'DAY 60')], dof=1.2),
    S('After about sixty days', 'CEL', (1.0, 1.5, 1.9), (1.0, 2.23, 1.9), 50, 'push', act=[('tex', 'CEL_calendar', 'cal_day3.png')], ov=[('cap', '60 DAYS')]),
    S('roughly fifteen percent', 'KIT', (-0.02, -0.35, 0.9), (-0.02, 0.0, 0.88), 50, 'push', act=[('show', 'KIT_glass'), ('show', 'KIT_glass2')], ov=[('cap', 'VINE-GLO ≈ 15%   ·   BRICK ≈ 13%')], dof=0.35),
    P('Fruit Industries wanted to launch', 'DESK', desk('map_us', 35, 'push', 0.7), ov=[('cap', 'NEW HAVEN?')]),
    S('Washington said no', 'CAP', (0, -30, 3), (0, 60, 18), 35, 'push', ov=[('stamp', 'stamp_no.png')]),
    P('Cleveland?', 'DESK', desk('map_us', 45, 'left', 0.6), ov=[('cap', 'CLEVELAND?'), ('stamp', 'stamp_no.png')]),
    P('So in November 1930', 'DESK', cal(0)),
    S('they launched in Milwaukee', 'STR', (-6, -12, 2.0), (0, 6, 3), 28, 'push', ov=[('cap', 'MILWAUKEE · 1930')]),
    S('And they did not whisper', 'STR', (4, -3, 1.6), (9, 8, 16), 24, 'up'),
    S('Billboards.', 'STR', (9, -2, 9), (9, 8, 16.5), 35, 'push'),
    P('Full-page newspaper ads', 'DESK', desk('news_vineglo', 40, 'push', 0.6)),
    S('Two glowing glasses', 'STR', (6.5, 1.5, 15.5), (6.5, 8, 16.6), 40, 'push'),
    S('And in huge black letters', 'STR', (11, 1.5, 16.8), (11.2, 8, 17.3), 40, 'right', ov=[('cap', '"LEGAL IN YOUR HOME"')]),
    S('A five-gallon keg', 'STR', (1.4, 3.6, 0.85), (1.3, 4.95, 0.5), 45, 'push', ov=[('cap', '5-GALLON KEG')], dof=1.2),
    S('Ten gallons', 'STR', (2.4, 3.6, 0.85), (2.5, 4.95, 0.5), 45, 'push', ov=[('cap', '10-GALLON KEG')], dof=1.2),
    S('Order it at your local', 'STR', (0.5, 1.0, 1.7), (0.6, 5.8, 2.0), 30, 'push', ov=[('cap', 'SOLD AT DRUGSTORES')]),
    P('D:d07_druggist', 'STR', face('druggist', side=0.3), act=[('talk', 'druggist'), ('arm', 'druggist', 'R', 50)]),
    P('The dry movement was furious', 'DESK', desk('news_vineglo', 50, 'left', 0.45), ov=[('cap', 'DRYS FURIOUS')]),
    S('Someone asked Willebrandt', 'CAP', (-2.8, -12.6, 1.75), (-1.2, -10.0, 1.5), 32, 'push'),
    P('D:d08_willebrandt', 'CAP', face('wb_cap', side=0.3, d=1.1), act=[('talk', 'wb_cap')]),
    S('Of course they were', 'CEL', (-0.2, 0.9, 0.75), (-0.2, 1.7, 0.6), 50, 'push', act=[('hide', 'serviceman')], dof=0.8),
    S('And the head of the Prohibition', 'CAP', (2.6, -13.4, 1.6), (2.0, -10.4, 1.6), 35, 'push', ov=[('cap', 'AMOS W. W. WOODCOCK · PROHIBITION DIRECTOR')]),
    P('He had once said', 'CAP', face('woodcock', side=0.35, d=1.3)),
    P('D:d09_woodcock', 'CAP', face('woodcock', side=0.25, d=1.0), act=[('talk', 'woodcock')]),
    P('Now he said', 'CAP', face('woodcock', side=0.35, d=0.85, mv='pull'), act=[('look', 'woodcock', 0.02, 0)]),
    P('D:d10_woodcock', 'CAP', face('woodcock', side=0.1, d=0.8), act=[('talk', 'woodcock'), ('look', 'woodcock', -0.015, -0.01)], ov=[('cap', '"A QUESTION OF INTENT"')]),
    P('Remember that word', 'DESK', desk('law', 45, 'push', 0.5), ov=[('stamp', 'stamp_intent.png')]),
    P('But first, Vine-Glo had', 'DESK', desk('map_chicago', 40, 'push', 0.6), ov=[('cap', 'CHICAGO')]),
    # ================= CH4
    S('Chicago.', 'CHI', (-6, -20, 6), (0, 40, 14), 24, 'pull'),
    S('Chicago in 1930', 'CHI', (0, -14, 2), (0, 40, 14), 28, 'push', ov=[('cap', 'CHICAGO · 1930')]),
    S('And Al Capone sold alcohol', 'CHI', (4.2, 2.6, 1.5), (3.0, 5.2, 1.7), 40, 'push', ov=[('cap', 'AL CAPONE')]),
    S('The illegal kind', 'CHI', (2, -2, 1.4), (6, 8, 1.2), 35, 'left'),
    S('So when a California company', 'STR', (3.4, 2.0, 1.6), (2.1, 5.7, 1.7), 40, 'push', ov=[('cap', 'VINE-GLO SOLD HERE')]),
    S('at every drugstore', 'STR', (-2.5, -1.5, 2.2), (0.5, 5.5, 2.0), 28, 'right'),
    P('the newspapers reported', 'DESK', desk('news_capone', 40, 'push', 0.6)),
    P('Any druggist who sold', 'STR', face('druggist', side=-0.3), act=[('look', 'druggist', -0.02, 0)]),
    S('would be killed', 'CHI', (3.4, 3.8, 1.75), (3.0, 5.2, 1.85), 50, 'push', dof=1.4),
    S('Fruit Industries answered', 'STR', (7, -4, 1.5), (9, 8, 15), 28, 'up', ov=[('cap', 'NOT BACKING DOWN')]),
    S('They were not backing down', 'STR', (-4, 0.5, 1.6), (1.0, 5.6, 2.5), 30, 'right'),
    S('Was the threat real', 'CHI', (5, 2, 1.6), (3.0, 5.2, 1.6), 40, 'orbit', ov=[('big', '?')]),
    P('Nobody ever proved it', 'DESK', desk('news_capone', 55, 'pull', 0.4), ov=[('cap', 'NEVER PROVEN')]),
    S('Some historians think', 'STR', (2.6, 2.0, 1.6), (0.6, 4.6, 1.5), 35, 'push', ov=[('cap', 'FREE ADVERTISING?')]),
    P('D:d11_customer', 'STR', face('cust_str', side=-0.45), act=[('talk', 'cust_str'), ('smile', 'cust_str')]),
    S('But the real danger', 'CHI', (0, -6, 1.8), (0, 40, 10), 26, 'pull'),
    S('It was coming from Washington', 'CAP', (0, -20, 2.5), (0, 60, 20), 30, 'push'),
    # ================= CH5
    S('By 1931, the joke', 'CAP', (-25, -30, 4), (0, 60, 15), 30, 'right', ov=[('cap', '1931')]),
    S('A government agency was funding', 'FRM', (0.3, -0.25, 1.15), (0.1, 0.05, 0.82), 50, 'push', ov=[('cap', 'GOVERNMENT LOAN')]),
    S('A former Prohibition chief', 'OFF', (-0.8, -1.0, 1.6), (-0.6, 0.9, 1.4), 30, 'left', act=[('swap', 'OFF_door_text')], ov=[('cap', 'THEIR LAWYER')]),
    S('And reporters kept asking', 'CAP', (-3.5, -12.8, 1.7), (0.5, -10.8, 1.5), 30, 'right'),
    P('So in August 1931', 'DESK', cal(1)),
    S('federal agents kicked in a door', 'RAID', (0.6, 1.9, 2.1), (-1.2, -2.48, 1.1), 30, 'still', act=[('door', 'RAID_door', 100)]),
    S('on Fifth Avenue in Manhattan', 'NYC', (-2, -14, 1.8), (6, 40, 20), 26, 'up', ov=[('cap', 'FIFTH AVENUE · MANHATTAN')]),
    S("Vino Sano's sales office", 'NYC', (0, -4, 1.7), (0, 5.8, 3.0), 32, 'push', ov=[('cap', 'VINO SANO SALES CO.')]),
    S('They arrested the manager', 'RAID', (-1.0, -1.7, 1.6), (-0.55, 0.7, 1.4), 35, 'push', act=[('hands_up', 'manager')]),
    S('and two salesmen', 'RAID', (-0.6, -0.6, 1.6), (-1.9, 1.1, 1.4), 35, 'right', act=[('hands_up', 'sales1'), ('hands_up', 'sales2'), ('hands_up', 'manager')]),
    S('And they seized three thousand', 'RAID', (2.2, -1.6, 1.4), (0.6, 1.8, 0.8), 30, 'left', ov=[('count', '3000', 'BRICKS SEIZED')]),
    P('D:d12_agent', 'RAID', face('agent', side=0.35), act=[('talk', 'agent'), ('arm', 'agent', 'R', 80)]),
    P('D:d13_partner', 'RAID', face('partner', side=-0.3), act=[('talk', 'partner')]),
    S("Vino Sano's national manager wired", 'RAID', (-0.95, -0.15, 1.2), (-1.0, 0.25, 0.79), 45, 'push', dof=0.5),
    P('He alone was responsible', 'DESK', desk('telegram', 45, 'push', 0.55)),
    P('If anyone was charged', 'RAID', face('manager', side=0.2), act=[('hands_up', 'manager')]),
    S('Then he asked Willebrandt', 'OFF', (1.2, -0.7, 1.6), (0.2, 0.95, 1.45), 35, 'push', act=[('phone', 'willebrandt')]),
    P('D:d14_willebrandt', 'OFF', face('willebrandt', side=0.3, d=1.0), act=[('talk', 'willebrandt'), ('phone', 'willebrandt')]),
    S("The lawyer for America's biggest", 'OFF', (1.8, -2.0, 1.6), (-0.2, 1.0, 1.2), 28, 'pull', ov=[('cap', 'COUNSEL · FRUIT INDUSTRIES')]),
    P("didn't take Prohibition cases", 'OFF', face('willebrandt', side=-0.2, d=0.9)),
    S('But a raid only takes bricks', 'RAID', (1.8, -2.2, 1.7), (-0.2, 1.8, 0.7), 28, 'push', act=[('empty', 'RAID_stacks')]),
    P("It doesn't kill the idea", 'KIT', brick(0.0, 0.05, 40, 'pull')),
    S('That took a judge', 'CRT', (0, -2.4, 2.0), (0, 2.8, 2.2), 30, 'push'),
    # ================= CH6
    S('October 1931. Kansas City', 'CRT', (3.5, -3.6, 2.4), (0, 2.6, 1.4), 26, 'left', ov=[('cap', 'KANSAS CITY · OCTOBER 1931')]),
    S('Another grape company, Ukiah', 'CRT', (-3.2, 2.3, 1.6), (-1.65, 0.95, 1.35), 35, 'push', ov=[('cap', 'UKIAH GRAPE PRODUCTS CO.')]),
    S('was on trial for', 'CRT', (-2.9, 2.5, 1.5), (-1.6, 0.95, 1.45), 35, 'push'),
    S('Juice sold unfermented', 'CRT', (0.5, -0.6, 1.4), (0.85, 0.6, 1.05), 40, 'push', ov=[('cap', '"UNFERMENTED"')], dof=1.25),
    S('Salesmen promising', 'CRT', (-3.0, 1.9, 1.55), (-1.9, 0.95, 1.45), 40, 'right', ov=[('cap', 'PROMISED: "PRE-WAR WINE"')]),
    S('Men visiting homes', 'CEL', (-0.9, -1.3, 1.55), (0.4, 1.2, 1.0), 35, 'push', act=[('bend', 'serviceman')], ov=[('cap', '"SERVICE" VISITS')]),
    P('Judge Merrill Otis', 'CRT', face('judge', side=0.2, d=1.6), ov=[('cap', 'JUDGE MERRILL E. OTIS')]),
    S("didn't care what the label", 'CRT', (0.6, -0.3, 1.35), (0.85, 0.6, 1.05), 45, 'push', dof=0.95),
    S('He looked at the result', 'CRT', (0.7, -1.2, 1.6), (1.52, 0.65, 1.0), 40, 'push', dof=1.1),
    P('If your whole business', 'CRT', face('judge', side=-0.25, d=1.8)),
    S('then you meant to make wine', 'CRT', (0.75, 1.55, 2.05), (0.4, 2.45, 1.9), 45, 'still', act=[('gavel', 'CRT_gavel')], dof=0.95),
    P('Intent.', 'DESK', desk('law', 50, 'push', 0.5), ov=[('stamp', 'stamp_intent.png')]),
    S('Proven by what was in the bottle', 'CRT', (1.1, -0.6, 1.35), (1.52, 0.65, 1.0), 50, 'push', dof=0.85),
    P('Fruit Industries read the ruling', 'DESK', desk('news_ruling', 40, 'push', 0.6)),
    S('A month later, it announced', 'CEL', (-0.15, 0.85, 0.65), (-0.2, 1.7, 0.6), 45, 'pull', act=[('hide', 'serviceman')], ov=[('stamp', 'stamp_discontinued.png')], dof=0.85),
    S('no longer sell', 'STR', (4.3, 1.2, 1.7), (2.1, 5.74, 1.6), 35, 'push', act=[('hide_obj_mid', 'STR_soldhere')], ov=[('cap', 'NO MORE VINE-GLO')]),
    S('Its other concentrates stayed', 'STR', (1.8, 2.6, 1.0), (1.9, 4.95, 0.6), 35, 'right', dof=2.0),
    P('For "soft drinks," as usual', 'STR', face('druggist', side=0.3), act=[('shrug', 'druggist')], ov=[('cap', '"FOR SOFT DRINKS"')]),
    S('Totally different product', 'VIN', (4.8, -6.4, 1.5), (6.0, -2.4, 0.7), 35, 'push', ov=[('cap', 'SAME GRAPES')], dof=1.3),
    # ================= ENDING
    P('Two years later', 'KIT', brick(0.1, 0.1, 35, 'pull')),
    P('On December fifth', 'DESK', cal(2), ov=[('cap', 'DECEMBER 5, 1933')]),
    P('Prohibition ended', 'DESK', desk('news_repeal', 40, 'push', 0.6)),
    S('Wine was legal again', 'KIT', (-0.3, -0.5, 1.45), (0.15, 0.9, 1.3), 35, 'push', act=[('show', 'KIT_glass'), ('toast', 'customer'), ('smile', 'customer')]),
    P('But for more than a decade', 'KIT', brick(0.08, 0.06, 35, 'push')),
    S('If the label says juice', 'KIT', (0.05, -0.12, 0.84), (0.05, 0.2, 0.81), 75, 'push', ov=[('cap', 'JUICE?')], dof=0.32),
    S('It worked on customers', 'KIT', (0.6, -0.4, 1.6), (0.15, 1.0, 1.55), 35, 'push', act=[('smile', 'customer')]),
    S('It worked on billboards', 'STR', (9, -2, 9), (9, 8, 16.5), 32, 'pull'),
    S('It even worked on a government loan', 'FRM', (0.1, -0.35, 1.3), (0.1, 0.05, 0.82), 40, 'pull', ov=[('big', '$1,300,000')]),
    P('It stopped working the moment', 'CRT', face('judge', side=0.0, d=1.7)),
    P('and looked inside the bottle', 'KIT', brick(0.0, 0.0, 60, 'push'), ov=[('stamp', 'stamp_recipe.png')]),
    S('Eighty years later', 'DESK', (0.0, -1.2, 2.6), (0.0, 0.0, 0.79), 28, 'pull', ov=[('end', 'WATCH NEXT: THE MAN WHO SOLD BANNED LIGHT BULBS AS HEATERS')]),
]
