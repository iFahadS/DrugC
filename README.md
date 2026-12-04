# Theophylline teaching mode 7.6

## ماذا فيه؟
- 30 حالة تعليمية اصطناعية مع حلول مستقلة (`data/reference_cases.json`, `.csv`, `CASES.md`).
- وضع تدريب: يدخل الطالب الإجابة، ثم يقارنها البرنامج ويعرض الحل خطوة بخطوة.
- وضع استكشاف لحالة اصطناعية حرة.
- ملف ثوابت يفصل ما تدعمه النشرة عن افتراضات النموذج وحدود النسخة (`data/constants.json`).

## التشغيل
ارفع الملفات التالية معًا إلى نفس المجلد: `index.html`, `theophylline-core.js`, `cases.js`, `teaching-ui.js`.
محليًا: افتح `index.html`. لا يحتاج إنترنت أو حساب.

## الاختبارات
```
node tests/core.cjs
pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/browser.py
```
تعمل نفس الأوامر في `.github/workflows/tests.yml`. لم يُشغَّل سير GitHub Actions داخل مستودعك من هذه الجلسة.

## تحذير
تعليمي فقط، غير معتمد سريريًا. اقرأ `DISCLAIMER.md` و`CHANGELOG.md` قبل أي نشر.
