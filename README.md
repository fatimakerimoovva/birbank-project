# Birmarket endirimləri: qiymət həqiqətən düşür?

Data Science final layihəsinin interaktiv veb tətbiqi. Birmarket.az-da 5 594 smartfon və iri məişət
texnikasının qiyməti 20.10 – 28.11.2026 arasında öz scraper-imlə izlənib. Hər endirim məhsulun öz qiymət
tarixçəsi ilə yoxlanılıb və məhsulun populyarlığı (rəy sayı) ML modelləri ilə proqnozlaşdırılıb.

## Əsas nəticələr
- Məhsulların ~80%-i hər gün endirimli görünür; “köhnə qiymət” real qiymətdən median 1.3–1.5 dəfə yüksəkdir.
- Endirimli məhsulların 74%-i (məişət texnikası) və 58%-i (smartfon) şübhəlidir.
- Black Friday-də (28.11) endirimli məişət texnikasının 84%-ində real qənaət olmayıb.
- XGBoost rəy sayını CV R² = 0.58 ilə izah edir; endirim faizinin təsiri ~0-dır.

## Tətbiqin bölmələri
| Bölmə | Nə var |
| --- | --- |
| Ana səhifə | Layihənin hekayəsi: 3 əsas fakt interaktiv qrafiklərlə |
| Endirimi yoxla | İstənilən məhsulun qiymət tarixçəsi, etiketi və səbəbləri |
| Kampaniyalar | 11.11 və Black Friday: elan olunan endirim və real qiymət |
| Data kəşfiyyatı | Paylanmalar, qiymət–rəy əlaqəsi, gündəlik trend, brend xəritəsi |
| Etiketlər və brendlər | Real/şübhəli payları, qaydalar, brend reytinqi, CSV yükləmə |
| Model və proqnoz | Model müqayisəsi, feature importance, test dəsti, **canlı proqnoz** və “nə olardı?” analizi |
| Metod | Data, etiketləmə qaydaları, model, məhdudiyyətlər |

Yan paneldəki filtrlər (kateqoriya, etiket, brend, qiymət, tarix) bütün bölmələrə tətbiq olunur.

## Kompüterdə işə salmaq
```bash
pip install -r requirements.txt
streamlit run app.py
```
Brauzerdə http://localhost:8501 açılır. İlk açılışda model ~10 saniyəyə öyrədilir.

## İnternetdə yayımlamaq (Streamlit Community Cloud, pulsuz)
1. GitHub-da yeni public repo yaradın və bu qovluğun **içindəkiləri** repo-nun kökünə yükləyin
   (`app.py`, `lib/`, `data/`, `.streamlit/`, `requirements.txt`, `README.md`).
2. https://share.streamlit.io saytına GitHub hesabı ilə daxil olun.
3. **Create app** → repo, branch `main`, main file `app.py` → **Deploy**.
4. 2–3 dəqiqəyə `https://<ad>.streamlit.app` linki hazır olur.

## Struktur
```
app.py              əsas tətbiq (bölmələr)
lib/ui.py           tema, CSS, komponentlər
lib/data.py         data yükləmə və yan panel filtrləri
lib/model.py        XGBoost pipeline (notebook-dakı ilə eyni parametrlər)
data/               notebook-dan çıxarılmış fayllar
export_app_data.py  notebook-dan data/ fayllarını yenidən yaradır
```

## Texnologiyalar
Python · requests/BeautifulSoup · SQLite · pandas · scikit-learn · XGBoost · Plotly · Streamlit
