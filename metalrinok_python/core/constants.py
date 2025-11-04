"""
Application Constants
Equivalent to hardcoded values in C++ Builder code
"""

# Indicator IDs (id_pokaz) - из таблицы MySQL `pokaz`
# Правильный маппинг показателей:
ID_POKAZ_PRICE = 0         # Оптовая цена, грн/т
ID_POKAZ_UNIT_COST = 1     # Удельная себестоимость, грн/т
ID_POKAZ_VAR_COST = 2      # Удельные переменные затраты, грн/т
ID_POKAZ_PROFITAB_PROD = 3 # Рентабельность продукции, %
ID_POKAZ_PROFITAB_SALES = 4 # Рентабельность продаж, %
ID_POKAZ_FIXED_TOTAL = 5   # Постоянные затраты (весь объём), тыс. грн
ID_POKAZ_VOLUME = 6        # Объём, т
ID_POKAZ_SHARE = 7         # Доля продукции на сегмент
ID_POKAZ_UNIT_FIXED = 8    # Удельные постоянные

# External indicators (from external data sources)
ID_POKAZ_PPI_C24 = 100     # PPI NACE C24 (index, 2015=100)
ID_POKAZ_REBAR = 101       # Steel Rebar price (USD/t)
ID_POKAZ_HRC = 102         # Hot-rolled coil price (USD/t)
ID_POKAZ_EURUSD = 103      # EUR/USD exchange rate

# Legacy aliases for backward compatibility (deprecated - use above)
ID_POKAZ_MARKET = 2        # Alias for ID_POKAZ_VAR_COST (deprecated)

# ComboBox default values
COMBOBOX_ALL_VALUE = "Всі"
COMBOBOX_DEFAULT_TEXT = "Обрано!"

# Application constants
APPLICATION_NAME = "MetalRinok"
APPLICATION_VERSION = "1.0.0"
ONE_INSTANCE_MUTEX = "OneInstanceAllowed"

# Error messages (Ukrainian)
ERROR_CONNECTION = "Помилка підключення! Перевірте налаштування в config.ini!"
ERROR_INSTANCE = "Додаток вже запущено!"
MESSAGE_DELETE = "Ви дійсно хочете видалити виділений запис?"
MESSAGE_SUCCESS = "Успішно!"

# SQL query timeouts
QUERY_TIMEOUT = 30  # seconds

