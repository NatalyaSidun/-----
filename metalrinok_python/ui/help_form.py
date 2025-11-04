"""
Help Form
Equivalent to Help_Unit in C++ Builder
Displays application help information
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)


class HelpForm(QDialog):
    """
    Help Form
    Equivalent to THelp_Form
    """
    
    def __init__(self, parent=None):
        """
        Initialize Help Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setWindowTitle("Довідка")
        self.setGeometry(200, 200, 600, 500)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("Довідка по додатку MetalRinok")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Help content
        help_text = QTextEdit()
        help_text.setReadOnly(True)
        help_text.setPlainText(
            "ІНСТРУКЦІЯ ПО РОБОТІ З ДОДАТКОМ\n\n"
            "1. ВВЕДЕННЯ ДАНИХ\n"
            "   - Використовуйте форму 'Вихідні дані' для введення та редагування даних\n"
            "   - Виберіть період, продукт, ринок та показник\n"
            "   - Введіть значення показника\n\n"
            "2. ФІЛЬТРАЦІЯ ДАНИХ\n"
            "   - Використовуйте фільтри по року, кварталу, продукту та ринку\n"
            "   - Фільтри застосовуються до таблиці даних\n\n"
            "3. ПЕРЕГЛЯД ГРАФІКІВ\n"
            "   - Динаміка цін - загальна динаміка цін\n"
            "   - Динаміка продажів - загальна динаміка продажів\n"
            "   - Ціни по продуктах - ціни для кожного продукту\n"
            "   - Продажі по продуктах - продажі для кожного продукту\n"
            "   - Ціни по ринках - ціни для кожного ринку\n"
            "   - Продажі по ринках - продажі для кожного ринку\n\n"
            "4. ДОДАВАННЯ НОВИХ ЗНАЧЕНЬ\n"
            "   - Використовуйте форми 'Додати продукт' або 'Додати ринок'\n"
            "   - Після додавання списки оновлюються автоматично\n\n"
            "5. ЗБЕРЕЖЕННЯ ГРАФІКІВ\n"
            "   - Натисніть правою кнопкою миші на графік\n"
            "   - Виберіть 'Зберегти графік...'\n"
            "   - Виберіть формат (PNG, JPEG, PDF)\n\n"
            "Для отримання додаткової інформації зверніться до розробника."
        )
        layout.addWidget(help_text)
        
        # Close button
        close_btn = QPushButton("Закрити")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
