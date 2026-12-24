# KUZEY Remote Desk 360 Ultimate

[RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5 (commit c8fcee54fa301850cbe22190e0c2dc38ba4f67bf) üzerine KUZEY markasını uygulayan derleme kiti.
RustDesk telif hakkı Purslane Tech Pte. Ltd. ve katkıcılarına aittir. KUZEY'in RustDesk ile resmî bir bağı yoktur. Lisans: AGPL-3.0.

**Durum:** Marka uygulama adımı gerçek kaynakta denendi. Windows derlemesi ve uzak bağlantı henüz denenmedi.

## Derleme
1. Bu klasörün içeriğini GitHub'da herkese açık bir depoya yükleyin (`.github` klasörü dahil).
2. Derleme kendiliğinden başlar. Yeniden derlemek için: Actions > **KUZEY derle** > Run workflow > `deneme`.
3. Bitince sayfanın altındaki iki paketi indirin.

`deneme` türü RustDesk'in genel sunucusunu kullanır. RustDesk bu sunucuyu yalnızca tanıtım ve deneme için sunar; bu sürüm müşteriye dağıtılmaz. Bağlanan taraf (teknik destek) Google veya GitHub gibi bir hesapla giriş yapmalıdır.

## Yayın sürümü
Kendi [RustDesk Server OSS](https://github.com/rustdesk/rustdesk-server) sunucunuz gerekir.
Settings > Secrets and variables > Actions > **Variables** altında:
- `KUZEY_SUNUCU`: sunucu adresi
- `KUZEY_ANAHTAR`: sunucudaki `id_ed25519.pub` dosyasının içeriği (`id_ed25519` özel anahtardır, asla paylaşmayın)

Sonra **KUZEY derle** > `yayin`.

## Marka değiştirme
`marka` klasöründeki görselleri aynı adla değiştirin; ad, renk ve sürüm `marka/marka.json` içindedir.

## Güncelleme
Her gün yeni RustDesk sürümü denetlenir. Çıkarsa marka ayrı bir kopyada denenir, sonuç Issues altında bildirilir. Marka sorunsuz uygulanır, lisans ve derleme araçları değişmemişse aday sürüm deneme olarak kendiliğinden derlenir. Geçmek için `marka.json` içindeki `rustdesk_surumu` değerini değiştirip yeniden derleyin.
Müşteri bilgisayarında otomatik güncelleme yoktur: imza altyapısı olmadan güvenli değildir. RustDesk'in kendi güncelleyicisi özel adlı sürümlerde kapalıdır.

## Dağıtım yükümlülüğü
EXE'yi verdiğiniz herkes değiştirilmiş kaynak koduna da ulaşabilmelidir. Derleme her pakete kaynak kodunu ekler; depoyu herkese açık tutun.
