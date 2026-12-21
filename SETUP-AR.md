# MT5 ← GitHub Actions ← الويدجت: خطوة بخطوة

**الفكرة:** كل 30 دقيقة، GitHub بيشغّل كمبيوتر ويندوز ببلاش، بيثبّت عليه MT5، وبيفوت على حسابك **بكلمة سر المستثمر**. بعدين بيحسب الأرقام، وبيكتبها بملف `stats.json`، وبيسكّر. الويدجت بتقرأ هالملف من رابط ثابت.

الملف فيه **بس**: `{"wins":..,"losses":..,"today":..,"at":".."}`. ما فيه لا رقم حساب ولا رصيد ولا كلمة سر.

---

## 1) اعمل حساب GitHub
1. روح على **github.com** واكبس **Sign up**.
2. حط إيميلك وكلمة سر جديدة واسم مستخدم (مثلاً `sultan-trades`)، وأكّد الإيميل.

## 2) اعمل المستودع (Repository)
1. فوق عاليمين اكبس **+**، بعدين **New repository**.
2. الاسم: `mt5-stats`.
3. اختار **Public** ⚠️ هاد مهم، لأنو بيعطيك دقايق تشغيل بلا حدود. المحتوى العام بس الكود والأرقام، وكلمات السر بتكون مخفية بالـ Secrets.
4. اكبس **Create repository**.

## 3) ارفع الملفات
1. بصفحة المستودع اكبس **uploading an existing file** (أو **Add file** ← **Upload files**).
2. من المجلد `C:\Users\abdul\claude\mt5-stats` اسحب هدول الملفات:
   - `fetch_stats.py`
   - `stats.json`
   - `servers.dat.enc`
3. اكبس **Commit changes**.
4. هلأ ملف التشغيل التلقائي: اكبس **Add file** ← **Create new file**.
   - بخانة الاسم اكتب بالزبط: `.github/workflows/update-stats.yml`
   - افتح الملف `C:\Users\abdul\claude\mt5-stats\.github\workflows\update-stats.yml` بالـ Notepad، انسخ كل اللي فيه، والصقه.
   - اكبس **Commit changes**.

## 4) حط الأسرار (إنت بس بتشوفها)
روح على **Settings** ← **Secrets and variables** ← **Actions** ← **New repository secret**، وضيف هدول الأربعة واحد واحد:

| Name | Secret |
|---|---|
| `MT5_LOGIN` | رقم الحساب (مثلاً 24745) |
| `MT5_INVESTOR_PASSWORD` | **كلمة سر المستثمر** (مش الأساسية!) |
| `MT5_SERVER` | `VxCapitalLimited-Server` |
| `SERVERS_KEY` | افتح الملف `C:\Users\abdul\claude\mt5-stats-SECRET-KEY.txt` وانسخ اللي فيه |

> `SERVERS_KEY` هو مفتاح فك تشفير قائمة السيرفرات (`servers.dat.enc`). منحتاج هالقائمة لأنو MT5 الجديد على GitHub ما بيعرف سيرفر VX Capital. لا تنشر هالمفتاح بأي مكان.

## 5) أول تشغيل
1. روح على تبويب **Actions**، وإذا سألك اكبس **I understand… enable**.
2. من الشمال اختار **Update MT5 stats** ← **Run workflow** ← **Run workflow**.
3. استنى 3 لـ 6 دقايق. إذا طلعت ✅ خضرا، يعني زبط. وإذا طلعت ❌، اكبس عليها وابعتلي صورة أو انسخلي الخطأ.

## 6) رابط الويدجت
```
https://raw.githubusercontent.com/اسم-المستخدم-تبعك/mt5-stats/main/stats.json
```
حط اسم المستخدم تبعك مكان `اسم-المستخدم-تبعك`، وحط الرابط بالويدجت.

---

## ملاحظات
- **التحديث:** كل 30 دقيقة تقريباً. GitHub أحياناً بيأخّر المهام المجدولة 10–20 دقيقة، والرابط نفسه عنده كاش حوالي 5 دقايق.
- **"اليوم"** محسوب على توقيت سيرفر البروكر (افتراضياً UTC+2). إذا بدك تغيّره: **Settings** ← **Secrets and variables** ← **Actions** ← تبويب **Variables** ← `SERVER_TZ_OFFSET` = مثلاً `3`.
- **الربح والخسارة** على الصافي (ربح + عمولة + سواب). الصفقة اللي مسكّرة على أكتر من دفعة بتنحسب **مرة وحدة**، والإيداعات والسحوبات ما بتنحسب.
- **إذا غيّرت كلمة سر المستثمر:** عدّل `MT5_INVESTOR_PASSWORD` بالـ Secrets.
