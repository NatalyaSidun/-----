"""
Input Form (Data Entry Form)
Equivalent to Input_Unit in C++ Builder
Provides interface for entering and editing market product data
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QComboBox,
    QPushButton, QGroupBox, QTabWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QMessageBox, QListWidget,
    QListWidgetItem
)
from PyQt5.QtCore import Qt
import logging
from datetime import datetime

from core.database import get_database_manager
from core.constants import COMBOBOX_ALL_VALUE

logger = logging.getLogger(__name__)


class InputForm(QMainWindow):
    """
    Input/Data Entry Form
    Allows entering, editing, and filtering market product data
    """
    
    def __init__(self, rent_form=None, forms_dict=None, parent=None):
        """
        Initialize Input Form
        
        Args:
            rent_form: Reference to Rent_Form for filter coordination
            forms_dict: Dictionary with references to all forms for navigation
            parent: Parent widget
        """
        super().__init__(parent)
        self.rent_form = rent_form
        self.forms_dict = forms_dict or {}  # Store references to all forms
        self.db = get_database_manager()
        
        self.setWindowTitle("Вихідні дані")
        self.setGeometry(100, 100, 920, 620)
        
        # State variables
        self.current_year = None
        self.current_quarter = None
        self._init_current_period()
        
        self.setup_ui()
        self.load_initial_data()
    
    def _init_current_period(self):
        """Initialize current period (year and quarter)"""
        now = datetime.now()
        self.current_year = str(now.year)
        month = now.month
        if 1 <= month <= 3:
            self.current_quarter = "1"
        elif 4 <= month <= 6:
            self.current_quarter = "2"
        elif 7 <= month <= 9:
            self.current_quarter = "3"
        else:
            self.current_quarter = "4"
    
    def setup_ui(self):
        """Setup user interface"""
        # Create menu bar
        self.setup_menu_bar()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Title label
        title_label = QLabel("Вихідні дані по ринках збуту металопродукції")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 14pt; font-weight: bold; color: red;")
        layout.addWidget(title_label)
        
        # Create tab widget for different sections
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)
        
        # Tab 1: Data view and filter
        view_tab = QWidget()
        view_layout = QVBoxLayout(view_tab)
        
        # Filter group
        filter_group = QGroupBox("Фільтри")
        filter_layout = QVBoxLayout(filter_group)
        
        # Filter row 1: Quarter, Year, Product, Market
        filter_row1 = QHBoxLayout()
        filter_row1.addWidget(QLabel("Квартал:"))
        self.combo_quarter_filter = QComboBox()
        self.combo_quarter_filter.addItem(COMBOBOX_ALL_VALUE)
        filter_row1.addWidget(self.combo_quarter_filter)
        
        filter_row1.addWidget(QLabel("Рік:"))
        self.combo_year_filter = QComboBox()
        self.combo_year_filter.addItem(COMBOBOX_ALL_VALUE)
        filter_row1.addWidget(self.combo_year_filter)
        
        filter_row1.addWidget(QLabel("Продукт:"))
        self.combo_prod_filter = QComboBox()
        self.combo_prod_filter.addItem(COMBOBOX_ALL_VALUE)
        filter_row1.addWidget(self.combo_prod_filter)
        
        filter_row1.addWidget(QLabel("Ринок:"))
        self.combo_market_filter = QComboBox()
        self.combo_market_filter.addItem(COMBOBOX_ALL_VALUE)
        filter_row1.addWidget(self.combo_market_filter)
        
        filter_layout.addLayout(filter_row1)
        
        # Filter buttons
        filter_buttons = QHBoxLayout()
        self.btn_clear_filter = QPushButton("Скинути фільтри")
        self.btn_clear_filter.clicked.connect(self.clear_filters)
        filter_buttons.addWidget(self.btn_clear_filter)
        
        self.btn_apply_filter = QPushButton("Застосувати фільтр")
        self.btn_apply_filter.clicked.connect(self.apply_filter)
        filter_buttons.addWidget(self.btn_apply_filter)
        
        self.btn_current_period = QPushButton("Поточний період")
        self.btn_current_period.clicked.connect(self.set_current_period)
        filter_buttons.addWidget(self.btn_current_period)
        
        filter_buttons.addStretch()
        filter_layout.addLayout(filter_buttons)
        
        view_layout.addWidget(filter_group)
        
        # Data table
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(9)
        self.data_table.setHorizontalHeaderLabels([
            "Продукт", "Показник", "Значення", "Од. вим.",
            "Рік", "Квартал", "Ринок", "ID_MP", "ID_PER"
        ])
        self.data_table.horizontalHeader().setStretchLastSection(True)
        self.data_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.data_table.cellClicked.connect(self.on_cell_clicked)
        view_layout.addWidget(self.data_table)
        
        tab_widget.addTab(view_tab, "Перегляд даних")
        
        # Tab 2: Data entry
        entry_tab = QWidget()
        entry_layout = QVBoxLayout(entry_tab)
        
        # Entry group
        entry_group = QGroupBox("Введення даних")
        entry_form_layout = QVBoxLayout(entry_group)
        
        # Market selection
        market_row = QHBoxLayout()
        market_row.addWidget(QLabel("Ринок:"))
        self.combo_market = QComboBox()
        market_row.addWidget(self.combo_market)
        entry_form_layout.addLayout(market_row)
        
        # Product selection
        prod_row = QHBoxLayout()
        prod_row.addWidget(QLabel("Продукт:"))
        self.combo_prod = QComboBox()
        prod_row.addWidget(self.combo_prod)
        entry_form_layout.addLayout(prod_row)
        
        # Indicator selection
        indicator_row = QHBoxLayout()
        indicator_row.addWidget(QLabel("Показник:"))
        self.combo_indicator = QComboBox()
        indicator_row.addWidget(self.combo_indicator)
        entry_form_layout.addLayout(indicator_row)
        
        # Period selection
        period_row = QHBoxLayout()
        period_row.addWidget(QLabel("Квартал:"))
        self.combo_quarter = QComboBox()
        self.combo_quarter.addItems(["1", "2", "3", "4"])
        period_row.addWidget(self.combo_quarter)
        
        period_row.addWidget(QLabel("Рік:"))
        self.combo_year = QComboBox()
        period_row.addWidget(self.combo_year)
        entry_form_layout.addLayout(period_row)
        
        # Value input
        value_row = QHBoxLayout()
        value_row.addWidget(QLabel("Значення:"))
        self.edit_value = QLineEdit()
        self.edit_value.setValidator(None)  # Will add numeric validator
        value_row.addWidget(self.edit_value)
        entry_form_layout.addLayout(value_row)
        
        # Entry buttons
        entry_buttons = QHBoxLayout()
        self.btn_add = QPushButton("Додати/Оновити")
        self.btn_add.clicked.connect(self.add_or_update_data)
        entry_buttons.addWidget(self.btn_add)
        
        self.btn_delete = QPushButton("Видалити")
        self.btn_delete.clicked.connect(self.delete_selected_data)
        entry_buttons.addWidget(self.btn_delete)
        entry_buttons.addStretch()
        
        entry_form_layout.addLayout(entry_buttons)
        entry_layout.addWidget(entry_group)
        
        # Calculations group
        calc_group = QGroupBox("Обчислення")
        calc_layout = QVBoxLayout(calc_group)
        
        # CheckListBoxes for market and product selection
        check_layout = QHBoxLayout()
        
        # Markets checklist
        market_check_group = QGroupBox("Вибір ринків")
        market_check_layout = QVBoxLayout(market_check_group)
        self.market_list = QListWidget()
        market_check_layout.addWidget(self.market_list)
        check_layout.addWidget(market_check_group)
        
        # Products checklist
        prod_check_group = QGroupBox("Вибір продуктів")
        prod_check_layout = QVBoxLayout(prod_check_group)
        self.prod_list = QListWidget()
        prod_check_layout.addWidget(self.prod_list)
        check_layout.addWidget(prod_check_group)
        
        calc_layout.addLayout(check_layout)
        
        # Calculation period
        calc_period_row = QHBoxLayout()
        calc_period_row.addWidget(QLabel("Квартал:"))
        self.combo_calc_quarter = QComboBox()
        self.combo_calc_quarter.addItems(["1", "2", "3", "4"])
        calc_period_row.addWidget(self.combo_calc_quarter)
        
        calc_period_row.addWidget(QLabel("Рік:"))
        self.combo_calc_year = QComboBox()
        calc_period_row.addWidget(self.combo_calc_year)
        
        self.btn_current_calc_period = QPushButton("Поточний період")
        self.btn_current_calc_period.clicked.connect(self.set_current_calc_period)
        calc_period_row.addWidget(self.btn_current_calc_period)
        calc_period_row.addStretch()
        calc_layout.addLayout(calc_period_row)
        
        # Calculate button
        self.btn_calculate = QPushButton("Обчислити показники")
        self.btn_calculate.clicked.connect(self.calculate_indicators)
        calc_layout.addWidget(self.btn_calculate)
        
        entry_layout.addWidget(calc_group)
        entry_layout.addStretch()
        
        tab_widget.addTab(entry_tab, "Введення даних")
        
        # Create menu bar
        self.create_menu_bar()
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # Data menu
        data_menu = menubar.addMenu("Дані")
        data_menu.addAction("Додати продукт", self.show_add_prod)
        data_menu.addAction("Додати ринок", self.show_add_market)
        data_menu.addSeparator()
        data_menu.addAction("Вихід", self.close)
        
        # View menu
        view_menu = menubar.addMenu("Вид")
        view_menu.addAction("Збільшити", lambda: self.resize(920, 620))
        view_menu.addAction("Зменшити", lambda: self.resize(920, 525))
        
        # Help menu
        help_menu = menubar.addMenu("Довідка")
        help_menu.addAction("Про автора", self.show_author)
        help_menu.addAction("Допомога", self.show_help)
        help_menu.addAction("Методика розрахунку", self.show_methodology)
    
    def load_initial_data(self):
        """Load initial data from database"""
        try:
            logger.info("Loading initial data for InputForm")
            # Load markets (data is already in Ukrainian, no need for fix_text_encoding)
            markets = self.db.execute_query(
                "SELECT nam_market FROM market ORDER BY nam_market"
            )
            market_names = [row['nam_market'] for row in markets] if markets else []
            
            for combo in [self.combo_market, self.combo_market_filter]:
                combo.addItems(market_names)
            
            # Load markets to checklist
            self.market_list.clear()
            for market in market_names:
                item = QListWidgetItem(market)
                item.setCheckState(Qt.Checked)
                self.market_list.addItem(item)
            
            # Load products (data is already in Ukrainian)
            products = self.db.execute_query(
                "SELECT nam_prod FROM prod ORDER BY nam_prod"
            )
            prod_names = [row['nam_prod'] for row in products] if products else []
            
            for combo in [self.combo_prod, self.combo_prod_filter]:
                combo.addItems(prod_names)
            
            # Load products to checklist
            self.prod_list.clear()
            for prod in prod_names:
                item = QListWidgetItem(prod)
                item.setCheckState(Qt.Checked)
                self.prod_list.addItem(item)
            
            # Load indicators (id_pokaz in 0,1,6 and external indicators 100-103) - data is already in Ukrainian
            indicators = self.db.execute_query(
                "SELECT nam_pokaz FROM pokaz WHERE id_pokaz IN (0, 1, 6, 100, 101, 102, 103) ORDER BY id_pokaz"
            )
            indicator_names = [row['nam_pokaz'] for row in indicators] if indicators else []
            self.combo_indicator.addItems(indicator_names)
            
            # Load years
            years = self.db.execute_query("SELECT DISTINCT god FROM period ORDER BY god DESC")
            year_list = [str(row['god']) for row in years] if years else []
            
            for combo in [self.combo_year, self.combo_year_filter, self.combo_calc_year]:
                combo.addItems(year_list)
            
            # Load quarters from database
            quarters = self.db.execute_query("SELECT DISTINCT kvrt FROM period ORDER BY kvrt")
            quarter_list = [str(row['kvrt']) for row in quarters] if quarters else []
            
            # Add quarters to filter combo box
            self.combo_quarter_filter.addItems(quarter_list)
            
            # Ensure current period exists in database
            self._ensure_period_exists(self.current_year, self.current_quarter)
            
            logger.info(f"Loaded {len(market_names)} markets, {len(prod_names)} products, {len(indicator_names)} indicators")
            
            # Load and display data
            self.apply_filter()
            
        except Exception as e:
            logger.error(f"Error loading initial data: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка завантаження даних:\n{str(e)}")
    
    def setup_menu_bar(self):
        """Setup menu bar with navigation to all forms"""
        menu_bar = self.menuBar()
        
        # Graphs menu
        graphs_menu = menu_bar.addMenu("Графіки")
        
        # Dynamic charts
        graphs_menu.addAction("Динаміка цін", lambda: self.show_form('dynpr_form'))
        graphs_menu.addAction("Динаміка продажів", lambda: self.show_form('dyns_form'))
        graphs_menu.addSeparator()
        
        # Product charts
        graphs_menu.addAction("Ціни по продуктах", lambda: self.show_form('prodpr_form'))
        graphs_menu.addAction("Продажі по продуктах", lambda: self.show_form('prods_form'))
        graphs_menu.addSeparator()
        
        # Market charts
        graphs_menu.addAction("Ціни по ринках", lambda: self.show_form('marketpr_form'))
        graphs_menu.addAction("Продажі по ринках", lambda: self.show_form('markets_form'))
        
        # Data menu
        data_menu = menu_bar.addMenu("Дані")
        data_menu.addAction("Додати продукт", lambda: self.show_form('addprod_form'))
        data_menu.addAction("Додати ринок", lambda: self.show_form('addmarket_form'))
        data_menu.addSeparator()
        data_menu.addAction("Розрахунок рентабельності", lambda: self.show_form('output_form'))
        data_menu.addAction("Результати розрахунків", lambda: self.show_form('rezults_form'))
        
        # Help menu
        help_menu = menu_bar.addMenu("Довідка")
        help_menu.addAction("Довідка", lambda: self.show_form('help_form'))
        help_menu.addAction("Математичні розрахунки", lambda: self.show_form('math_form'))
        help_menu.addSeparator()
        help_menu.addAction("Про автора", lambda: self.show_form('author_form'))
    
    def show_form(self, form_key):
        """
        Show specified form
        
        Args:
            form_key: Key in forms_dict to identify which form to show
        """
        if form_key in self.forms_dict:
            form = self.forms_dict[form_key]
            if form:
                form.show()
                form.raise_()  # Bring to front
                form.activateWindow()  # Activate
            else:
                QMessageBox.warning(self, "Увага", f"Форма '{form_key}' не ініціалізована")
        else:
            QMessageBox.warning(self, "Увага", f"Форма '{form_key}' не знайдена")
    
    def _ensure_period_exists(self, year: str, quarter: str):
        """Ensure period exists in database, create if not"""
        try:
            result = self.db.execute_query(
                "SELECT id_per FROM period WHERE god = :year AND kvrt = :quarter",
                {'year': int(year), 'quarter': int(quarter)}
            )
            
            if not result:
                # Create period - use raw SQL execution
                try:
                    from sqlalchemy import text
                    with self.db.engine.connect() as conn:
                        conn.execute(
                            text("INSERT INTO period (god, kvrt) VALUES (:year, :quarter)"),
                            {'year': int(year), 'quarter': int(quarter)}
                        )
                        conn.commit()
                    logger.info(f"Created period: {year} Q{quarter}")
                except Exception as insert_error:
                    # Period might already exist from concurrent operation
                    logger.debug(f"Could not create period (might already exist): {insert_error}")
        except Exception as e:
            logger.warning(f"Error ensuring period exists: {e}")
    
    def apply_filter(self):
        """Apply filter to data table"""
        try:
            quarter = self.combo_quarter_filter.currentText()
            year = self.combo_year_filter.currentText()
            product = self.combo_prod_filter.currentText()
            market = self.combo_market_filter.currentText()
            
            # Build query - data is already in Ukrainian and properly encoded
            query = """
                SELECT 
                    (SELECT nam_prod FROM prod WHERE prod.id_prod = market_prod.id_prod) as nam_prod,
                    (SELECT nam_pokaz FROM pokaz WHERE pokaz.id_pokaz = market_prod.id_pokaz) as nam_pokaz,
                    val_pokaz,
                    (SELECT ed_izm_p FROM pokaz WHERE pokaz.id_pokaz = market_prod.id_pokaz) as ed_izm,
                    id_mp, id_market, id_prod, id_pokaz, id_per,
                    (SELECT god FROM period WHERE period.id_per = market_prod.id_per) as god,
                    (SELECT kvrt FROM period WHERE period.id_per = market_prod.id_per) as kvrt,
                    (SELECT nam_market FROM market WHERE market.id_market = market_prod.id_market) as nam_market
                FROM market_prod
                WHERE market_prod.id_pokaz IN (0, 1, 6, 100, 101, 102, 103)
            """
            
            params = {}
            conditions = []
            
            # Add period filters (year and quarter)
            period_conditions = []
            if year and year != COMBOBOX_ALL_VALUE:
                params['year'] = int(year)
                period_conditions.append("god = :year")
            
            if quarter and quarter != COMBOBOX_ALL_VALUE:
                params['quarter'] = int(quarter)
                period_conditions.append("kvrt = :quarter")
            
            # Combine period filters
            if period_conditions:
                period_filter = "id_per IN (SELECT id_per FROM period WHERE " + " AND ".join(period_conditions) + ")"
                conditions.append(period_filter)
            
            # Add product filter (data is already in Ukrainian)
            if product and product != COMBOBOX_ALL_VALUE:
                product_subquery = "SELECT id_prod FROM prod WHERE nam_prod = :product"
                conditions.append(f"id_prod = ({product_subquery})")
                params['product'] = product
            
            # Add market filter (data is already in Ukrainian)
            if market and market != COMBOBOX_ALL_VALUE:
                market_subquery = "SELECT id_market FROM market WHERE nam_market = :market"
                conditions.append(f"id_market = ({market_subquery})")
                params['market'] = market
            
            if conditions:
                query += " AND " + " AND ".join(conditions)
            
            query += " ORDER BY god, kvrt, nam_prod, nam_pokaz"
            
            results = self.db.execute_query(query, params)
            
            # Populate table
            self.data_table.setRowCount(len(results) if results else 0)
            
            if results:
                for row_idx, row in enumerate(results):
                    self.data_table.setItem(row_idx, 0, QTableWidgetItem(str(row.get('nam_prod', ''))))
                    self.data_table.setItem(row_idx, 1, QTableWidgetItem(str(row.get('nam_pokaz', ''))))
                    self.data_table.setItem(row_idx, 2, QTableWidgetItem(str(row.get('val_pokaz', ''))))
                    self.data_table.setItem(row_idx, 3, QTableWidgetItem(str(row.get('ed_izm', ''))))
                    self.data_table.setItem(row_idx, 4, QTableWidgetItem(str(row.get('god', ''))))
                    self.data_table.setItem(row_idx, 5, QTableWidgetItem(str(row.get('kvrt', ''))))
                    self.data_table.setItem(row_idx, 6, QTableWidgetItem(str(row.get('nam_market', ''))))
                    self.data_table.setItem(row_idx, 7, QTableWidgetItem(str(row.get('id_mp', ''))))
                    self.data_table.setItem(row_idx, 8, QTableWidgetItem(str(row.get('id_per', ''))))
            
            logger.info(f"Loaded {len(results) if results else 0} records")
            
        except Exception as e:
            logger.error(f"Error applying filter: {e}")
            QMessageBox.critical(self, "Помилка", f"Помилка застосування фільтра:\n{str(e)}")
    
    def clear_filters(self):
        """Clear all filters"""
        self.combo_quarter_filter.setCurrentText(COMBOBOX_ALL_VALUE)
        self.combo_year_filter.setCurrentText(COMBOBOX_ALL_VALUE)
        self.combo_prod_filter.setCurrentText(COMBOBOX_ALL_VALUE)
        self.combo_market_filter.setCurrentText(COMBOBOX_ALL_VALUE)
        self.apply_filter()
    
    def set_current_period(self):
        """Set current period in filter"""
        self.combo_year_filter.setCurrentText(self.current_year)
        self.combo_quarter_filter.setCurrentText(self.current_quarter)
    
    def set_current_calc_period(self):
        """Set current period in calculation"""
        self.combo_calc_year.setCurrentText(self.current_year)
        self.combo_calc_quarter.setCurrentText(self.current_quarter)
    
    def on_cell_clicked(self, row: int, column: int):
        """Handle cell click - populate entry form"""
        if row < 0 or row >= self.data_table.rowCount():
            return
        
        try:
            nam_market = self.data_table.item(row, 6).text()
            nam_prod = self.data_table.item(row, 0).text()
            nam_pokaz = self.data_table.item(row, 1).text()
            kvrt = self.data_table.item(row, 5).text()
            god = self.data_table.item(row, 4).text()
            
            self.combo_market.setCurrentText(nam_market)
            self.combo_prod.setCurrentText(nam_prod)
            self.combo_indicator.setCurrentText(nam_pokaz)
            self.combo_quarter.setCurrentText(kvrt)
            self.combo_year.setCurrentText(god)
            
            # Set value
            value = self.data_table.item(row, 2).text()
            self.edit_value.setText(value)
            
        except Exception as e:
            logger.error(f"Error handling cell click: {e}")
    
    def add_or_update_data(self):
        """Add or update data record"""
        # TODO: Implement add/update logic
        QMessageBox.information(self, "Інформація", "Функція в розробці")
    
    def delete_selected_data(self):
        """Delete selected data record"""
        # TODO: Implement delete logic
        QMessageBox.information(self, "Інформація", "Функція в розробці")
    
    def calculate_indicators(self):
        """Calculate aggregated indicators"""
        # TODO: Implement calculation logic (complex!)
        QMessageBox.information(self, "Інформація", "Функція в розробці")
    
    def show_add_prod(self):
        """Show add product form"""
        QMessageBox.information(self, "Інформація", "Форма додавання продукту в розробці")
    
    def show_add_market(self):
        """Show add market form"""
        QMessageBox.information(self, "Інформація", "Форма додавання ринку в розробці")
    
    def show_author(self):
        """Show author information"""
        QMessageBox.information(self, "Про автора", "Інформація про автора")
    
    def show_help(self):
        """Show help"""
        QMessageBox.information(self, "Допомога", "Довідка по програмі")
    
    def show_methodology(self):
        """Show calculation methodology"""
        QMessageBox.information(self, "Методика розрахунку", "Методика розрахунку показників")

