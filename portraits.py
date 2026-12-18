"""Resmî öğrenci/personel kimlik fotoğrafı (vesikalık) SVG üreticisi.

Her öğrenci ve personel için deterministik, cinsiyetine uygun, farklı saç/kıyafet/ten/gözlük
özelliklerine sahip stüdyo vesikalık portreler üretir ve static/avatars/ altına kaydeder.
"""
import hashlib
import os

BG_PAL = [
    ("#eef2f7", "#dce4ef"),
    ("#f1eff7", "#e2dced"),
    ("#eef4f4", "#dce7e7"),
    ("#f5f0f2", "#e7dce1"),
    ("#edf1f8", "#d9e2f0"),
]

SKIN_PAL = [
    ("#fce5d4", "#ecc7ae", "#e0b091"),
    ("#f7d9c0", "#e6ba9b", "#d6a07d"),
    ("#f0cba8", "#ddae85", "#ca9368"),
    ("#e7bc96", "#d29e74", "#bd855a"),
    ("#f9e1cc", "#e8c2a4", "#d6a887"),
    ("#ebd0b3", "#d7b390", "#c29972"),
]

HAIR_PAL = [
    ("#261c18", "#3d2f28"),  # koyu kestane/siyah
    ("#3c261b", "#563829"),  # kestane
    ("#523322", "#6e4630"),  # açık kahve
    ("#1c1a1d", "#333036"),  # siyah
    ("#6b3b24", "#8a4f32"),  # kızıl kestane
    ("#87633e", "#a88054"),  # koyu kumral
    ("#462d20", "#614130"),  # çikolata
]

CLOTHES_K = [
    ("#48395c", "#ffffff"),  # mürdüm ceket + beyaz bluz
    ("#8f3f65", "#fff4f8"),  # gül kurusu ceket
    ("#2d4766", "#f4f7fb"),  # lacivert gömlek/ceket
    ("#5a4e73", "#f7f3ff"),  # koyu lavanta
    ("#3f615b", "#f1f8f6"),  # adaçayı yeşili
    ("#734254", "#fff5f7"),  # bordo bluz
    ("#3d4f6b", "#ffffff"),  # antrasit mavi
    ("#6e5068", "#fdf4f9"),  # erik
]

CLOTHES_E = [
    ("#283b56", "#f4f7fb"),  # lacivert ceket + gömlek
    ("#384354", "#ffffff"),  # füme ceket
    ("#2f4f4f", "#f2f8f8"),  # koyu petrol
    ("#3e384f", "#f6f4fa"),  # koyu arduvaz
    ("#4a3b38", "#faf6f5"),  # koyu kahve kazak/ceket
    ("#2d4766", "#e8eff7"),  # mavi gömlek
]

HIJAB_PAL = [
    ("#b86b8d", "#9c5373"),  # gül kurusu şal
    ("#7c6ca3", "#64548a"),  # lavanta şal
    ("#5b7a8c", "#476273"),  # taş mavi şal
    ("#9c7b6e", "#806154"),  # sıcak vizon şal
]


def _pick(seq, h, shift):
    return seq[(h >> shift) % len(seq)]


def portre_svg(anahtar, cinsiyet="K", yas_olgun=False):
    h = int(hashlib.sha256(str(anahtar).encode("utf-8")).hexdigest(), 16)
    bg1, bg2 = _pick(BG_PAL, h, 0)
    skin, skin_s, skin_d = _pick(SKIN_PAL, h, 4)
    hair, hair_hi = _pick(HAIR_PAL, h, 8)
    if yas_olgun and cinsiyet == "E":
        hair, hair_hi = ("#3a3840", "#686570")  # kırçıllı akademisyen saçı
    top_c, inner_c = _pick(CLOTHES_K if cinsiyet == "K" else CLOTHES_E, h, 12)
    gozluk = ((h >> 18) % 4 == 0) or (yas_olgun and cinsiyet == "E")
    hijab = (cinsiyet == "K") and not yas_olgun and ((h >> 22) % 5 == 0)
    sakal = (cinsiyet == "E") and (((h >> 20) % 3 == 0) or yas_olgun)
    sac_stil = (h >> 25) % 4
    gid = f"g{(h & 0xFFFFF):x}"

    back_hair = ""
    front_hair = ""
    head_extra = ""
    clothes_extra = ""

    if cinsiyet == "K":
        if hijab:
            hj1, hj2 = _pick(HIJAB_PAL, h, 28)
            back_hair = (
                f'<path d="M40,126 C38,60 56,34 90,34 C124,34 142,60 140,126 '
                f'C140,152 130,174 126,184 L54,184 C50,174 40,152 40,126 Z" fill="{hj1}"/>'
                f'<path d="M48,136 C56,162 72,174 90,174 C108,174 124,162 132,136 '
                f'C126,160 112,186 90,188 C68,186 54,160 48,136 Z" fill="{hj2}" opacity=".55"/>'
            )
            front_hair = (
                f'<path d="M51,92 C52,58 68,46 90,46 C112,46 128,58 129,92 '
                f'C126,64 110,54 90,54 C70,54 54,64 51,92 Z" fill="{hj2}"/>'
            )
        else:
            if sac_stil == 0:  # uzun dalgalı
                back_hair = (
                    f'<path d="M42,102 C36,52 58,30 90,30 C122,30 144,52 138,102 '
                    f'C146,136 144,166 132,188 L48,188 C36,166 34,136 42,102 Z" fill="{hair}"/>'
                )
                front_hair = (
                    f'<path d="M50,92 C48,54 66,38 90,38 C114,38 132,54 130,92 '
                    f'C122,68 106,58 92,58 C78,58 66,70 50,92 Z" fill="{hair}"/>'
                    f'<path d="M62,56 C76,46 102,46 116,56" stroke="{hair_hi}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>'
                )
            elif sac_stil == 1:  # omuz hizası düz küt (bob)
                back_hair = (
                    f'<path d="M44,96 C42,50 60,32 90,32 C120,32 138,50 136,96 '
                    f'C139,128 134,152 124,164 L56,164 C46,152 41,128 44,96 Z" fill="{hair}"/>'
                )
                front_hair = (
                    f'<path d="M51,88 C52,52 68,40 90,40 C112,40 128,52 129,88 '
                    f'C118,64 102,60 88,58 C72,62 60,70 51,88 Z" fill="{hair}"/>'
                )
            elif sac_stil == 2:  # şık topuz
                back_hair = (
                    f'<circle cx="90" cy="34" r="21" fill="{hair}"/>'
                    f'<circle cx="90" cy="30" r="14" fill="{hair_hi}" opacity=".28"/>'
                    f'<path d="M48,96 C48,52 64,38 90,38 C116,38 132,52 132,96 Z" fill="{hair}"/>'
                )
                front_hair = (
                    f'<path d="M52,92 C54,54 68,44 90,44 C112,44 126,54 128,92 '
                    f'C118,66 106,58 90,56 C74,58 62,66 52,92 Z" fill="{hair}"/>'
                )
            else:  # yan ayrımlı uzun düz
                back_hair = (
                    f'<path d="M44,104 C40,54 58,32 90,32 C122,32 140,54 136,104 '
                    f'L140,186 L40,186 Z" fill="{hair}"/>'
                )
                front_hair = (
                    f'<path d="M50,94 C50,52 68,39 92,39 C114,39 130,54 130,94 '
                    f'C120,72 110,60 98,56 C82,66 64,74 50,94 Z" fill="{hair}"/>'
                )
        # V yaka bluz/ceket
        clothes_extra = (
            f'<path d="M68,162 L90,192 L112,162 L106,158 L90,178 L74,158 Z" fill="{inner_c}"/>'
        )
    else:
        # Erkek saç stilleri
        if sac_stil == 0:  # klasik yan ayrım
            front_hair = (
                f'<path d="M51,92 C48,56 64,38 90,38 C116,38 132,56 129,92 '
                f'C126,72 116,62 102,60 C84,58 68,66 55,76 L51,92 Z" fill="{hair}"/>'
                f'<path d="M64,52 C78,44 102,44 114,52" stroke="{hair_hi}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".5"/>'
            )
        elif sac_stil == 1:  # kısa modern kesim
            front_hair = (
                f'<path d="M52,88 C50,54 66,40 90,40 C114,40 130,54 128,88 '
                f'C124,66 112,58 90,58 C68,58 56,66 52,88 Z" fill="{hair}"/>'
            )
        elif sac_stil == 2:  # dalgalı üst
            front_hair = (
                f'<path d="M50,92 C46,56 60,34 90,35 C120,36 134,56 130,92 '
                f'C124,70 112,62 96,60 C78,60 62,68 50,92 Z" fill="{hair}"/>'
                f'<path d="M60,50 Q75,40 90,48 T118,50" stroke="{hair_hi}" stroke-width="3.5" fill="none" stroke-linecap="round" opacity=".55"/>'
            )
        else:  # geriye taralı
            front_hair = (
                f'<path d="M52,90 C50,52 66,36 90,36 C114,36 130,52 128,90 '
                f'C122,66 108,54 90,54 C72,54 58,66 52,90 Z" fill="{hair}"/>'
            )
        # Gömlek yakası + ceket
        clothes_extra = (
            f'<polygon points="69,161 90,192 111,161 102,157 90,174 78,157" fill="{inner_c}"/>'
            f'<polygon points="73,160 88,184 82,190 66,166" fill="#ffffff" opacity=".88"/>'
            f'<polygon points="107,160 92,184 98,190 114,166" fill="#ffffff" opacity=".88"/>'
        )
        if sakal:
            head_extra += (
                f'<path d="M56,112 C56,134 71,150 90,150 C109,150 124,134 124,112 '
                f'C121,126 108,136 90,136 C72,136 59,126 56,112 Z" fill="{hair}" opacity=".26"/>'
                f'<path d="M77,128 Q90,124 103,128 Q90,133 77,128 Z" fill="{hair}" opacity=".22"/>'
            )

    # Kulaklar (başörtüsüzse görünür)
    ears = "" if hijab else (
        f'<ellipse cx="52" cy="106" rx="6" ry="10" fill="{skin_s}"/>'
        f'<ellipse cx="128" cy="106" rx="6" ry="10" fill="{skin_s}"/>'
    )
    if cinsiyet == "K" and not hijab:
        ears += (
            f'<circle cx="52" cy="116" r="2.2" fill="#f3d285"/>'
            f'<circle cx="128" cy="116" r="2.2" fill="#f3d285"/>'
        )

    # Gözlük
    glasses_svg = ""
    if gozluk:
        gc = "#4b3b52" if cinsiyet == "K" else "#2e3542"
        glasses_svg = (
            f'<g fill="rgba(255,255,255,.16)" stroke="{gc}" stroke-width="2.1">'
            f'<rect x="61" y="94" width="24" height="17" rx="7"/>'
            f'<rect x="95" y="94" width="24" height="17" rx="7"/>'
            f'<path d="M85,101 Q90,99 95,101" fill="none"/>'
            f'<line x1="54" y1="100" x2="61" y2="100"/>'
            f'<line x1="119" y1="100" x2="126" y2="100"/>'
            f'</g>'
        )

    # Ağız & yanak
    mouth_c = "#c46d7a" if cinsiyet == "K" else "#a56d63"
    blush = '<ellipse cx="67" cy="116" rx="8" ry="4.5" fill="#e98ea4" opacity=".22"/><ellipse cx="113" cy="116" rx="8" ry="4.5" fill="#e98ea4" opacity=".22"/>' if cinsiyet == "K" else ""
    brow_w = "2.2" if cinsiyet == "K" else "3.1"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 220" role="img" aria-label="Kimlik fotoğrafı">
  <defs>
    <radialGradient id="{gid}_bg" cx="50%" cy="38%" r="68%">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </radialGradient>
    <linearGradient id="{gid}_face" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{skin}"/>
      <stop offset="100%" stop-color="{skin_s}"/>
    </linearGradient>
    <linearGradient id="{gid}_top" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{top_c}"/>
      <stop offset="100%" stop-color="#1e1924" stop-opacity=".92"/>
    </linearGradient>
  </defs>
  <rect width="180" height="220" fill="url(#{gid}_bg)"/>
  {back_hair}
  <path d="M22,220 C24,182 48,162 72,159 L108,159 C132,162 156,182 158,220 Z" fill="{top_c}"/>
  <path d="M22,220 C24,182 48,162 72,159 L108,159 C132,162 156,182 158,220 Z" fill="url(#{gid}_top)" opacity=".18"/>
  {clothes_extra}
  <rect x="76" y="138" width="28" height="28" rx="11" fill="{skin_s}"/>
  <ellipse cx="90" cy="146" rx="14" ry="7" fill="{skin_d}" opacity=".35"/>
  {ears}
  <path d="M54,98 C54,66 68,48 90,48 C112,48 126,66 126,98 C126,126 111,148 90,148 C69,148 54,126 54,98 Z" fill="url(#{gid}_face)"/>
  {head_extra}
  {blush}
  <path d="M64,92 Q73,88 82,91" stroke="{hair}" stroke-width="{brow_w}" fill="none" stroke-linecap="round"/>
  <path d="M98,91 Q107,88 116,92" stroke="{hair}" stroke-width="{brow_w}" fill="none" stroke-linecap="round"/>
  <ellipse cx="73" cy="102" rx="4.2" ry="4.4" fill="#2c2228"/>
  <ellipse cx="107" cy="102" rx="4.2" ry="4.4" fill="#2c2228"/>
  <circle cx="74.6" cy="100.5" r="1.4" fill="#fff"/>
  <circle cx="108.6" cy="100.5" r="1.4" fill="#fff"/>
  <path d="M90,101 L88,114 Q90,117 93,115" stroke="{skin_d}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <path d="M79,126 Q90,133 101,126" stroke="{mouth_c}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  {front_hair}
  {glasses_svg}
</svg>'''


def dosyalari_uret(klasor, kisiler):
    """kisiler: [(dosya_kodu, cinsiyet, yas_olgun), ...]"""
    os.makedirs(klasor, exist_ok=True)
    for kod, cins, olgun in kisiler:
        yol = os.path.join(klasor, f"{kod}.svg")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(portre_svg(kod, cins, olgun))
