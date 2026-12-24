#!/usr/bin/env python3
"""KUZEY markasını temiz bir RustDesk kaynak ağacına uygular.

Her değişiklik kaynakta beklenen metni arar. Metin yoksa ya da sayısı farklıysa
hiçbir dosya yazılmaz ve hata verilir; yani yeni bir RustDesk sürümüne zorla yama yapılmaz.
Kullanım: uygula.py KAYNAK --profil destek|musteri [--sunucu A --anahtar K --kaynak-adresi URL]
"""
import argparse, json, re, shutil, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
MARKA = KIT / "marka"


class Yama:
    def __init__(self, kok):
        self.kok, self.metin, self.hata = Path(kok), {}, []

    def degistir(self, yol, eski, yeni, adet=1):
        f = self.kok / yol
        if yol not in self.metin:
            if not f.is_file():
                self.hata.append(f"{yol}: dosya yok")
                return
            self.metin[yol] = f.read_bytes().decode("utf-8")
        t = self.metin[yol]
        nl = "\r\n" if "\r\n" in t else "\n"
        eski, yeni = eski.replace("\n", nl), yeni.replace("\n", nl)
        n = t.count(eski)
        if n != adet:
            self.hata.append(f"{yol}: {n} kez bulundu, {adet} bekleniyordu: {eski[:70]!r}")
            return
        self.metin[yol] = t.replace(eski, yeni)

    def yaz(self):
        if self.hata:
            sys.exit("Marka uygulanamadı, hiçbir dosya değiştirilmedi:\n- " + "\n- ".join(self.hata))
        for yol, t in self.metin.items():
            (self.kok / yol).write_bytes(t.encode("utf-8"))


def istemci_ayarlari(m, profil, sunucu, anahtar):
    p = m["profiller"][profil]
    varsayilan = {"lang": "tr", "verification-method": "use-temporary-password"}
    zorunlu = {}
    if sunucu:
        zorunlu.update({"custom-rendezvous-server": sunucu, "key": anahtar})
    d = {"app-name": p["uygulama_adi"]}
    if profil == "musteri":
        # Müşteri sürümü yalnızca destek alır; her bağlantı ekrandan onaylanır.
        d.update({"conn-type": "incoming", "disable-installation": "Y"})
        zorunlu.update({"approve-mode": "click", "verification-method": "use-temporary-password"})
    d["default-settings"], d["override-settings"] = varsayilan, zorunlu
    return d


def main():
    a = argparse.ArgumentParser()
    a.add_argument("kaynak")
    a.add_argument("--profil", choices=["destek", "musteri"], required=True)
    a.add_argument("--sunucu", default="")
    a.add_argument("--anahtar", default="")
    a.add_argument("--kaynak-adresi", default="")
    a.add_argument("--rustdesk-surumu", default="")
    o = a.parse_args()
    m = json.loads((MARKA / "marka.json").read_text(encoding="utf-8"))
    sunucu = (o.sunucu or m["sunucu"]["adres"]).strip()
    anahtar = (o.anahtar or m["sunucu"]["anahtar"]).strip()
    adres = (o.kaynak_adresi or m["kaynak_kodu_adresi"]).strip()
    if bool(sunucu) != bool(anahtar):
        sys.exit("Sunucu adresi ve anahtarı birlikte verilmeli.")
    if sunucu and not re.fullmatch(r"[A-Za-z0-9.\-]+(:\d+)?", sunucu):
        sys.exit("Sunucu adresi geçersiz.")
    if anahtar and not re.fullmatch(r"[A-Za-z0-9+/]{43}=", anahtar):
        sys.exit("Sunucu anahtarı geçersiz (id_ed25519.pub içeriği olmalı).")
    if adres and not re.fullmatch(r"https://[A-Za-z0-9./_\-]+", adres):
        sys.exit("Kaynak kodu adresi geçersiz.")
    taban = o.rustdesk_surumu or m["rustdesk_surumu"]
    if not re.fullmatch(r"\d+(\.\d+)+", taban):
        sys.exit("RustDesk sürümü geçersiz.")
    renk = m["vurgu_rengi"].upper()
    if not re.fullmatch(r"[0-9A-F]{6}", renk):
        sys.exit("Vurgu rengi geçersiz.")
    p = m["profiller"][o.profil]
    if not re.fullmatch(r"[A-Za-z0-9\-]+", p["uygulama_adi"]):
        sys.exit("Uygulama adı yalnızca harf, rakam ve tire içerebilir.")

    y = Yama(o.kaynak)
    # 1. Gömülü istemci ayarları (ad, dil, profil, sunucu)
    y.degistir("src/common.rs", "pub fn load_custom_client() {\n",
               "pub fn load_custom_client() {\n"
               "    // KUZEY: settings compiled into this build.\n"
               "    apply_custom_client(include_bytes!(\"../kuzey_client.json\"));\n")
    y.degistir("src/common.rs",
               "        log::error!(\"Failed to dec custom client config\");\n        return;\n    };\n",
               "        log::error!(\"Failed to dec custom client config\");\n        return;\n    };\n"
               "    apply_custom_client(&data);\n}\n\n"
               "fn apply_custom_client(data: &[u8]) {\n")
    y.degistir("src/common.rs",
               "serde_json::from_slice::<std::collections::HashMap<String, serde_json::Value>>(&data)\n    else {\n        log::error!(\"Failed to parse custom client config\");",
               "serde_json::from_slice::<std::collections::HashMap<String, serde_json::Value>>(data)\n    else {\n        log::error!(\"Failed to parse custom client config\");")
    # 2. Windows dosya özellikleri. RustDesk telif satırları olduğu gibi kalır.
    for f in ("Cargo.toml", "libs/portable/Cargo.toml"):
        y.degistir(f, 'ProductName = "RustDesk"', f'ProductName = "{p["aciklama"]}"')
        y.degistir(f, 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{p["aciklama"]}"')
        y.degistir(f, 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{p["uygulama_adi"]}.exe"')
    rc = "flutter/windows/runner/Runner.rc"
    y.degistir(rc, '"FileDescription", "RustDesk Remote Desktop"', f'"FileDescription", "{p["aciklama"]}"')
    y.degistir(rc, '"ProductName", "RustDesk"', f'"ProductName", "{p["aciklama"]}"')
    y.degistir(rc, '"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{p["uygulama_adi"]}.exe"')
    # 3. Renk
    c = "flutter/lib/common.dart"
    y.degistir(c, "accent = Color(0xFF0071FF)", f"accent = Color(0xFF{renk})")
    y.degistir(c, "accent50 = Color(0x770071FF)", f"accent50 = Color(0x77{renk})")
    y.degistir(c, "accent80 = Color(0xAA0071FF)", f"accent80 = Color(0xAA{renk})")
    y.degistir(c, "button = Color(0xFF2C8CFF)", f"button = Color(0xFF{renk})")
    # 4. Hakkında ekranı: RustDesk telifi durur, değişiklik ve kaynak bildirimi eklenir (AGPL-3.0 md. 5 ve 13).
    kaynak_satiri = f"\\nKaynak kodu: {adres}" if adres else ""
    y.degistir("flutter/lib/desktop/pages/desktop_setting_page.dart",
               "Purslane Tech Pte. Ltd.\\n$license',",
               "Purslane Tech Pte. Ltd.\\n$license"
               f"\\n\\n{p['aciklama']} {m['surum']}: RustDesk {taban} üzerinde {m['yayinci']} tarafından değiştirilmiştir. "
               f"RustDesk ile resmî bir bağı yoktur. Lisans: AGPL-3.0{kaynak_satiri}',")
    y.yaz()

    k = Path(o.kaynak)
    ayar = istemci_ayarlari(m, o.profil, sunucu, anahtar)
    (k / "kuzey_client.json").write_text(json.dumps(ayar, ensure_ascii=False, indent=2), encoding="utf-8")
    for src, hedefler in {
        "app.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"],
        "tray.ico": ["res/tray-icon.ico"],
        "icon.png": ["res/icon.png", "flutter/assets/icon.png"],
        "icon.svg": ["flutter/assets/icon.svg"],
        "logo_light.png": ["flutter/assets/logo_light.png"],
        "logo_dark.png": ["flutter/assets/logo_dark.png"],
    }.items():
        for h in hedefler:
            shutil.copyfile(MARKA / src, k / h)
    print(f"Tamam: {p['uygulama_adi']}, sunucu: {sunucu or 'RustDesk genel sunucusu (yalnız deneme)'}")


main()
