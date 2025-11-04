"""
Author Information Form
Equivalent to Author_Unit in C++ Builder
Displays information about the application author
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)


class AuthorForm(QDialog):
    """
    Author Information Form
    Equivalent to TAuthor_Form
    """
    
    def __init__(self, parent=None):
        """
        Initialize Author Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setWindowTitle("Про автора")
        self.setGeometry(300, 300, 400, 300)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("Інформація про автора")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Author information
        info_text = QTextEdit()
        info_text.setReadOnly(True)
        info_text.setPlainText(
            "Додаток MetalRinok\n\n"
            "Версія: 1.0.0\n\n"
            "Розроблено для аналізу металопродукції\n"
            "та розрахунків рентабельності виробництва."
        )
        layout.addWidget(info_text)
        
        # Close button
        close_btn = QPushButton("Закрити")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
