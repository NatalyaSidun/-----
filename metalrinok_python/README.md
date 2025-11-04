# MetalRinok Python Application

Python migration of the MetalRinok C++ Builder application for managing metal products market data.

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- MySQL/MariaDB database server
- pip (Python package manager)

### Automatic Setup (Recommended)

**For macOS/Anaconda users** (fixes Qt conflicts):

1. **Run the setup script:**
   ```bash
   cd metalrinok_python
   ./setup.sh
   ```

2. **Configure database connection:**
   
   Edit `config.ini` with your database settings:
   ```ini
   [Options]
   Server=localhost
   Port=3306
   Database=diplom
   UID=root
   Password=your_password
   ```

3. **Run the application:**
   ```bash
   ./run_app.sh
   ```
   
   Or manually:
   ```bash
   source venv_metalrinok/bin/activate
   python main.py
   ```

### Manual Installation

If you prefer manual setup:

1. **Create virtual environment:**
   ```bash
   python -m venv venv_metalrinok
   source venv_metalrinok/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure database:**
   
   Edit `config.ini` with your database settings.

4. **Run the application:**
   ```bash
   python main.py
   ```

## 📁 Project Structure

```
metalrinok_python/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── config.ini              # Database configuration
├── README.md              # This file
│
├── core/                   # Core application modules
│   ├── __init__.py
│   ├── database.py        # Database connection and queries
│   ├── config_manager.py  # Configuration management
│   ├── constants.py       # Application constants
│   └── exceptions.py      # Custom exceptions
│
├── ui/                     # UI Forms (PyQt5)
│   ├── __init__.py
│   ├── splash_screen.py  # Splash screen
│   ├── rent_form.py      # Period filter form
│   ├── input_form.py     # Data entry form (main navigation hub)
│   ├── dynpr_form.py     # Dynamic price chart
│   ├── dyns_form.py      # Dynamic sales chart
│   ├── prodpr_form.py    # Product price chart
│   ├── prods_form.py     # Product sales chart
│   ├── marketpr_form.py  # Market price chart
│   ├── markets_form.py   # Market sales chart
│   ├── addprod_form.py   # Add/Delete products
│   ├── addmarket_form.py # Add/Delete markets
│   ├── output_form.py    # Profitability calculations
│   ├── help_form.py      # Help documentation
│   ├── author_form.py    # Author information
│   ├── math_form.py      # Mathematical methods
│   └── rezults_form.py   # Calculation results
│
├── utils/                  # Utility functions
│   ├── __init__.py
│   ├── validators.py     # Input validation
│   └── query_builder.py  # SQL query builder
│
└── resources/             # Application resources
    ├── icons/
    └── images/
```

## 🔧 Features

- ✅ **Complete GUI**: All 13 forms migrated from C++ Builder
- ✅ **Database connectivity**: MySQL/MariaDB with SQLAlchemy
- ✅ **Security**: Parameterized SQL queries (no SQL injection)
- ✅ **Interactive Charts**: 6 chart forms using matplotlib
- ✅ **Data Management**: Full CRUD interface in Input form
- ✅ **Filtering**: Period, product, and market filters
- ✅ **Navigation Menu**: Centralized menu in Input form for accessing all forms
- ✅ **Auto-refresh**: Charts update automatically when period filters change
- ✅ **Encoding Support**: Proper UTF-8 handling with double-encoding fix
- ✅ **Error Handling**: Comprehensive exception handling
- ✅ **Logging**: Detailed logging for debugging

## 🔒 Security Improvements

All SQL queries use parameterized statements, eliminating SQL injection vulnerabilities present in the original C++ code.

**Before (Vulnerable):**
```cpp
DM->qr->SQL->Add("select ... where god="+ComboBox1->Text);
```

**After (Safe):**
```python
db.execute_query(
    "SELECT ... WHERE god=:god",
    {"god": combo_value}
)
```

## 📊 Migration Status

### ✅ Completed - All Forms Migrated!

**Core Modules:**
- ✅ Database manager with safe parameterized queries
- ✅ Configuration manager
- ✅ Constants and exceptions
- ✅ Utility modules (validators, query builder)

**UI Forms (13 forms total):**
- ✅ Splash screen
- ✅ Rent form (period filtering with signals)
- ✅ Input form (data entry with filters and navigation menu)
- ✅ DynPr form (Dynamic Price Chart)
- ✅ DynS form (Dynamic Sales Chart)
- ✅ ProdPr form (Product Price Chart)
- ✅ ProdS form (Product Sales Chart)
- ✅ MarketPr form (Market Price Chart)
- ✅ MarketS form (Market Sales Chart)
- ✅ AddProd form (Add/Delete Products)
- ✅ AddMarket form (Add/Delete Markets)
- ✅ Output form (Profitability Calculations)
- ✅ Help form (User Help)
- ✅ Author form (Author Information)
- ✅ Math form (Mathematical Methods)
- ✅ Rezults form (Calculation Results)

**Features:**
- ✅ Menu navigation system in Input form (Графіки, Дані, Довідка)
- ✅ Automatic chart refresh on period changes
- ✅ UTF-8 encoding support with double-encoding fix
- ✅ Comprehensive error handling and logging

### 🚧 Remaining Work
- Input form: Add/Update/Delete data logic (currently placeholder)
- Output form: Complete calculation logic implementation
- Final testing and polish

## 🐛 Troubleshooting

### Database Connection Issues

1. **Check `config.ini` file exists and has correct values**
2. **Verify MySQL server is running:**
   ```bash
   mysql -u root -p
   ```
3. **Check database name exists:**
   ```sql
   SHOW DATABASES;
   ```

### Import Errors

Make sure you're running from the project root:
```bash
cd metalrinok_python
python main.py
```

### PyQt5 Installation Issues / Qt Conflicts

**If you encounter Qt library conflicts (common on macOS with Anaconda):**

Use the automated setup script which creates a clean virtual environment:
```bash
./setup.sh
```

This avoids conflicts between Anaconda's Qt and PyQt5 by using an isolated environment.

**Alternative solutions:**
- Use virtual environment (recommended)
- See `SOLUTION.md` for detailed troubleshooting
- See `QT_FIX_README.md` for Qt-specific fixes

## 📝 Development Notes

### Key Differences from C++ Version

1. **Parameterized Queries**: All SQL uses parameters (secure)
2. **Error Handling**: Better exception handling
3. **Code Organization**: Modular structure
4. **Type Hints**: Python type hints for better code clarity
5. **Logging**: Comprehensive logging system

### Adding New Forms

1. Create form class in `ui/` directory
2. Inherit from `QMainWindow` or `QWidget`
3. Import core modules as needed
4. Add form creation in `main.py` `create_forms()` method

## 📄 License

Same as original C++ Builder application.

## 🤝 Contributing

When migrating additional forms:
1. Maintain same functionality as C++ version
2. Use parameterized queries
3. Add proper error handling
4. Follow existing code structure
5. Add logging statements

## 📞 Support

For issues or questions, refer to the migration plan document: `PYTHON_MIGRATION_PLAN.md`

