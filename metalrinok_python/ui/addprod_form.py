"""
Add Product Form
Equivalent to AddProd_Unit in C++ Builder
Allows adding new products to the database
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


class AddProdForm(QMainWindow):
    """
    Add Product Form
    Equivalent to TAddProd_Form
    Allows adding and deleting products
    """
    
    def __init__(self, input_form=None, parent=None):
        """
        Initialize Add Product Form
        
        Args:
            input_form: Reference to InputForm for updating product lists
            parent: Parent widget
        """
        super().__init__(parent)
        self.input_form = input_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Додати продукт")
        self.setGeometry(200, 200, 500, 400)
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Input section
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Назва продукту:"))
        self.product_edit = QLineEdit()
        input_layout.addWidget(self.product_edit)
        self.add_button = QPushButton("Додати")
        self.add_button.clicked.connect(self.add_product)
        input_layout.addWidget(self.add_button)
        layout.addLayout(input_layout)
        
        # Products table
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(2)
        self.products_table.setHorizontalHeaderLabels(["ID", "Назва продукту"])
        self.products_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.products_table)
        
        # Menu bar
        menu_bar = QMenuBar()
        self.setMenuBar(menu_bar)
        
        # Edit menu
        edit_menu = menu_bar.addMenu("Правка")
        delete_action = edit_menu.addAction("Видалити")
        delete_action.triggered.connect(self.delete_product)
        
        view_menu = menu_bar.addMenu("Вид")
        expand_action = view_menu.addAction("Розгорнути")
        expand_action.triggered.connect(lambda: self.resize(500, 500))
        collapse_action = view_menu.addAction("Згорнути")
        collapse_action.triggered.connect(lambda: self.resize(500, 400))
    
    def load_products(self):
        """Load products from database"""
        try:
            query = f"SELECT id_prod, {fix_text_encoding('nam_prod')} as nam_prod FROM prod ORDER BY id_prod"
            products = self.db.execute_query(query)
            
            self.products_table.setRowCount(len(products) if products else 0)
            
            if products:
                for row_idx, product in enumerate(products):
                    self.products_table.setItem(row_idx, 0, QTableWidgetItem(str(product['id_prod'])))
                    self.products_table.setItem(row_idx, 1, QTableWidgetItem(str(product['nam_prod'])))
            
        except Exception as e:
            logger.error(f"Error loading products: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка завантаження продуктів:\n{str(e)}")
    
    def add_product(self):
        """Add new product to database"""
        product_name = self.product_edit.text().strip()
        
        if not product_name:
            QMessageBox.warning(self, "Увага", "Введіть назву продукту!")
            return
        
        try:
            # Check if product already exists
            check_query = f"SELECT * FROM prod WHERE {fix_text_encoding('nam_prod')} = :name"
            existing = self.db.execute_query(check_query, {'name': product_name})
            
            if existing:
                QMessageBox.warning(
                    self, "Увага",
                    "Такий продукт вже існує. Виберіть іншу назву!"
                )
                return
            
            # Insert new product
            insert_query = "INSERT INTO prod (id_prod, nam_prod) VALUES (0, :name)"
            self.db.execute_non_query(insert_query, {'name': product_name})
            
            # Reload products
            self.load_products()
            self.product_edit.clear()
            
            # Update InputForm and other forms
            self.update_forms()
            
            QMessageBox.information(self, "Успішно", "Продукт додано!")
            
        except Exception as e:
            logger.error(f"Error adding product: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка додавання продукту:\n{str(e)}")
    
    def delete_product(self):
        """Delete selected product from database"""
        current_row = self.products_table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "Увага", "Виберіть продукт для видалення!")
            return
        
        reply = QMessageBox.question(
            self, "Підтвердження", MESSAGE_DELETE,
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                product_id = int(self.products_table.item(current_row, 0).text())
                
                # Delete product
                delete_query = "DELETE FROM prod WHERE id_prod = :id"
                self.db.execute_non_query(delete_query, {'id': product_id})
                
                # Reload products
                self.load_products()
                
                # Update InputForm and other forms
                self.update_forms()
                
                QMessageBox.information(self, "Успішно", "Продукт видалено!")
                
            except Exception as e:
                logger.error(f"Error deleting product: {e}", exc_info=True)
                QMessageBox.critical(self, "Помилка", f"Помилка видалення продукту:\n{str(e)}")
    
    def update_forms(self):
        """Update product lists in InputForm"""
        if self.input_form:
            try:
                # Reload products in InputForm
                self.input_form.load_initial_data()
            except Exception as e:
                logger.warning(f"Error updating InputForm: {e}")
    
    def showEvent(self, event: QShowEvent):
        """Reload products when form is shown"""
        super().showEvent(event)
        if not event.spontaneous():
            self.load_products()
