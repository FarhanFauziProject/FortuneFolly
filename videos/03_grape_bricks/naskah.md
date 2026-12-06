# They Banned Wine, So California Sold It as a Brick (naskah v4 — revisi audit luar 79/100)

Format sama dengan v2: narasi = teks biasa (tag ElevenLabs v3), dialog = `>> TOKOH:`, `LAYAR:` = wajib tampil.
Target 5:15–5:45. Fakta: riset.md (semua kalimat di bawah sudah dicek ke riset; tidak ada fakta baru).
Tokoh nyata (Willebrandt, Woodcock) hanya mengucapkan kalimat yang tercatat di TIME 1930–31.
Dialog penjual/pelanggan/agen/apoteker = dramatisasi tokoh umum, bukan kutipan sejarah.

Koreksi fakta saat menyusun v3: "more than two thousand cases" (v2) dihapus — angka itu dari masa Willebrandt jadi public defender di Los Angeles, bukan kasus Prohibition. "kicked in the door" diganti "raided" (TIME hanya menyebut penggerebekan). Gelas di iklan Vine-Glo: merah dan kuning (TIME), bukan disebut wine.

Koreksi v4 (perintah revisi 79/100), audio diedit tanpa membuat ulang narasi panjang (tools/vo_edit_v4.py):
- Hook tidak lagi membocorkan twist pengacara (kalimat Willebrandt di hook dibuang; twist tetap di 1:49).
- "And nobody came to check..." (klaim absolut) diganti fakta hukum: Volstead Act Title II §25 melarang surat geledah
  rumah pribadi kecuali dipakai untuk menjual minuman keras (dikutip di United States v. Berkeness, 275 U.S. 149, 1927).
- "The company asked Willebrandt" -> "Vino Sano asked Willebrandt" (tiga perusahaan dibedakan jelas).
- Kutipan Willebrandt tanpa kata karangan: "Sorry, but" dibuang; tinggal "I never take Prohibition cases" (TIME 1931).
Perubahan dari v2:
- 15 detik pertama = lelucon yang diperagakan (penjual menunjuk "peringatan", pelanggan paham, langsung wine dituang),
  lalu satu kalimat yang menanam semua taruhan.
- Pertanyaan inti ditanam di 0:35: semua orang tahu, tapi membuktikannya di pengadilan lain cerita. Dibayar di sidang.
- Bab Farm Board/Fruit Industries dipadatkan dari ~60 dtk ke ~35 dtk. Vino Sano (bata) dan Fruit Industries/Vine-Glo
  (tong) dipisah jelas: "a different, much bigger company".
- Willebrandt jadi plot twist dengan match cut (jaksa → pengacara), bukan biografi.
- Rekap "By 1931 the joke..." dibuang; langsung ke razia dengan taruhan yang jelas.
- Ending ≤ 20 dtk setelah payoff, langsung ke video Heatball.

---

## HOOK (0:00–0:35)

>> SALESMAN: [conspiratorial] Whatever you do... don't turn this into wine.
LAYAR: close-up bata Vino Sano, penjual mengetuk kata "WARNING" di label.

>> CUSTOMER: [deadpan] Of course not.
LAYAR: pelanggan melirik ke kamera; penjual mengedip. Potong langsung ke wine dituang ke gelas (SFX gabus + tuang).

[mischievously] This was a real product, sold in America while wine was illegal. A block of pressed grapes... with a warning on the box.
LAYAR: bata di atas meja, empat larangan muncul satu-satu (galon air, gula, kocok, 3 minggu).

Don't dissolve it in a gallon of water. Don't add sugar. Don't shake it every day. And don't pour it off after three weeks... because then you'd have wine.
LAYAR: tiap larangan dicap "NO"; di akhir, toples berubah jadi gelas wine, teks "≈13% ALCOHOL".

[curious] Within a few years, this trick was on billboards. And the United States government had lent the industry one point three million dollars.
LAYAR: billboard Vine-Glo, lalu cek "$1,300,000 — FEDERAL FARM BOARD" (twist pengacara disimpan untuk 1:49).

[pause] Everyone knew what customers were doing with it. Proving it in court... was a different story.
LAYAR: label bata disorot senter; tanda tanya kecil di atas palu hakim.

## THE LOOPHOLE (0:35–1:20)

In 1920, America banned the sale of alcohol. But the law had a soft spot. Families could still make "non-intoxicating" fruit juice... at home, for their own use.
LAYAR: Capitol + "PROHIBITION 1920–1933"; halaman undang-undang, kalimat Section 29 menyala.

[knowingly] And unless liquor was being sold there, agents couldn't even get a warrant to search a home.
LAYAR: halaman undang-undang, kalimat §25 menyala: "NO SEARCH WARRANT SHALL ISSUE TO SEARCH ANY PRIVATE DWELLING"; pintu ruang bawah tanah tertutup.

So a California company called Vino Sano pressed grapes into solid bricks. The size of a pound of butter. Two dollars each.
LAYAR: bata di samping sebongkah mentega 1 pon; label "$2"; bata pindah tangan, kasir berbunyi.

The flavors were printed right on the box. Port. Sherry. Burgundy. Muscatel.
LAYAR: empat bata dicap rasa, cepat bergantian.

In 1927, federal inspectors seized more than a thousand cases. [pause] Not for making wine... for the label. It promised vitamins. It promised to fight "old age germs."
LAYAR: "1,122 CASES" di tumpukan dus; label membesar, klaim dicoret satu-satu.

>> INSPECTOR: Old age germs?
>> CLERK: [shrugging] It's on the box.

[mischievously] So Vino Sano fixed the label... and kept selling bricks.

## THE BIG MONEY (1:20–2:20)

And a different, much bigger company was paying attention.

California had planted too many grapes, and prices were collapsing. So in 1929, seven grape co-ops merged into one giant: Fruit Industries.
LAYAR: grafik harga naik lalu jatuh; tujuh peti bergabung jadi gudang "FRUIT INDUSTRIES".

Then the federal government stepped in to rescue farmers. President Hoover's new Farm Board lent Fruit Industries one point three million dollars.
LAYAR: cek "$1,300,000" berpindah dari meja Farm Board ke tangan petani anggur.

[pause] But their smartest move wasn't the money. It was the lawyer.
LAYAR: pintu kantor terbuka, nama di kaca belum terlihat.

For eight years, Mabel Walker Willebrandt had led the government's Prohibition cases at the Justice Department. She argued them all the way to the Supreme Court. The highest-ranking woman in the federal government.
LAYAR: Willebrandt di meja jaksa, tumpukan berkas naik; caption "PROHIBITION PROSECUTOR, 1921–1929", lalu "U.S. SUPREME COURT".

[pause] In 1929 she resigned... and went to work for the grape growers.
LAYAR: MATCH CUT: Willebrandt yang sama, meja yang sama, papan nama berubah jadi "COUNSEL — FRUIT INDUSTRIES"; tong anggur di belakangnya.

>> NEIGHBOR: Isn't that the Prohibition lady?
>> FRIEND: Was.

## LEGAL IN YOUR HOME (2:20–3:20)

Their product was Vine-Glo. Not a brick. A keg of grape concentrate.
LAYAR: bata kecil di samping tong 5 galon.

You ordered it, and a man carried the keg into your cellar. Then he kept coming back. To check on it. To filter it. To bottle it.
LAYAR: agen yang sama masuk tiga kali, kalender di dinding maju.

After about sixty days, it was roughly fifteen percent alcohol.
LAYAR: gelas Vine-Glo "15%" di samping gelas bata "13%".

They weren't selling grape juice. They were selling what everyone knew grape juice could become.

In November 1930 they launched in Milwaukee, and they did not whisper. Billboards. Full-page ads. Two glowing glasses, one red, one gold. And in huge black letters: "legal in your home."
LAYAR: billboard raksasa; iklan dibangun ulang, "legal in your home" ditebalkan.

A five-gallon keg, fourteen seventy-five. Order it at your local drugstore.
LAYAR: tong + "$14.75"; etalase apotek dengan emblem Vine-Glo; kasir berbunyi.

>> DRUGGIST: Vine-Glo? Sign here. We deliver.

The dry movement was furious. Someone asked Willebrandt about those big wine kegs.

>> WILLEBRANDT: They're grape juice kegs.

[sarcastic] Of course they were.

Even the head of the Prohibition Bureau couldn't give a straight answer.

>> WOODCOCK: It is all a question of intent.

[pause] Remember that word. Intent.
LAYAR: kata "INTENT" dicap di layar, lalu menyusut ke pojok dan tetap di sana.

## DANGER (3:20–4:15)

Then the newspapers reported a threat... from Chicago.
LAYAR: suasana berubah: malam, kamera rendah, siluet di depan lampu jalan, musik tegang.

Al Capone sold alcohol. The illegal kind. And according to press reports, any Chicago druggist who sold Vine-Glo would be killed.
LAYAR: siluet Capone (tanpa wajah), headline "REPORTED CAPONE THREAT".

Fruit Industries answered in public: they were not backing down. [pause] Was the threat real? Nobody ever proved it. Some historians think it was the best free advertising Vine-Glo ever got.

>> CUSTOMER: If Capone hates it... it must be good.

But the real danger wasn't coming from Chicago. It was coming from Washington.

In August 1931, federal agents raided Vino Sano's sales office on Fifth Avenue in Manhattan. They arrested the manager and two salesmen, and seized three thousand bricks.
LAYAR: pintu terbuka keras (SFX), agen masuk, tangan terangkat; angka bata naik ke "3,000".

>> AGENT: [sniffing] Smells like grape juice.
>> PARTNER: That's the problem.

Vino Sano asked Willebrandt to defend its salesmen.

>> WILLEBRANDT: I never take Prohibition cases.

[pause] [sarcastic] The lawyer for America's biggest wine-kit company... didn't take Prohibition cases.

## INTENT (4:15–5:10)

But a raid only takes bricks. It doesn't kill the idea. That took a judge.
LAYAR: ruang sidang wide, lampu hangat dari jendela tinggi, bayangan panjang.

October 1931, Kansas City. Another grape company, Ukiah Grape Products, was on trial for the same trick. Juice sold unfermented. Salesmen promising it would taste like pre-war wine. Men visiting homes to "service" the barrels.
LAYAR: hakim dari sudut rendah; meja bukti: tong, botol, buku servis; terdakwa gelisah.

Judge Merrill Otis didn't care what the label said. He looked at the result.
LAYAR: tangan hakim menutup label tong; diam sejenak (musik berhenti).

[slowly] If your whole business only works when the juice becomes wine... then you meant to make wine.
LAYAR: kata "INTENT" dari pojok kembali besar di tengah; palu turun.

Fruit Industries read the ruling and saw itself. A month later, it stopped selling Vine-Glo.
LAYAR: stempel "DISCONTINUED" di tong Vine-Glo.

## ENDING (5:10–5:30)

Two years later, Prohibition ended, and wine was legal again. [pause] But for more than a decade, an industry ran on one idea: if the label says juice, it's juice.
LAYAR: kalender "DEC 5, 1933"; bata dari frame pertama, "WARNING" berubah jadi "RECIPE".

[warm] Eighty years later, a man in Germany pulled almost the same trick... with banned light bulbs. That story's right here.
LAYAR: kartu video Heatball di layar akhir.
