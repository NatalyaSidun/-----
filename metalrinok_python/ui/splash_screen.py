"""
Splash Screen
Equivalent to Splash_Unit in C++ Builder
"""

from PyQt5.QtWidgets import QSplashScreen, QApplication, QProgressBar, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont


class SplashScreen(QSplashScreen):
    """
    Application Splash Screen
    Shows loading progress while forms are being initialized
    """
    
    def __init__(self, pixmap=None, parent=None):
        """
        Initialize splash screen
        
        Args:
            pixmap: Optional splash image
            parent: Parent widget
        """
        if pixmap is None:
            # Create default splash if no image provided
            pixmap = QPixmap(400, 300)
            pixmap.fill(Qt.white)
        
        super().__init__(pixmap, Qt.WindowStaysOnTopHint)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.SplashScreen)
        
        # Progress bar
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setGeometry(50, 250, 300, 20)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        
        # Status label
        self.status_label = QLabel("Ініціалізація...", self)
        self.status_label.setGeometry(50, 220, 300, 30)
        self.status_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        font = QFont()
        font.setPointSize(10)
        self.status_label.setFont(font)
        
        # Title label
        self.title_label = QLabel("MetalRinok", self)
        self.title_label.setGeometry(50, 50, 300, 40)
        self.title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
    
    def set_status(self, message: str):
        """
        Update status message
        
        Args:
            message: Status message to display
        """
        self.status_label.setText(message)
        QApplication.processEvents()
    
    def set_progress(self, value: int):
        """
        Update progress bar
        
        Args:
            value: Progress value (0-100)
        """
        self.progress_bar.setValue(value)
        QApplication.processEvents()
    
    def increment_progress(self, step: int = 6):
        """
        Increment progress bar by step (equivalent to StepBy in C++)
        
        Args:
            step: Step increment value
        """
        current = self.progress_bar.value()
        self.progress_bar.setValue(min(current + step, 100))
        QApplication.processEvents()

