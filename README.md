# Bulut Oyun Platformu Yönetim Sistemi — Modül 4 (Başarım & Sosyal Modülü)

Bulut oyun platformunda oyuncuların başarımlarını, puan/ödül hesaplamalarını, arkadaş listelerini ve liderlik tablolarını yöneten Nesne Yönelimli Programlama (NYP) modülüdür.

## Gereksinimler ve Bağımlılıklar

- **Python 3.10+** (standart kütüphane: `abc`, `enum`, `json`)
- **pytest** (testleri çalıştırmak için)

Bağımlılık kurulumu:

```bash
pip install pytest
```

## Proje Yapısı

```text
.
├── main.py                              # Ortak entegrasyon giriş noktası (Modül 1 + Modül 4)
├── catalog_sample.json                  # Modül 1 katalog şemasıyla uyumlu örnek JSON
├── app/
│   └── modules/
│       └── module_4/
│           ├── base.py                  # AchievementBase (ABC) ve AchievementStatus (Enum)
│           ├── implementations.py       # Alt sınıflar ve servis katmanı
│           ├── repository.py            # AchievementRepository (bellek + JSON)
│           ├── exceptions.py            # Modüle özgü hata sınıfları
│           └── demo.py                  # Modül 4 demo senaryosu
└── tests/
    └── test_module_4.py                 # Birim testleri (121 test)
```

## Modül 4 Bileşenleri

- **Taban Sınıf (`base.py`):** `AchievementBase` (`ABC`, `@abstractmethod`, `@property`, `@classmethod`, `@staticmethod`) ve `AchievementStatus` (`locked`, `in_progress`, `unlocked`, `revoked`)
- **Alt Sınıflar (`implementations.py`):** `StoryAchievement`, `SkillAchievement`, `SocialAchievement`, `HiddenAchievement`, `TimeAttackAchievement`
- **Servis Katmanı (`implementations.py`):** `AchievementService`, `SocialService`, `LeaderboardService`
- **Repository Katmanı (`repository.py`):** `AchievementRepository` (ekleme, silme, ID/oyuncu/oyun/durum/tür filtreleri, JSON kaydetme ve yükleme)

## Çalıştırma

Modül 1 (Katalog) ve Modül 4 birlikte aynı klasördeyse `main.py` canlı entegrasyonu otomatik çalıştırır. Tek başına çalışırken varsayılan örnek katalog (`catalog_sample.json`) üzerinden entegrasyon senaryosunu çalıştırmak için:

```bash
python main.py
```

Modül 1'de `CatalogService.katalog_yedekle("katalog.json")` ile üretilmiş kendi katalog dosyanızla çalıştırmak için:

```bash
python main.py katalog.json
```

Doğrudan yalnızca Modül 4 demosunu çalıştırmak için:

```bash
python -m app.modules.module_4.demo
```

## Testleri Çalıştırma

```bash
python -m pytest -v
```
