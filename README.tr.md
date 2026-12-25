# Sabit Kanatlı İHA için Rota Planlama ve Yörünge Optimizasyonu

[English](README.md) · [Deney verileri](results/) · [Matematiksel model](README.md#mathematical-model)

Bu bitirme projesinde dört farklı haritada Dijkstra ve A* ile en kısa yolu hesapladım. Ardından keskin köşeleri kuadratik Bézier eğrileriyle yumuşatarak dönüş yarıçapını ve engellere en yakın mesafeyi inceledim.

![Geniş geçitte seçilen rota ve güzergâh boyunca en yakın engele olan mesafe](results/route.gif)

Geniş geçitte ilk rota, dönüş yarıçapı koşulunu sağladığı hâlde bir duvara **48,99 m** kadar yaklaştı. Alternatif rota yaklaşık **321 m** daha uzundu. Bu rotada en yakın engel mesafesi **150 m** oldu ve 55 m koşulu sağlandı. Uçak simgesi rotanın teğetini izliyor. Hareket hızlandırılmıştır ve simge ölçekli değildir.

| Geniş geçit | İlk A* rotası | Seçilen rota |
|---|---:|---:|
| Ham adım sayısı | 60 | 64 |
| Yumuşatılmış uzunluk | 5.841,75 m | 6.162,63 m |
| En küçük dönüş yarıçapı | 42,43 m | 63,64 m |
| En küçük engel mesafesinin alt sınırı | 48,98955 m | 149,99980 m |

## Arama algoritmaları

![İki duvarlı haritada hücrelerin gerçek inceleme sırası](results/search.gif)

İki duvarlı haritada her iki yöntem de 38 adımda hedefe ulaştı. A* bu örnekte **%66,3 daha az hücre** inceledi. Animasyon her karede en fazla iki yeni hücre gösteriyor. İşlem süreleri ayrıca ölçüldü.

| Harita | Adım | Dijkstra | A* |
|---|---:|---:|---:|
| Engelsiz | 38 | 400 | 39 |
| İki duvar | 38 | 362 | 122 |
| Dar geçit | 64 | 343 | 268 |
| Geniş geçit | 60 | 349 | 267 |

İlk deneyde ve bağımsız tekrarında beşer turda 8.000’er arama ölçüldü. İki duvarlı haritadaki süre avantajı zikzak haritalarda azaldı. Geniş geçit tekrarında iki yöntem arasındaki süre farkı, her iki yöntemin de tur medyanlarının standart sapmasından küçüktü.

## Dönüşler ve belirsizlik

Hücre aralığı 100 m, hız 15 m/s ve azami yatış açısı 30° seçildi. Bu varsayımlarla gerekli en küçük dönüş yarıçapı 39,73 m. Engelleri kapalı kareler olarak modelledim. Her eğriyi önce 100, ayrıntılı kontrolde 400 doğru parçasıyla yaklaştırdım. Kararı verirken yaklaşım hatasını hesaba kattım.

- **Geniş geçitte** yarıçap koşulunu sağlayan 77 rota ve yumuşatma seçeneğinin 21’i mesafe koşulunu da sağladı. Bunlar arasından yumuşatılmış uzunluğu en kısa olanı seçtim.
- **Dar geçitte** 49 seçeneğin 28’i yetersiz, 21’i sınırda kaldı. En kısa sınırdaki seçenekte mesafe aralığı 49,99980–50,00020 m çıktı. Alt sınır 50 m’nin altında kaldığı için bu seçeneği kabul etmedim.

[Geometrik çizim](results/geometry.png) · [126 adayın sonuçları](results/candidates.csv) · [Ayrıntılı kontrol](results/validation.csv)

## Çalıştırma

Python 3.12 ile test edildi. Depo klasöründe aşağıdaki komutları çalıştırın.

```bash
python -m pip install -r requirements.txt
python study.py
python -m unittest -v
python main.py
```

Geniş geçit karşılaştırması için sırayla `4`, `3`, `0.60`, `55` girin. Dar geçit için `3`, `3`, `0.60`, `50` kullanın. Grafik pencerelerini kapattığınızda program devam eder.

- `python animate.py` iki animasyonu yeniden üretir.
- `python tekrarlanabilir_performans.py` yeni süre ölçümlerini `ciktilar/` klasörüne kaydeder.
- `python son_kontrol.py` dört haritayı ve iki geçit senaryosunu denetler.

**Kapsam** · Bu 2B simülasyon sınırlı bir aday kümesini inceler. Küresel optimum iddiası taşımaz. Rüzgâr, araç boyutları, uçuş dinamiği, takip hatası ve konum belirsizliği modellenmemiştir. Sonuçlar gerçek uçuş güvenliğini kanıtlamaz.
