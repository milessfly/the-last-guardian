# THE LAST GUARDIAN — 12-Point CGI Render

مشهد ستيكمان سينمائي (24 ثانية، 1152×648، 24fps، 2.39:1) مبني بالكامل على محرك WebGL مخصص
يُنفِّذ 12 تقنية رسومية حقيقية، ويُصيَّر برمجياً عبر Chromium + SwiftShader داخل سكربتات
Python/Playwright متوازية — بلا أي خدمة مدفوعة.

## 12 نقطة — أين نُفِّذت كل واحدة

| # | التقنية | التنفيذ في المحرك |
|---|---------|-------------------|
| 1 | **Instancing** | `InstancedMesh`: جيش الظلاء (110)، عيون حمراء (110)، 240 ريشة، 900 قطرة مطر |
| 2 | **PBR Materials** | `MeshStandardMaterial` مع roughness/metalness/envMap على كل الأسطح + انعكاس أرضية مبللة |
| 3 | **Ray Tracing** | شادر السماء: تقاطع شعاع-كرة (ray-sphere) + مسار sphere-traced أحادي التشتت عبر الغلاف الجوي |
| 4 | **Subdivision Surface** | `subdivide()`: تقسيم نقاط منتصف ×2 على كرة الرأس ثم إسقاطها كروياً + Normals ناعمة، وجيومترية الريش مقسّمة |
| 5 | **Feather Groom** | 240 ريشة منحنية (cards) موجَّهة كل فريم نحو مجرى تدفق (flow field) عبر quaternions مع اندفاع عند الضربة |
| 6 | **Inverse Kinematics** | حلّالا 2-bone IK تحليليان (قانون جيب التمام) للأرجل والذراعين مع pole vectors — لكل فريم |
| 7 | **Rayleigh Scattering** | βR=(5.8,13.5,33.1)e-6 + phase function + بوصلة Mie g=0.76 — فجر يتصاعد من 1.2° إلى 12° |
| 8 | **Emission** | نواة صدر متوهجة 4fc3ff (شدة متغيرة)، حد السيف المُصدر، عيون الجيش — تغذي Bloom والأشعة |
| 9 | **Volumetric Light** | God-rays: مسار إشعاعي شاشي 28 خطوة من موضع الشمس المسقط + تلاشٍ مع البعد |
| 10 | **Motion Blur** | تراكم sub-frame: كل إطار = متوسط 2 عينات عند t±0.45/24 (غالق 180°) داخل المحرك |
| 11 | **Quaternion Rotation** | دوران الجسم/الميلان بـ Euler→Quaternion، هجوم دوران 720° بمسار يد كوارتيريوني، slerp لأوضاع السيف |
| 12 | **ACES Tone Mapping** | `ACESFilmicToneMapping` + exposure متدرج عبر OutputPass + تشبع نهائي |

## كيفية التشغيل

```bash
npm i three@0.164.1
python3 -m http.server 8799 &
python3 render_worker.py --url http://127.0.0.1:8799/scene.html --s 0 --e 288 --out frames --k 2 &
python3 render_worker.py --url http://127.0.0.1:8799/scene.html --s 288 --e 576 --out frames --k 2 &
python3 make_audio.py
ffmpeg -framerate 24 -i frames/f_%05d.png -i audio.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac out.mp4
```

## الخط الزمني
- **0–4.8s** الفجر: الحرّاس الأخير وقوفاً وسط المطر — نواة زرقاء، شمس تشرق خلفه
- **4.8–9.6s** الجيش: مئات ظلال العيون الحمراء تظهر عبر الضباب — رفع السيف نحو السماء
- **9.6–14.4s** الانطلاق: اندفاع عبر صفوف الجيش — سقوط موجة موجية (shockwave)
- **14.4–19.2s** الذروة: قفزة + دوران 720° بالحركة البطيئة + انفجار الريش
- **19.2–24s** الفجر يكتمل: غرس السيف، استقرار الريش، العنوان
