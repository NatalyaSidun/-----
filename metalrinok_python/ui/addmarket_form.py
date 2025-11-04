"""
Add Market Form
Equivalent to AddMarket_Unit in C++ Builder
Allows adding new markets to the database
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QMenuBar, QHeaderView
)
from PyQt5.QtGui import QShowEvent
from core.database import get_database_manager, fix_text_encoding
from core.constants import MESSAGE_DELETE
import logging

logger = logging.getLogger(__name__)


class AddMarketForm(QMainWindow):
    """
    Add Market Form
    Equivalent to TAddMarket_Form
    Allows adding and deleting markets
    """
    
    def __init__(self, input_form=None, parent=None):
        """
        Initialize Add Market Form
        
        Args:
            input_form: Reference to InputForm for updating market lists
            parent: Parent widget
        """
        super().__init__(parent)
        self.input_form = input_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Додати ринок")
        self.setGeometry(200, 200, 500, 400)
        
        self.setup_ui()
        self.load_markets()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Input section
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Назва ринку:"))
        self.market_edit = QLineEdit()
        input_layout.addWidget(self.market_edit)
        self.add_button = QPushButton("Додати")
        self.add_button.clicked.connect(self.add_market)
        input_layout.addWidget(self.add_button)
        layout.addLayout(input_layout)
        
        # Markets table
        self.markets_table = QTableWidget()
        self.markets_table.setColumnCount(2)
        self.markets_table.setHorizontalHeaderLabels(["ID", "Назва ринку"])
        self.markets_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.markets_table)
        
        # Menu bar
        menu_bar = QMenuBar()
        self.setMenuBar(menu_bar)
        
        # Edit menu
        edit_menu = menu_bar.addMenu("Правка")
        delete_action = edit_menu.addAction("Видалити")
        delete_action.triggered.connect(self.delete_market)
        
        view_menu = menu_bar.addMenu("Вид")
        expand_action = view_menu.addAction("Розгорнути")
        expand_action.triggered.connect(lambda: self.resize(500, 500))
        collapse_action = view_menu.addAction("Згорнути")
        collapse_action.triggered.connect(lambda: self.resize(500, 400))
    
    def load_markets(self):
        """Load markets from database"""
        try:
            query = f"SELECT id_market, {fix_text_encoding('nam_market')} as nam_market FROM market ORDER BY id_market"
            markets = self.db.execute_query(query)
            
            self.markets_table.setRowCount(len(markets) if markets else 0)
            
            if markets:
                for row_idx, market in enumerate(markets):
                    self.markets_table.setItem(row_idx, 0, QTableWidgetItem(str(market['id_market'])))
                    self.markets_table.setItem(row_idx, 1, QTableWidgetItem(str(market['nam_market'])))
            
        except Exception as e:
            logger.error(f"Error loading markets: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка завантаження ринків:\n{str(e)}")
    
    def add_market(self):
        """Add new market to database"""
        market_name = self.market_edit.text().strip()
        
        if not market_name:
            QMessageBox.warning(self, "Увага", "Введіть назву ринку!")
            return
        
        try:
            # Check if market already exists
            check_query = f"SELECT * FROM market WHERE {fix_text_encoding('nam_market')} = :name"
            existing = self.db.execute_query(check_query, {'name': market_name})
            
            if existing:
                QMessageBox.warning(
                    self, "Увага",
                    "Такий ринок вже існує. Виберіть іншу назву!"
                )
                return
            
            # Insert new market
            insert_query = "INSERT INTO market (id_market, nam_market) VALUES (0, :name)"
            self.db.execute_non_query(insert_query, {'name': market_name})
            
            # Reload markets
            self.load_markets()
            self.market_edit.clear()
            
            # Update InputForm
            self.update_forms()
            
            QMessageBox.information(self, "Успішно", "Ринок додано!")
            
        except Exception as e:
            logger.error(f"Error adding market: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка додавання ринку:\n{str(e)}")
    
    def delete_market(self):
        """Delete selected market from database"""
        current_row = self.markets_table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "Увага", "Виберіть ринок для видалення!")
            return
        
        reply = QMessageBox.question(
            self, "Підтвердження", MESSAGE_DELETE,
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                market_id = int(self.markets_table.item(current_row, 0).text())
                
                # Delete market
                delete_query = "DELETE FROM market WHERE id_market = :id"
                self.db.execute_non_query(delete_query, {'id': market_id})
                
                # Reload markets
                self.load_markets()
                
                # Update InputForm
                self.update_forms()
                
                QMessageBox.information(self, "Успішно", "Ринок видалено!")
                
            except Exception as e:
                logger.error(f"Error deleting market: {e}", exc_info=True)
                QMessageBox.critical(self, "Помилка", f"Помилка видалення ринку:\n{str(e)}")
    
    def update_forms(self):
        """Update market lists in InputForm"""
        if self.input_form:
            try:
                # Reload markets in InputForm
                self.input_form.load_initial_data()
            except Exception as e:
                logger.warning(f"Error updating InputForm: {e}")
    
    def showEvent(self, event: QShowEvent):
        """Reload markets when form is shown"""
        super().showEvent(event)
        if not event.spontaneous():
            self.load_markets()
