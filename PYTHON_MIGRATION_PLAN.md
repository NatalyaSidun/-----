# Python Migration Plan: MetalRinok Project

## 📋 Overview

This document outlines the migration strategy from **C++ Builder (VCL)** to **Python** while maintaining the same functionality and user experience.

---

## 🎯 Migration Goals

1. ✅ **Functional Equivalence**: All features must work identically
2. ✅ **Database Compatibility**: Same MySQL database schema
3. ✅ **UI Similarity**: Maintain similar look and feel
4. ✅ **Performance**: Comparable or better performance
5. ✅ **Security**: Fix SQL injection vulnerabilities during migration
6. ✅ **Maintainability**: Improve code structure and documentation

---

## 📚 Technology Stack Mapping

### C++ Builder → Python Equivalent

| C++ Builder Component | Python Library | Version | Notes |
|----------------------|----------------|---------|-------|
| **VCL Forms** | **PyQt5** or **PySide6** | Latest | Modern, powerful, similar to VCL |
| **TChart** | **matplotlib** | 3.7+ | Industry standard for charts |
| **ADO/ODBC Database** | **PyMySQL** + **SQLAlchemy** | Latest | Safe, parameterized queries |
| **TIniFile** | **configparser** | Built-in | Configuration file handling |
| **TStringList** | **list/dict** | Built-in | Native Python data structures |
| **Exception Handling** | **try/except** | Built-in | Python native exceptions |
| **Threading** | **threading/multiprocessing** | Built-in | Better than C++ Builder |
| **File Dialogs** | **tkinter.filedialog** | Built-in | Or use PyQt file dialogs |

### Recommended Python Libraries

```txt
PyQt5>=5.15.0        # GUI Framework (or PySide6)
matplotlib>=3.7.0     # Charts and graphs
PyMySQL>=1.0.0       # MySQL database driver
SQLAlchemy>=2.0.0    # ORM for safe queries
configparser         # Config file handling (built-in)
```

---

## 🏗️ Architecture Design

### Project Structure

```
metalrinok_python/
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── config.ini                 # Configuration file (same as C++)
├── README.md                  # Setup instructions
│
├── core/                      # Core application modules
│   ├── __init__.py
│   ├── database.py           # Database connection and queries
│   ├── config_manager.py     # Configuration management
│   ├── constants.py          # Application constants
│   └── exceptions.py         # Custom exceptions
│
├── models/                    # Data models (SQLAlchemy ORM)
│   ├── __init__.py
│   ├── period.py             # Period model
│   ├── product.py            # Product model
│   ├── market.py             # Market model
│   ├── indicator.py          # Indicator (pokaz) model
│   └── gen_itog.py           # General totals model
│
├── ui/                        # UI Forms (PyQt5)
│   ├── __init__.py
│   ├── splash_screen.py      # Splash screen
│   ├── main_window.py        # Main application window
│   ├── input_form.py        # Data input form
│   ├── rent_form.py         # Filter/range form
│   ├── dynpr_form.py        # Dynamic price chart
│   ├── dyns_form.py         # Dynamic sales chart
│   ├── prodpr_form.py       # Product price chart
│   ├── prods_form.py        # Product sales chart
│   ├── marketpr_form.py     # Market price chart
│   ├── markets_form.py      # Market sales chart
│   ├── addprod_form.py      # Add product form
│   ├── addmarket_form.py    # Add market form
│   ├── output_form.py       # Output form
│   ├── help_form.py         # Help dialog
│   ├── author_form.py       # About/Author dialog
│   ├── math_form.py         # Math calculations form
│   └── rezults_form.py      # Results form
│
├── utils/                     # Utility functions
│   ├── __init__.py
│   ├── validators.py        # Input validation
│   ├── query_builder.py     # SQL query builder (parameterized)
│   └── logger.py            # Logging utilities
│
└── resources/                # Application resources
    ├── icons/
    └── images/
```

---

## 🔄 Component Migration Strategy

### 1. Database Module (DM_Unit → database.py)

**C++ Code Pattern:**
```cpp
DM->qr->SQL->Clear();
DM->qr->SQL->Add("select ... from ... where id="+value);
DM->qr->Open();
```

**Python Equivalent (SAFE):**
```python
# Using SQLAlchemy with parameterized queries
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

engine = create_engine('mysql+pymysql://user:pass@host/db')
session = sessionmaker(bind=engine)()

# Parameterized query (safe from SQL injection)
result = session.execute(
    text("SELECT ... FROM ... WHERE id=:id"),
    {"id": value}
)
```

**Key Improvements:**
- ✅ Parameterized queries (no SQL injection)
- ✅ Connection pooling
- ✅ Better error handling
- ✅ Type safety

---

### 2. Forms (VCL Forms → PyQt5)

**C++ Builder Pattern:**
```cpp
class TDynPr_Form : public TForm {
    TChart *Chart1;
    TFastLineSeries *DSeriesPr;
    void __fastcall FormActivate(TObject *Sender);
};
```

**Python Equivalent:**
```python
from PyQt5.QtWidgets import QMainWindow, QWidget
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg

class DynPrForm(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        # Create matplotlib chart
        self.figure = plt.Figure()
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.setCentralWidget(self.canvas)
        
    def form_activate(self):
        # Load and display data
        pass
```

---

### 3. Charts (TChart → matplotlib)

**C++ Builder:**
```cpp
DSeriesPr->Add(value, label);
Chart1->SaveToBitmapFile(filename);
```

**Python Equivalent:**
```python
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

fig, ax = plt.subplots()
ax.plot(x_data, y_data, label='Price')
ax.set_xlabel('Period')
ax.set_ylabel('Price')
plt.savefig(filename, dpi=300, bbox_inches='tight')
```

---

### 4. Configuration (TIniFile → configparser)

**C++ Builder:**
```cpp
TIniFile *Ini = new TIniFile("config.ini");
String value = Ini->ReadString("Options", "Password", "Def");
```

**Python Equivalent:**
```python
import configparser

config = configparser.ConfigParser()
config.read('config.ini')
password = config.get('Options', 'Password', fallback='Def')
```

---

## 📝 Migration Checklist

### Phase 1: Foundation (Week 1)
- [x] Create migration plan
- [ ] Set up Python project structure
- [ ] Create database module with safe queries
- [ ] Create configuration manager
- [ ] Create constants file
- [ ] Set up logging

### Phase 2: Core Forms (Week 2)
- [ ] Migrate splash screen
- [ ] Create main window framework
- [ ] Migrate database connection handling
- [ ] Test database connectivity

### Phase 3: Data Forms (Week 3-4)
- [ ] Migrate Input_Form (data entry)
- [ ] Migrate Rent_Form (filtering)
- [ ] Migrate AddProd_Form
- [ ] Migrate AddMarket_Form
- [ ] Migrate Output_Form

### Phase 4: Chart Forms (Week 5-6)
- [ ] Migrate DynPr_Form (dynamic price chart)
- [ ] Migrate DynS_Form (dynamic sales chart)
- [ ] Migrate ProdPr_Form
- [ ] Migrate ProdS_Form
- [ ] Migrate MarketPr_Form
- [ ] Migrate MarketS_Form

### Phase 5: Utility Forms (Week 7)
- [ ] Migrate Help_Form
- [ ] Migrate Author_Form
- [ ] Migrate Math_Form
- [ ] Migrate Rezults_Form

### Phase 6: Integration & Testing (Week 8)
- [ ] Integrate all forms
- [ ] Test all functionality
- [ ] Fix bugs
- [ ] Performance optimization
- [ ] Documentation

---

## 🔒 Security Improvements

### SQL Injection Fixes

**Before (Vulnerable):**
```cpp
DM->qr->SQL->Add("select ... where god="+ComboBox1->Text);
```

**After (Safe):**
```python
session.execute(
    text("SELECT ... WHERE god=:god"),
    {"god": combo_box_value}
)
```

All queries will use parameterized statements.

---

## 📊 Form Migration Priority

### High Priority (Core Functionality)
1. **database.py** - Database connection (needed by all)
2. **input_form.py** - Data entry (primary function)
3. **rent_form.py** - Filtering (used by charts)
4. **dynpr_form.py** - Price charts (main visualization)

### Medium Priority
5. **dyns_form.py** - Sales charts
6. **prodpr_form.py** - Product price charts
7. **prods_form.py** - Product sales charts
8. **marketpr_form.py** - Market price charts
9. **markets_form.py** - Market sales charts

### Low Priority (Utilities)
10. **addprod_form.py** - Add product
11. **addmarket_form.py** - Add market
12. **output_form.py** - Output
13. **help_form.py** - Help
14. **author_form.py** - About
15. **math_form.py** - Calculations
16. **rezults_form.py** - Results

---

## 🧪 Testing Strategy

1. **Unit Tests**: Test each module independently
2. **Integration Tests**: Test form interactions
3. **Database Tests**: Verify all queries work correctly
4. **UI Tests**: Verify all user interactions
5. **Performance Tests**: Compare with C++ version

---

## 📦 Deployment

### Requirements
- Python 3.8+
- MySQL/MariaDB server
- PyQt5 libraries

### Installation
```bash
pip install -r requirements.txt
python main.py
```

---

## 🔄 Data Compatibility

- **Database**: Same MySQL schema, no changes needed
- **Config File**: Compatible with existing `config.ini`
- **Data Format**: All data formats preserved

---

## 📈 Performance Considerations

1. **Database Connections**: Use connection pooling
2. **Chart Rendering**: Optimize matplotlib for large datasets
3. **UI Responsiveness**: Use QThread for long operations
4. **Memory Management**: Python GC handles this automatically

---

## 🎓 Migration Notes

- All Russian text preserved (UTF-8 encoding)
- All business logic maintained
- Improved error handling
- Better code organization
- Modern Python best practices applied

---

**Status**: Planning Complete → Ready for Implementation  
**Next Step**: Create project structure and core modules

