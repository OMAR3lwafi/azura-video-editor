# AZURA WORLD - محرر الفيديو المتقدم

![AZURA WORLD Logo](https://img.shields.io/badge/AZURA-WORLD-purple?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/React-18-blue?style=for-the-badge&logo=react)
![Flask](https://img.shields.io/badge/Flask-3.1-green?style=for-the-badge&logo=flask)

## 📋 نظرة عامة

AZURA WORLD هو محرر فيديو متقدم يوفر إمكانيات شاملة لمعالجة الفيديو وإضافة اللوجو والأوفرلي. تم تصميم التطبيق ليكون مشابهاً لموقع Creatomate.com مع تركيز خاص على السرعة والأداء العالي.

## ✨ الميزات الرئيسية

### 🎬 معالجة الفيديو
- **رفع الفيديو**: دعم تنسيقات متعددة (MP4, AVI, MOV, MKV)
- **إضافة اللوجو**: وضع اللوجو في مواضع مختلفة (أعلى اليسار، أعلى اليمين، أسفل اليسار، أسفل اليمين، الوسط)
- **تحكم في الشفافية**: إمكانية ضبط شفافية اللوجو من 10% إلى 100%
- **تحكم في الحجم**: إمكانية ضبط حجم اللوجو من 5% إلى 30% من حجم الفيديو
- **معاينة مباشرة**: عرض موضع اللوجو قبل المعالجة

### 🎨 واجهة المستخدم
- **تصميم عصري**: واجهة مستخدم حديثة مع تدرجات لونية جذابة
- **دعم اللغة العربية**: واجهة مصممة خصيصاً للمحتوى العربي
- **تجاوب كامل**: يعمل على جميع الأجهزة (سطح المكتب، الجوال، التابلت)
- **معاينة فورية**: عرض الفيديو مع موضع اللوجو المتوقع

### ☁️ التكامل السحابي
- **AWS S3**: تخزين الفيديوهات المعالجة في السحابة
- **روابط مباشرة**: الحصول على روابط مباشرة للفيديوهات المعالجة
- **إدارة الملفات**: حذف تلقائي للملفات المحلية بعد الرفع

### ⚡ الأداء والسرعة
- **معالجة سريعة**: استخدام FFmpeg لمعالجة فيديو عالية الأداء
- **ضغط ذكي**: تحسين حجم الملفات مع الحفاظ على الجودة
- **معالجة غير متزامنة**: عدم تجميد الواجهة أثناء المعالجة

## 🏗️ البنية التقنية

### الواجهة الأمامية (Frontend)
- **React 18**: مكتبة JavaScript حديثة
- **Tailwind CSS**: إطار عمل CSS للتصميم السريع
- **Shadcn/UI**: مكونات UI جاهزة وقابلة للتخصيص
- **Lucide Icons**: مجموعة أيقونات حديثة
- **Vite**: أداة بناء سريعة للتطوير

### الواجهة الخلفية (Backend)
- **Flask 3.1**: إطار عمل Python خفيف وقوي
- **MoviePy**: مكتبة معالجة الفيديو
- **OpenCV**: مكتبة رؤية الحاسوب
- **Pillow**: مكتبة معالجة الصور
- **Flask-CORS**: دعم CORS للتطبيقات المتعددة المصادر

### التخزين والبنية التحتية
- **AWS S3**: تخزين الملفات في السحابة
- **MCP (Model Context Protocol)**: تكامل مع خدمات AWS
- **SQLite**: قاعدة بيانات محلية للبيانات المؤقتة

## 🚀 التثبيت والتشغيل

### المتطلبات المسبقة
- Python 3.11+
- Node.js 18+
- FFmpeg
- Git

### تثبيت الواجهة الخلفية
```bash
cd backend
python -m venv venv
source venv/bin/activate  # على Linux/Mac
# أو
venv\Scripts\activate  # على Windows
pip install -r requirements.txt
```

### تثبيت الواجهة الأمامية
```bash
cd frontend
npm install
# أو
pnpm install
```

### تشغيل التطبيق

#### تشغيل الخادم الخلفي
```bash
cd backend
source venv/bin/activate
python src/main.py
```
الخادم سيعمل على: `http://localhost:5000`

#### تشغيل الواجهة الأمامية
```bash
cd frontend
npm run dev
# أو
pnpm run dev
```
التطبيق سيعمل على: `http://localhost:5173`

## 📁 هيكل المشروع

```
azura-video-editor/
├── backend/                 # الواجهة الخلفية (Flask)
│   ├── src/
│   │   ├── routes/         # مسارات API
│   │   ├── services/       # خدمات التكامل
│   │   ├── models/         # نماذج قاعدة البيانات
│   │   └── main.py         # نقطة الدخول الرئيسية
│   ├── assets/             # الأصول (اللوجو الافتراضي)
│   ├── uploads/            # مجلد رفع الملفات
│   ├── outputs/            # مجلد الملفات المعالجة
│   └── requirements.txt    # تبعيات Python
├── frontend/               # الواجهة الأمامية (React)
│   ├── src/
│   │   ├── components/     # مكونات React
│   │   ├── assets/         # الأصول الثابتة
│   │   └── App.jsx         # المكون الرئيسي
│   ├── public/             # الملفات العامة
│   └── package.json        # تبعيات Node.js
└── README.md               # هذا الملف
```

## 🔧 التكوين

### إعداد AWS S3
1. إنشاء حساب AWS
2. إنشاء S3 Bucket
3. تكوين مفاتيح الوصول
4. تحديث إعدادات MCP

### إعداد اللوجو
1. وضع ملف اللوجو في `backend/assets/logo.png`
2. يفضل أن يكون اللوجو بصيغة PNG مع خلفية شفافة
3. الحجم المقترح: 200x80 بكسل

## 📖 استخدام API

### رفع فيديو
```bash
POST /api/video/upload
Content-Type: multipart/form-data

{
  "video": [ملف الفيديو]
}
```

### معالجة فيديو
```bash
POST /api/video/process
Content-Type: application/json

{
  "file_id": "معرف الملف",
  "logo_position": "bottom-right",
  "logo_opacity": 0.8,
  "logo_size_ratio": 0.15
}
```

### تحميل فيديو معالج
```bash
GET /api/video/download/[اسم الملف]
```

## 🎯 الاستخدام

1. **رفع الفيديو**: اختر ملف فيديو من جهازك
2. **تخصيص اللوجو**: اختر موضع اللوجو، الشفافية، والحجم
3. **معاينة**: شاهد موضع اللوجو المتوقع على الفيديو
4. **معالجة**: اضغط على "معالجة الفيديو" لبدء العملية
5. **تحميل**: احصل على رابط التحميل المباشر

## 🔮 الميزات المستقبلية

- [ ] دعم تنسيقات فيديو إضافية
- [ ] إضافة تأثيرات متحركة للوجو
- [ ] دعم عدة لوجوهات في فيديو واحد
- [ ] إضافة نصوص وتأثيرات نصية
- [ ] تكامل مع منصات التواصل الاجتماعي
- [ ] معالجة مجمعة للفيديوهات
- [ ] لوحة تحكم إدارية
- [ ] نظام مصادقة المستخدمين
- [ ] إحصائيات الاستخدام

## 🤝 المساهمة

نرحب بالمساهمات! يرجى اتباع الخطوات التالية:

1. Fork المشروع
2. إنشاء فرع للميزة الجديدة (`git checkout -b feature/AmazingFeature`)
3. Commit التغييرات (`git commit -m 'Add some AmazingFeature'`)
4. Push إلى الفرع (`git push origin feature/AmazingFeature`)
5. فتح Pull Request

## 📄 الترخيص

هذا المشروع مرخص تحت رخصة MIT - راجع ملف [LICENSE](LICENSE) للتفاصيل.

## 👨‍💻 المطور

**AZURA WORLD Team**
- GitHub: [@OMAR3lwafi](https://github.com/OMAR3lwafi)

## 🙏 شكر وتقدير

- [Creatomate](https://creatomate.com) للإلهام في التصميم
- [MoviePy](https://zulko.github.io/moviepy/) لمعالجة الفيديو
- [React](https://reactjs.org/) لإطار العمل الأمامي
- [Flask](https://flask.palletsprojects.com/) لإطار العمل الخلفي
- [Tailwind CSS](https://tailwindcss.com/) للتصميم

---

<div align="center">
  <strong>صُنع بـ ❤️ في المملكة العربية السعودية</strong>
</div>

