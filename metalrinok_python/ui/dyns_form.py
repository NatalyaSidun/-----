"""
Dynamic Sales Chart Form
Equivalent to DynS_Unit in C++ Builder
Displays dynamic sales (z_pokaz) data in a chart with optional date range filtering
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QMenu, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QShowEvent
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import logging

from core.database import get_database_manager
from core.constants import ID_POKAZ_VOLUME
from utils.query_builder import QueryBuilder

logger = logging.getLogger(__name__)


class DynSForm(QMainWindow):
    """
    Dynamic Sales Chart Form
    Displays sales indicators over time period
    Equivalent to TDynS_Form
    """
    
    def __init__(self, rent_form=None, parent=None):
        """
        Initialize Dynamic Sales Form
        
        Args:
            rent_form: Reference to Rent_Form for filter values
            parent: Parent widget
        """
        super().__init__(parent)
        self.rent_form = rent_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Динаміка продажів")
        self.setGeometry(100, 100, 800, 600)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup user interface components"""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Create matplotlib figure and canvas
        self.figure = Figure(figsize=(10, 6), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # Create chart axes
        self.ax = self.figure.add_subplot(111)
        
        # Context menu for saving chart
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # Load initial data when form is shown
        self.form_activate()
        
    def show_context_menu(self, position):
        """Show context menu for saving chart"""
        menu = QMenu(self)
        save_action = menu.addAction("Сохранить график...")
        action = menu.exec_(self.mapToGlobal(position))
        
        if action == save_action:
            self.save_chart()
    
    def save_chart(self):
        """Save chart to file"""
        from PyQt5.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить график",
            "",
            "PNG Files (*.png);;JPEG Files (*.jpg);;PDF Files (*.pdf)"
        )
        
        if filename:
            try:
                self.figure.savefig(filename, dpi=100, bbox_inches='tight')
                QMessageBox.information(self, "Успешно", "График сохранен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить график:\n{str(e)}")
    
    def showEvent(self, event: QShowEvent):
        """
        Override showEvent to reload chart when form is shown
        Equivalent to FormActivate being called automatically in C++
        """
        super().showEvent(event)
        if event.spontaneous():
            return  # Don't reload if window is just being restored
        # Reload chart data when form is shown
        self.form_activate()
    
    def refresh_chart(self):
        """
        Public method to refresh chart data
        Can be called from RentForm when period changes
        """
        self.form_activate()
    
    def form_activate(self):
        """
        Form activation handler (equivalent to FormActivate in C++)
        Loads and displays chart data
        """
        try:
            # Get min/max values for Y-axis scaling (equivalent to LeftAxis->SetMinMax)
            # Use QueryBuilder for min/max to support both internal and external data
            query_min_max, params_min_max = QueryBuilder.build_min_max_query(ID_POKAZ_VOLUME)
            min_max_result = self.db.execute_query(query_min_max, params_min_max)
            
            if min_max_result and len(min_max_result) > 0:
                min_val = float(min_max_result[0]['minv']) if min_max_result[0]['minv'] is not None else 0
                max_val = float(min_max_result[0]['maxv']) if min_max_result[0]['maxv'] is not None else 100
                # Set Y-axis range with padding (equivalent to -10, +10 in C++)
                self.ax.set_ylim(min_val - 10, max_val + 10)
            
            logger.info(f"Loading chart data, min_max_result: {min_max_result}")
            
            # Get filter values from RentForm
            start_year, start_quarter = None, None
            end_year, end_quarter = None, None
            
            if self.rent_form:
                start_year, start_quarter = self.rent_form.get_start_period()
                end_year, end_quarter = self.rent_form.get_end_period()
            
            logger.info(f"Filter values: start=({start_year},{start_quarter}), end=({end_year},{end_quarter})")
            
            # Build and execute query
            query, params = QueryBuilder.build_period_filter_query(
                start_year=start_year,
                start_quarter=start_quarter,
                end_year=end_year,
                end_quarter=end_quarter,
                id_pokaz=ID_POKAZ_VOLUME
            )
            
            logger.info(f"Executing query with params: {params}")
            results = self.db.execute_query(query, params)
            logger.info(f"Query returned {len(results) if results else 0} records")
            
            # Clear previous chart data (equivalent to DSeriesS->Clear())
            self.ax.clear()
            
            # Prepare data for plotting
            if results and len(results) > 0:
                z_pokaz_values = []
                labels = []
                
                for row in results:
                    z_pokaz = float(row['z_pokaz']) if row['z_pokaz'] is not None else 0.0
                    god = str(row['god']) if row['god'] is not None else ''
                    kvrt = str(row['kvrt']) if row['kvrt'] is not None else ''
                    
                    z_pokaz_values.append(z_pokaz)
                    labels.append(f"{god}/{kvrt}")  # Equivalent to god+"/"+kvrt
                
                logger.info(f"Plotting {len(z_pokaz_values)} data points")
                
                # Plot line chart (equivalent to DSeriesS->Add())
                self.ax.plot(range(len(z_pokaz_values)), z_pokaz_values, marker='o', linestyle='-', linewidth=2)
                self.ax.set_xticks(range(len(labels)))
                self.ax.set_xticklabels(labels, rotation=45, ha='right')
                self.ax.set_xlabel("Період")
                self.ax.set_ylabel("Продажі")
                self.ax.set_title("Динаміка продажів")
                self.ax.grid(True, alpha=0.3)
                
                # Adjust layout
                self.figure.tight_layout()
                
                logger.info("Chart updated successfully")
            else:
                # No data available
                self.ax.text(0.5, 0.5, "Немає даних для відображення", 
                            ha='center', va='center', transform=self.ax.transAxes,
                            fontsize=14, color='gray')
                self.ax.set_title("Динаміка продажів")
                logger.warning("No data to display")
            
            # Refresh canvas
            self.canvas.draw()
            
        except Exception as e:
            logger.error(f"Error loading chart data: {e}", exc_info=True)
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных графика:\n{str(e)}")
