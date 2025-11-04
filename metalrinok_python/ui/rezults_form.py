"""
Results Form
Equivalent to Rezults_Unit in C++ Builder
Displays calculation results summary
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QShowEvent
from core.database import get_database_manager
import logging

logger = logging.getLogger(__name__)


class RezultsForm(QMainWindow):
    """
    Results Form
    Equivalent to TRezults_Form
    Displays summary of calculation results
    """
    
    def __init__(self, parent=None):
        """
        Initialize Results Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.db = get_database_manager()
        
        self.setWindowTitle("Результати розрахунків")
        self.setGeometry(250, 250, 700, 500)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel("Результати розрахунків")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Results text area
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        layout.addWidget(self.results_text)
        
        # Close button
        close_btn = QPushButton("Закрити")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
    
    def showEvent(self, event: QShowEvent):
        """Reload results when form is shown"""
        super().showEvent(event)
        if not event.spontaneous():
            self.load_results()
    
    def load_results(self):
        """
        Load calculation results summary
        Equivalent to FormActivate in C++
        Refreshes queries: q_market_prod, q_market_itog, q_prod_itog, q_gen_itog
        """
        try:
            results_text = "РЕЗУЛЬТАТИ РОЗРАХУНКІВ\n" + "="*50 + "\n\n"
            
            # Get summary counts
            try:
                market_prod_count = len(self.db.execute_query("SELECT COUNT(*) as cnt FROM market_prod"))
                results_text += f"Записів в market_prod: {market_prod_count}\n"
            except Exception:
                pass
            
            try:
                market_itog_count = len(self.db.execute_query("SELECT COUNT(*) as cnt FROM market_itog"))
                results_text += f"Записів в market_itog: {market_itog_count}\n"
            except Exception:
                pass
            
            try:
                prod_itog_count = len(self.db.execute_query("SELECT COUNT(*) as cnt FROM prod_itog"))
                results_text += f"Записів в prod_itog: {prod_itog_count}\n"
            except Exception:
                pass
            
            try:
                gen_itog_count = len(self.db.execute_query("SELECT COUNT(*) as cnt FROM gen_itog"))
                results_text += f"Записів в gen_itog: {gen_itog_count}\n"
            except Exception:
                pass
            
            results_text += "\n" + "="*50 + "\n"
            results_text += "Всі розрахунки виконано успішно.\n"
            results_text += "Підсумкові дані доступні в відповідних формах."
            
            self.results_text.setPlainText(results_text)
            
        except Exception as e:
            logger.error(f"Error loading results: {e}", exc_info=True)
            self.results_text.setPlainText(f"Помилка завантаження результатів:\n{str(e)}")
