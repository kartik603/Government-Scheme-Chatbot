# 🇮🇳 Government Schemes Chatbot - Enhanced Edition

**A smart NLP-powered chatbot to help Indians discover and compare government assistance schemes with beautiful table-based results display.**

---

## 🎯 What's New in This Version

✨ **Major Enhancements**:
- **35 government schemes** (from 11) across 13 categories
- **Table-based results display** - All info in easy-to-read tables
- **3-tab interface** - Search, Browse, Help
- **8 data fields per scheme** - Complete scheme information
- **100k+ large dataset** - For scalability testing
- **Advanced filtering** - Category, State, and name search
- **Professional UI** - Gradient design, responsive layout

---

## 🚀 Quick Start

### 1. Launch the App
```bash
cd d:\government_scheme
.winvenv\Scripts\python.exe -m streamlit run streamlit_app.py
```

**Opens at**: `http://localhost:8501`

### 2. Try These Queries

**In Search Tab**:
```
"Schemes for farmers in Maharashtra"
"Top 5 health schemes"
"PM Kisan Yojana vs Ayushman Bharat"
"Women eligibility"
```

---

## 🌐 Deploy (Flask Web App)

This repository now includes deployment files for Flask:

- `Procfile` for Heroku/Railway-compatible launch
- `render.yaml` for Render one-click deploy
- `web_app.py` reads `PORT`, `HOST`, and `FLASK_DEBUG` from environment

### Run Production-Style Locally
```bash
cd d:\government_scheme
pip install -r requirements.txt
gunicorn -w 2 -k gthread -b 0.0.0.0:5000 web_app:app
```

### Render Deployment
1. Push this repo to GitHub.
2. In Render, create a new Web Service from the repo.
3. Render auto-detects `render.yaml` and uses:
	- Build: `pip install -r requirements.txt`
	- Start: `gunicorn -w 2 -k gthread -b 0.0.0.0:$PORT web_app:app`

### Railway/Heroku-Style Deployment
`Procfile` already defines:
`web: gunicorn -w 2 -k gthread -b 0.0.0.0:${PORT:-5000} web_app:app`

Note: `user_data.json` is file-based local storage and may reset on free hosting restarts.

**In Browse Tab**:
- Filter by Category (Agriculture, Health, Women, Business, etc.)
- Filter by State (Maharashtra, UP, Karnataka, etc.)
- Search by scheme name

---

## 📊 Dataset Stats

| Metric | Value |
|--------|-------|
| **Base Schemes** | 35 |
| **Categories** | 13 |
| **States** | 16 + All |
| **Data Fields** | 8 |
| **Large Dataset** | 100,001 rows |
| **Load Time** | <1 second |

---

## 🎨 User Interface

### Tab 1: 🔍 Search
- Chat-based scheme search with **table results**
- Message history and smart intent detection

### Tab 2: 📋 All Schemes  
- **3-level filtering** (Category, State, Name)
- Full dataset table with sortable columns
- Real-time results

### Tab 3: ❓ Help
- Usage examples, documentation, and tips

---

## ✨ Key Features

- ✅ Typo correction ("schem" → "scheme")
- ✅ Synonym expansion ("mahila" → "women")
- ✅ Smart filtering (category + state extraction)
- ✅ Scheme comparison ("A vs B")
- ✅ Top-N results ("Top 5 schemes")
- ✅ Intent classification
- ✅ Explainable results
- ✅ Browse & filter interface
- ✅ Table export capability
- ✅ Large dataset support

---

## 💻 Technical Stack

- Python 3.12
- Streamlit 1.56.0
- Pure-Python NLP (no ML library dependencies)
- Custom TF-IDF, Naive Bayes, Levenshtein distance
- Token-based indexing for performance

---

## 📂 File Structure

```
government_scheme/
├── chatbot.py                    # NLP engine (600+ lines)
├── streamlit_app.py              # Web UI (150+ lines)
├── generate_large_dataset.py     # Dataset generator
├── main.py                       # CLI entry point
├── data/
│   ├── schemes.csv              # 35 complete schemes
│   └── schemes_large.csv        # 100k variants
├── ENHANCEMENTS.md              # Detailed improvements
├── UPGRADE_SUMMARY.md           # Feature checklist
└── TABLE_DISPLAY_DEMO.md        # Table format examples
```

---

## 🎓 Example Queries

### Search
```
"Schemes for farmers in Maharashtra"
"Health schemes in Tamil Nadu"
```

### Top-N
```
"Top 5 schemes for students"
"Top 10 health schemes"
```

### Comparison
```
"PM Kisan Yojana vs Kisan Credit Card"
```

### Eligibility
```
"Women eligibility in Maharashtra"
```

---

## 📈 Performance

| Operation | Time |
|-----------|------|
| Load base dataset (35) | <100ms |
| Query response | <100ms |
| Large dataset (100k) | <1 second |
| Filter application | <50ms |

---

## 📖 Documentation

1. **README.md** - Overview & quick start
2. **ENHANCEMENTS.md** - Detailed improvements
3. **UPGRADE_SUMMARY.md** - Complete feature list
4. **TABLE_DISPLAY_DEMO.md** - Table format examples

---

## 🚀 Government Schemes Covered

**Categories**: Agriculture, Health, Education, Women, Business, Youth, Labor, Housing, Elderly, Energy, Rural Development, Employment, Sanitation

**Sample Schemes**:
- PM Kisan Yojana (Agriculture)
- Ayushman Bharat - PM-JAY (Health)
- Mukhyamantri Ladki Bahin Yojana (Women)
- MUDRA Scheme (Business)
- National Apprenticeship Scheme (Youth)
- ...and 30+ more!

---

## ✅ Current Status

- ✅ 35 government schemes
- ✅ 3-tab web interface
- ✅ Table-based results
- ✅ 100k+ large dataset
- ✅ All NLP features active
- ✅ Server running on port 8501

---

**Last Updated**: April 25, 2026  
**Version**: 2.0 (Enhanced with Tables & Expanded Data)
- PM Kisan Yojana vs Kisan Credit Card
