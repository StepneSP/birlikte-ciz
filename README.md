# Birlikte Çiz

İki kişinin aynı görseli görüp üzerine eş zamanlı çizim yapabildiği Streamlit prototipi. Ortak durum Supabase'de tutulur; katılımcılar aynı oda kodunu açar.

## Gerekenler
- Python 3.10+
- İnternet bağlantısı
- Supabase projesi

## Supabase kurulumu (bir kez)
1. Supabase'de proje oluşturun.
2. SQL Editor'da bu SQL'i çalıştırın:

```sql
create table if not exists public.rooms (
  id text primary key,
  image text,
  strokes jsonb not null default '[]'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.rooms enable row level security;
create policy "prototype room access" on public.rooms
  for all to anon using (true) with check (true);
grant select, insert, update on public.rooms to anon;
```

3. Project Settings → API'den Project URL ve anon/publishable key'i alın. Anahtarınız `sb_publishable_` ile başlıyorsa uygulama onu doğru biçimde yalnızca `apikey` başlığında kullanır; eski `eyJ...` anon anahtarıysa Bearer başlığı da eklenir.

## Windows ve VS Code
VS Code'da bu klasörü açıp terminalde çalıştırın:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` dosyasına `SUPABASE_URL` ve `SUPABASE_ANON_KEY` değerlerini yazın. Bu bilgiler Streamlit arayüzünde istenmez; app yerel `.env` dosyasından okur. (Supabase anon/publishable key, veritabanında RLS kurallarıyla sınırlandırılması gereken istemci anahtarıdır; `service_role` anahtarını asla kullanmayın.) Sonra uygulamayı yeniden başlatın:

```powershell
streamlit run app.py
```

Uzak katılımcının bilgisayarınızdaki `localhost` adresine erişemeyeceğini unutmayın. İnternetten erişilebilir kullanım için uygulamayı Streamlit Community Cloud gibi bir yere deploy edip aynı iki değeri **Secrets/environment variables** ayarlarına ekleyin. İki kişi aynı uygulama adresini ve oda kodunu açmalı.

## Sorun giderme
Tuvalde bağlantı hatası görünürse üzerine gelerek Supabase'in HTTP durumunu ve hata mesajını görebilirsiniz. `401/403` genellikle yanlış URL/anahtar ya da tablo izinleri/RLS policy; `404` tablo adı veya API şeması; `Failed to fetch` URL/erişim ağı sorunudur. SQL'i tekrar çalıştırırken policy adı zaten varsa, önce `drop policy if exists "prototype room access" on public.rooms;` çalıştırıp SQL kurulumunu tekrarlayın.

## Prototip kapsamı
Görsel yükleme (PNG/JPG/WEBP), oda kodu, kalem rengi/kalınlığı, yaklaşık 1.2 saniyede eşitleme ve tuvali temizleme. Tuval görselini her çizgi hareketinde tekrar indirmeyecek şekilde çizim güncellendi. Küçük prototip, görseli ve çizimleri Supabase satırında saklar; büyük dosyalar/yoğun kullanım için dosya depolama ve WebSocket aktarımı eklenebilir.

