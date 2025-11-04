"""
Math Form
Equivalent to Math_Unit in C++ Builder
Displays mathematical formulas and calculations
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)


class MathForm(QMainWindow):
    """
    Math Form
    Equivalent to TMath_Form
    Displays mathematical formulas and calculation methods
    """
    
    def __init__(self, parent=None):
        """
        Initialize Math Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.setWindowTitle("Математичні розрахунки")
        self.setGeometry(250, 250, 800, 600)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel("Математичні методи розрахунку")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Math content (using QTextEdit as replacement for WebBrowser)
        self.math_text = QTextEdit()
        self.math_text.setReadOnly(True)
        self.math_text.setPlainText(self.get_math_content())
        layout.addWidget(self.math_text)
        
        # Close button
        close_btn = QPushButton("Закрити")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
    
    def get_math_content(self):
        """Get mathematical formulas and calculation methods"""
        return """
МАТЕМАТИЧНІ ФОРМУЛИ ТА МЕТОДИ РОЗРАХУНКУ

1. РЕНТАБЕЛЬНІСТЬ ПРОДУКЦІЇ

   Рентабельність продукції розраховується за формулою:
   
   R_prod = (P - C) / C * 100%
   
   де:
   - P - ціна продукції
   - C - собівартість продукції

2. РЕНТАБЕЛЬНІСТЬ ПРОДАЖІВ

   Рентабельність продажів розраховується за формулою:
   
   R_sales = Profit / Revenue * 100%
   
   де:
   - Profit - прибуток від продажів
   - Revenue - виручка від продажів

3. ОБСЯГ ВИРОБНИЦТВА

   Обсяг виробництва розраховується як:
   
   V = Σ (V_i) для всіх продуктів i
   
   де V_i - обсяг виробництва i-го продукту

4. ЧАСТКА ПРОДУКЦІЇ

   Частка продукції на ринку:
   
   Share = V_product / V_total * 100%
   
   де:
   - V_product - обсяг конкретного продукту
   - V_total - загальний обсяг всіх продуктів

5. ДИНАМІКА ПОКАЗНИКІВ

   Темп зростання:
   
   Growth = (Value_current - Value_previous) / Value_previous * 100%
   
   Середній темп зростання:
   
   Avg_Growth = (Growth_1 + Growth_2 + ... + Growth_n) / n

6. ПІДСУМКОВІ ПОКАЗНИКИ

   Підсумкові показники розраховуються як агрегація даних:
   
   - По продуктах: підсумовування по всім ринкам
   - По ринках: підсумовування по всім продуктам
   - Загальні: підсумовування всіх даних

7. ФІЛЬТРАЦІЯ ТА ПЕРІОДИЗАЦІЯ

   Дані можуть бути відфільтровані:
   - По періоду (рік, квартал)
   - По продукту
   - По ринку
   - По показнику

Примітка: Всі розрахунки виконуються з урахуванням вибраних фільтрів
та періоду часу.
        """
