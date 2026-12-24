# Clinical Dosing Suite 7.11 (research / educational)

نسخة بحثية تعليمية غير معتمدة سريريًا. اقرأ `DISCLAIMER.md` و`SCOPE.md` قبل أي استخدام.

## ماذا يحتوي `index.html`؟
ملف واحد فيه كل شيء (لا يحتاج ملفات JavaScript خارجية):
- الحاسبات القديمة مع بوابات حجب محافظة (فانكومايسين، أمينوغليكوزيدات، لينزوليد، فلوكونازول، مضادات التخثر، ثيوفيلين).
- تبويب التداخلات الدوائية (131 قاعدة من نشرات FDA) وتفاصيل الحساب لكل معادلة.
- الأقسام الخمسة المعاد بناؤها: Digoxin وPhenytoin وTacrolimus وCyclosporine وإنعاش الأطفال (مرجع تعليمي محدود).

## ما الذي ترفعه إلى GitHub؟
**الحد الأدنى لتشغيل الموقع:** ملفان
1. `index.html`
2. `sw.js` (يلغي الـService Worker القديم من نسختك السابقة؛ لا يخزّن أي شيء)

**للمراجعة والاختبار التلقائي (موصى به):** ارفع أيضًا
- مجلد `tests/`
- مجلد `data/` (يشمل `equations.json` و`interactions.json`)
- مجلد `.github/` (فيه `workflows/tests.yml`؛ مجلد مخفي في بعض الأجهزة)
- `README.md` و`SCOPE.md` و`CASES.md` و`CHANGELOG.md` و`DISCLAIMER.md`
- `.gitignore` و`.nojekyll`
- `VERIFICATION.md` و`ROADMAP.md`
- ملفات النتائج `TEST_RESULTS.json` و`CORE_TEST_RESULTS.json` و`BROWSER_TEST_RESULTS.json` و`LEGACY_TEST_RESULTS.json`

لا ترفع ملف ZIP نفسه؛ فك الضغط ثم ارفع **محتوياته**.

## بعد الرفع
1. Settings → Pages → اختر الفرع (`main`) والمجلد (`/ (root)`) ثم Save.
2. افتح رابط الموقع وتأكد أن أعلى الصفحة يقول `Version 7.11-research`.
3. افتح تبويب **Actions** وتأكد أن سير العمل `Tests` ينجح.
4. إذا بقيت نسخة قديمة في المتصفح: أغلق كل تبويبات الموقع، امسح بيانات الموقع/الـService Worker، وأعد التحميل.

## تشغيل الاختبارات محليًا
```
python tests/gen_reference.py
node tests/core.cjs
pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/browser.py
python tests/legacy.py
```

## خطة التحويل لنسخة تجارية
انظر `COMMERCIAL_PLAN.md`: نسختان من نفس الكود (educational / commercial)، وطبقة DDInter اختيارية غير تجارية لا تدخل النسخة التجارية أبدًا، وأدوات `tools/` لبناء قاعدة بديلة من نشرات FDA.
