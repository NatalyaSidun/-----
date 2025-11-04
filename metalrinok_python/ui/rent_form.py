"""
Rent (Filter/Range) Form
Equivalent to Rent_Unit in C++ Builder
Provides filtering options for date ranges, products, and markets
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QGroupBox, QTabWidget
)
from PyQt5.QtCore import pyqtSignal
from typing import Optional, Dict, Tuple
from core.constants import COMBOBOX_ALL_VALUE


class RentForm(QWidget):
    """
    Rent/Filter Form
    Provides filtering controls for charts and data views
    """
    
    # Signal emitted when period selection changes
    period_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        """
        Initialize Rent Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.combo_boxes: Dict[str, QComboBox] = {}
        self.setup_ui()
        self.setup_signals()
    
    def setup_ui(self):
        """Setup user interface"""
        layout = QVBoxLayout(self)
        
        # Create tab widget for different filter types
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)
        
        # Date range filter tab
        date_tab = QWidget()
        date_layout = QVBoxLayout(date_tab)
        
        # Start period group
        start_group = QGroupBox("Початковий період")
        start_layout = QVBoxLayout(start_group)
        
        # Start year
        start_year_layout = QHBoxLayout()
        start_year_layout.addWidget(QLabel("Рік:"))
        self.combo1 = QComboBox()
        self.combo1.addItem(COMBOBOX_ALL_VALUE)
        self.combo_boxes['combo1'] = self.combo1
        start_year_layout.addWidget(self.combo1)
        start_layout.addLayout(start_year_layout)
        
        # Start quarter
        start_quarter_layout = QHBoxLayout()
        start_quarter_layout.addWidget(QLabel("Квартал:"))
        self.combo13 = QComboBox()
        self.combo13.addItem(COMBOBOX_ALL_VALUE)
        self.combo_boxes['combo13'] = self.combo13
        start_quarter_layout.addWidget(self.combo13)
        start_layout.addLayout(start_quarter_layout)
        
        date_layout.addWidget(start_group)
        
        # End period group
        end_group = QGroupBox("Кінцевий період")
        end_layout = QVBoxLayout(end_group)
        
        # End year
        end_year_layout = QHBoxLayout()
        end_year_layout.addWidget(QLabel("Рік:"))
        self.combo2 = QComboBox()
        self.combo2.addItem(COMBOBOX_ALL_VALUE)
        self.combo_boxes['combo2'] = self.combo2
        end_year_layout.addWidget(self.combo2)
        end_layout.addLayout(end_year_layout)
        
        # End quarter
        end_quarter_layout = QHBoxLayout()
        end_quarter_layout.addWidget(QLabel("Квартал:"))
        self.combo14 = QComboBox()
        self.combo14.addItem(COMBOBOX_ALL_VALUE)
        self.combo_boxes['combo14'] = self.combo14
        end_quarter_layout.addWidget(self.combo14)
        end_layout.addLayout(end_quarter_layout)
        
        date_layout.addWidget(end_group)
        
        tab_widget.addTab(date_tab, "Період")
        
        # Load years and quarters (this would typically load from database)
        self.load_periods()
    
    def setup_signals(self):
        """Setup signal connections for auto-updating charts"""
        # Connect combo box changes to period_changed signal
        for combo in [self.combo1, self.combo2, self.combo13, self.combo14]:
            combo.currentTextChanged.connect(self.on_period_changed)
    
    def on_period_changed(self):
        """Handle period change - emit signal for chart update"""
        # Check if all required fields are set (not "Все")
        start_year = self.combo1.currentText()
        start_quarter = self.combo13.currentText()
        end_year = self.combo2.currentText()
        end_quarter = self.combo14.currentText()
        
        # Emit signal if at least start period is selected
        if (start_year and start_year != COMBOBOX_ALL_VALUE and
            start_quarter and start_quarter != COMBOBOX_ALL_VALUE):
            self.period_changed.emit()
        elif (not start_year or start_year == COMBOBOX_ALL_VALUE or
              not start_quarter or start_quarter == COMBOBOX_ALL_VALUE):
            # If cleared to "Все", also update (show all data)
            self.period_changed.emit()
    
    def load_periods(self):
        """Load available years and quarters from database"""
        # TODO: Load from database
        # For now, add sample years (2010-2025)
        years = [str(year) for year in range(2010, 2026)]
        quarters = [str(q) for q in range(1, 5)]
        
        for combo in [self.combo1, self.combo2]:
            combo.addItems(years)
        
        for combo in [self.combo13, self.combo14]:
            combo.addItems(quarters)
    
    def get_combo_value(self, combo_name: str) -> Optional[str]:
        """
        Get ComboBox value by name
        
        Args:
            combo_name: Name of combo box ('combo1', 'combo2', 'combo13', 'combo14')
            
        Returns:
            Current text value or None
        """
        if combo_name in self.combo_boxes:
            return self.combo_boxes[combo_name].currentText()
        return None
    
    def get_start_period(self) -> Tuple[Optional[str], Optional[str]]:
        """
        Get start period values
        
        Returns:
            Tuple of (year, quarter)
        """
        return (self.combo1.currentText(), self.combo13.currentText())
    
    def get_end_period(self) -> Tuple[Optional[str], Optional[str]]:
        """
        Get end period values
        
        Returns:
            Tuple of (year, quarter)
        """
        return (self.combo2.currentText(), self.combo14.currentText())

