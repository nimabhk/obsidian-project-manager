<div align="center" dir="rtl">

```
  ___  ____  __  __ 
 / _ \|  _ \|  \/  |
| | | | |_) | |\/| |
| |_| |  __/| |  | |
 \___/|_|   |_|  |_|
```

# مدیر پروژه‌های اوبسیدیان (OPM)
### موتور بومی، آفلاین و سازگار با هوش مصنوعی برای مدیریت پروژه و وظایف در Obsidian

[![CI](https://github.com/nimabhk/obsidian-project-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/nimabhk/obsidian-project-manager/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/nimabhk/obsidian-project-manager?color=10B981&label=Release)](https://github.com/nimabhk/obsidian-project-manager/releases)
[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm%20Noncommercial-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Obsidian](https://img.shields.io/badge/Obsidian-v1.4%2B-7C3AED.svg)](https://obsidian.md)

[English](README.md) • [فارسی](README_FA.md)

</div>

---

## 🌟 چرا Obsidian Project Manager؟

مهندسان، پژوهشگران و کاربران حرفه‌ای دانش معمولاً با ده‌ها پروژه کدنویسی، مقاله‌های پژوهشی، کتاب‌ها و اهداف شخصی سروکار دارند. ابزارهای تجاری رایج (نظیر Notion یا ClickUp) نیازمند اینترنت مداوم، فضای ابری شخص ثالث و اشتراک‌های سنگین هستند. از طرفی، تلاش برای مدیریت پروژه‌ها داخل اوبسیدیان بدون معماری اصولی، والت را تبدیل به انبوهی از پلاگین‌های ناسازگار می‌کند.

**OPM** با تکیه بر فلسفه یونیکس و معماری تمیز مارک‌داون طراحی شده است:
- 📁 **کاملاً مستقل و محلی (Offline-First):** تمامی داده‌ها در قالب فایل‌های مارک‌داون استاندارد داخل والت اوبسیدیان شما ذخیره می‌شوند.
- ⚡ **معماری دو-فایلی (Two-File Architecture):** تفکیک شفاف هاب اطلاعاتی و فراداده پروژه (`index.md`) از برد وظایف دیداری (`board.md`).
- 🤖 **طراحی‌شده برای ایجنت‌های هوش مصنوعی (Agent-Native):** سازگاری کامل با ابزارهای AI مانند Claude Code، Cursor، OpenClaw و LLMهای ترمینال با خروجی استاندارد `--json` و راهنمای مهارتی رسمی.
- ⏰ **یادآوری‌های سیستمی بدون نیاز به باز بودن اوبسیدیان:** ارسال اعلان‌های بومی در مک (`launchd`)، لینوکس (`systemd`) و ویندوز حتی زمانی که اوبسیدیان کاملاً بسته است.
- 🛡️ **قانون انضباط بکاپ و بدون اتلاف داده (Zero Data Loss):** پشتیبان‌گیری خودکار لایه ۱ با مهر زمانی در `_system/backups/` قبل از هرگونه تغییر در فایل‌ها.
- 🗂️ **تشخیص هوشمند و چندوالته:** تشخیص خودکار والت از دایرکتوری جاری یا سوئیچ سریع میان والت‌های متعدد (کاری، شخصی و غیره).

---

## ⚡ راه‌اندازی سریع در ۱ دقیقه

### نصب خودکار و تعاملی با یک خط کد (macOS و Linux)

ترمینال خود را باز کرده و دستور زیر را اجرا کنید:

```bash
curl -fsSL https://raw.githubusercontent.com/nimabhk/obsidian-project-manager/main/install.sh | bash
```

این اسکریپت به صورت تعاملی:
۱. والت اوبسیدیان شما را پیدا کرده یا مسیر آن را می‌پرسد.
۲. پکیج `obs-pm` را در یک محیط ایزوله پایتون (`~/.local/share/obs-pm/venv`) نصب می‌کند.
۳. باینری اجرایی را در `~/.local/bin/obs-pm` قرار می‌دهد.
۴. تمپلیت‌ها، استایل‌های رنگی و داشبورد مرکزی را در صورت تمایل داخل والت شما کپی می‌کند.
۵. دیمن اعلان‌های پس‌زمینه را در سیستم‌عامل شما رجیستر و فعال می‌سازد.

---

### نصب دستی (با pip یا pipx)

اگر مایلید پکیج را مستقیماً از طریق `pipx` یا `pip` نصب کنید:

```bash
pipx install git+https://github.com/nimabhk/obsidian-project-manager.git
# یا با pip معمولی
pip install git+https://github.com/nimabhk/obsidian-project-manager.git
```

سپس جهت کپی کردن تمپلیت‌ها، استایل‌ها و داشبورد به والت خود:

```bash
obs-pm init --vault /path/to/your/vault
```

---

## 🏗️ معماری دو-فایلی (Two-File Architecture)

در این سیستم، هر پروژه یک پوشه مجزا در دایرکتوری `Projects/` (یا `10-Projects/` در استاندارد PARA) است که منحصراً از دو فایل تشکیل شده است:

```text
MyVault/
├── Projects/
│   └── my-awesome-app/
│       ├── index.md    <-- هاب اطلاعاتی، تله‌متری زنده DataviewJS و مشخصات فنی
│       └── board.md    <-- برد کانبان دیداری، وظایف، اولویت‌ها و موعدها
```

### ۱. فایل `index.md` (هاب اطلاعاتی و تله‌متری)
شامل فراداده ساخت‌یافته چندریختی YAML و ویجت زنده DataviewJS:
- محاسبه لحظه‌ای درصد پیشرفت کل پروژه بر مبنای تسک‌های `board.md`.
- نمایش نسخه توسعه و نسخه پروداکشن عملیاتی (`0.2.0` → `0.1.0` 🟢 Live).
- دسترسی سریع به مسیر فایل‌ها در سیستم محلی، مخزن گیت‌هاب و مستندات پروژه.

### ۲. فایل `board.md` (برد کانبان)
برد کانبان استاندارد سازگار با افزونه‌های `obsidian-kanban` و `obsidian-tasks`:
- ستون‌های استاندارد: `Backlog`, `Todo`, `In Progress`, `Review / Testing`, `Done`.
- نشانگرهای اولویت: `🔺` (بالا)، `⏫` (متوسط)، `⏬` (پایین).
- تاریخ موعد (`📅 YYYY-MM-DD`) و ساعت موعد (`⏰ HH:MM`) جهت ارسال اعلان‌های سیستمی.

---

## 💻 راهنمای کامل دستورات خط فرمان (CLI Reference)

### ۱. مشاهده پروژه‌ها (`list`)
مشاهده جدول پیشرفت پروژه‌ها یا استخراج ساختار JSON:

```bash
# جدول فرمت‌شده متنی
obs-pm list --status active

# خروجی ساختاریافته JSON برای ایجنت‌های هوش مصنوعی
obs-pm list --status active --json
```

**نمونه خروجی JSON:**
```json
[
  {
    "slug": "auth-service",
    "title": "میکروسرویس احراز هویت",
    "subtype": "coding",
    "status": "active",
    "priority": "high",
    "category": "work",
    "deadline": "2026-11-30",
    "version_current": "0.3.0",
    "version_prod": "0.2.0",
    "prod_deployed": true,
    "color": "#10B981",
    "github_repo": "https://github.com/org/auth-service",
    "tasks_total": 10,
    "tasks_done": 7,
    "progress_percentage": 70
  }
]
```

### ۲. ساخت پروژه جدید (`create`)
ایجاد ساختار دو-فایلی کامل برای یک پروژه جدید:

```bash
obs-pm create \
  --slug "auth-service" \
  --title "میکروسرویس احراز هویت" \
  --subtype coding \
  --priority high \
  --category work \
  --color "#3B82F6" \
  --repo "https://github.com/org/auth-service" \
  --local-path "~/workspace/auth-service" \
  --deadline "2026-11-30"
```

**انواع زیرنوع‌ها (Subtypes):**
- `coding`: پروژه‌های نرم‌افزاری و برنامه‌نویسی.
- `ai_exp`: پایگاه‌های دانش و آزمایش‌های هوش مصنوعی.
- `book`: پروژه‌های مطالعه و خلاصه‌سازی کتاب.
- `general_task`: پروژه‌های عمومی و چندمرحله‌ای.

### ۳. افزودن تسک به کانبان (`task-add`)
افزودن مستقیم تسک به ستون‌های کانبان همراه با اولویت و زمان‌بندی:

```bash
obs-pm task-add \
  --project "auth-service" \
  --column "In Progress" \
  --text "پیاده‌سازی مکانیزم توکن رفرش JWT" \
  --priority high \
  --due "2026-10-25" \
  --time "15:00" \
  --tags "auth,security"
```

### ۴. جابجایی تسک بین ستون‌ها (`task-move`)
جابجایی تسک‌ها بر اساس جستجوی متن و علامت زدن خودکار تکمیل هنگام انتقال به Done:

```bash
# انتقال به ستون بررسی
obs-pm task-move --project "auth-service" --match "توکن رفرش" --to "Review / Testing"

# تکمیل و انتقال به Done (به صورت خودکار تیک [x] می‌خورد)
obs-pm task-move --project "auth-service" --match "توکن رفرش" --to "Done" --complete
```

### ۵. ارتقای نسخه و دپلوی (`bump-version`)
به‌روزرسانی شماره نسخه و وضعیت انتشار پروژه:

```bash
obs-pm bump-version \
  --project "auth-service" \
  --current "0.4.0" \
  --prod "0.3.0" \
  --deployed true
```

### ۶. سیستم یادآور سیستمی (`reminder`)
بررسی تسک‌های موعددار و ارسال نوتیفیکیشن بومی سیستم‌عامل:

```bash
# ارسال اعلان تستی جهت اطمینان از عملکرد
obs-pm reminder --test

# اسکن دستی بردهای کانبان و ارسال اعلان برای تسک‌های سررسیدشده
obs-pm reminder --scan
```

### ۷. مدیریت چندوالته (`config`)
تنظیم والت پیش‌فرض و تعریف نام‌های مستعار:

```bash
# مشاهده پیکربندی فعلی
obs-pm config --show

# تنظیم والت پیش‌فرض
obs-pm config --set-default-vault /path/to/MyVault

# تعریف والت‌های مستعار
obs-pm config --add-vault work /path/to/WorkVault
obs-pm config --add-vault personal /path/to/PersonalVault

# استفاده از والت مشخص در هر دستور
obs-pm list --vault work
```

---

## 🤖 ادغام با ایجنت‌های هوش مصنوعی (Claude Code, Cursor, OpenClaw)

در پوشه `skills/obsidian-project-manager/SKILL.md` یک قرارداد مهارتی کامل برای هوش مصنوعی قرار دارد.

شما می‌توانید مستقیماً به هوش مصنوعی خود بگویید:
> *"وضعیت پروژه‌های فعال من را با `obs-pm` بررسی کن و برای پروژه auth-service یک تسک با اولویت بالا برای پیاده‌سازی سیستم ریت‌لیمیت اضافه کن."*

هوش مصنوعی به صورت کاملاً خودکار دستورات زیر را اجرا خواهد کرد:
۱. `obs-pm list --status active --json`
۲. بررسی داده‌های ساختاریافته پروژه.
۳. `obs-pm task-add --project auth-service --column Todo --text "Implement rate limiting middleware" --priority high`

---

## 🎨 افزونه‌های پیشنهادی برای اوبسیدیان

برای بهترین تجربه بصری، نصب سه افزونه رایگان زیر در اوبسیدیان پیشنهاد می‌شود:

۱. **[Dataview](https://github.com/blacksmithgu/obsidian-dataview):** برای اجرای اسکریپت‌های داشبورد مرکزی `Projects-Dashboard.md` و نوار تله‌متری پروژه‌ها.
۲. **[Kanban](https://github.com/mgmeyers/obsidian-kanban):** برای رندر بصری فایل‌های `board.md`.
۳. **[Metadata Menu](https://github.com/mdelobelle/metadatamenu):** جهت مدیریت راحت متادیتا و دسته‌بندی پروژه‌ها.

**فعال‌سازی استایل اختصاصی:**  
در تنظیمات اوبسیدیان به بخش **Appearance** → **CSS snippets** رفته و فایل `opm_theme` را فعال کنید تا رنگ‌بندی اولویت‌ها و نوار درصد پیشرفت فعال شود.

---

## 🛡️ قانون بدون اتلاف داده (Zero Data Loss)

امنیت یادداشت‌ها اولویت اول است. قبل از هرگونه نوشتن روی `index.md` یا `board.md`، ابزار OPM به طور خودکار نسخه پشتیبان را در مسیر زیر ثبت می‌کند:

```text
<vault_root>/_system/backups/<YYYY-MM-DD>/<filename>.<YYYYMMDD-HHMMSS>.bak.md
```

در صورتی که عملیات پشتیبان‌گیری تایید نشود یا اندازه فایل همخوانی نداشته باشد، تغییر متوقف شده و خطای امنیتی صادر می‌گردد.

---

## 📜 لایسنس و شرایط استفاده تجاری

این پروژه تحت لایسنس **[PolyForm Noncommercial License 1.0.0](LICENSE)** منتشر شده است.

### شرایط استفاده رایگان
- **استفاده شخصی، انفرادی، آموزشی، دانشگاهی و تحقیقات متن‌باز ۱۰۰٪ رایگان و آزاد است.**
- هر فرد می‌تواند بدون هیچ‌گونه هزینه‌ای از این ابزار برای مدیریت پروژه‌ها و کارهای شخصی خود استفاده کند.

### استفاده تجاری و سازمانی
- شرکت‌ها، استارتاپ‌ها، سازمان‌ها و تیم‌های تجاری برای استفاده از OPM در فرآیندهای تجاری نیازمند دریافت لایسنس تجاری هستند.
- جهت دریافت لایسنس تجاری یا حمایت مالی از پروژه:
  - **توسعه‌دهنده:** نیما بهکار (Nima Behkar)
  - **دریافت لایسنس تجاری:** [nimabehkar.ir](https://nimabehkar.ir)
  - **گیت‌هاب:** [@nimabhk](https://github.com/nimabhk)
  - **اسپانسرشیپ:** [GitHub Sponsors](https://github.com/sponsors/nimabhk)

Required Notice: Copyright (c) 2026 Nima Behkar (https://nimabehkar.ir)

---

<div align="center">
توسعه‌یافته با ❤️ توسط <a href="https://nimabehkar.ir">نیما بهکار</a>
</div>
