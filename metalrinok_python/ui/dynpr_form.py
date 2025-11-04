"""
Dynamic Price Chart Form
Equivalent to DynPr_Unit in C++ Builder
Displays dynamic price (z_pokaz) data in a chart with optional date range filtering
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
from core.constants import ID_POKAZ_PRICE
from utils.query_builder import QueryBuilder

logger = logging.getLogger(__name__)


class DynPrForm(QMainWindow):
    """
    Dynamic Price Chart Form
    Displays price indicators over time period
    """
    
    def __init__(self, rent_form=None, parent=None):
        """
        Initialize Dynamic Price Form
        
        Args:
            rent_form: Reference to Rent_Form for filter values (equivalent to Rent_Form global)
            parent: Parent widget
        """
        super().__init__(parent)
        self.rent_form = rent_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Динаміка цін")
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
        save_action = menu.addAction("Зберегти графік...")
        action = menu.exec_(self.mapToGlobal(position))
        
        if action == save_action:
            self.save_chart()
    
    def save_chart(self):
        """Save chart to file (equivalent to N1Click in C++)"""
        from PyQt5.QtWidgets import QFileDialog
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Зберегти графік",
            "",
            "PNG Files (*.png);;JPEG Files (*.jpg);;All Files (*)"
        )
        
        if filename:
            try:
                self.figure.savefig(filename, dpi=300, bbox_inches='tight')
                QMessageBox.information(self, "Успешно", f"График сохранен: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить график: {str(e)}")
    
    def form_activate(self):
        """
        Form activate event (equivalent to FormActivate in C++)
        Loads and displays chart data
        """
        try:
            # Get filter values from Rent_Form if available
            start_year = None
            start_quarter = None
            end_year = None
            end_quarter = None
            
            if self.rent_form:
                try:
                    start_year = self.rent_form.get_combo_value('combo1')  # ComboBox1
                    start_quarter = self.rent_form.get_combo_value('combo13')  # ComboBox13
                    end_year = self.rent_form.get_combo_value('combo2')  # ComboBox2
                    end_quarter = self.rent_form.get_combo_value('combo14')  # ComboBox14
                    
                    logger.info(f"Filter values: start=({start_year},{start_quarter}), end=({end_year},{end_quarter})")
                except AttributeError as e:
                    logger.warning(f"Could not get filter values: {e}")
                    pass
            
            # Get min/max values for axis scaling
            query, params = QueryBuilder.build_min_max_query(ID_POKAZ_PRICE)
            min_max_result = self.db.execute_query(query, params)
            
            logger.info(f"Loading chart data, min_max_result: {min_max_result}")
            
            if min_max_result and min_max_result[0]:
                minv = float(min_max_result[0]['minv']) if min_max_result[0]['minv'] is not None else 0.0
                maxv = float(min_max_result[0]['maxv']) if min_max_result[0]['maxv'] is not None else 100.0
            else:
                minv, maxv = 0.0, 100.0
            
            # Set axis range with padding (equivalent to SetMinMax with -10/+10)
            self.ax.set_ylim(minv - 10, maxv + 10)
            
            # Build and execute query
            query, params = QueryBuilder.build_period_filter_query(
                start_year=start_year,
                start_quarter=start_quarter,
                end_year=end_year,
                end_quarter=end_quarter,
                id_pokaz=ID_POKAZ_PRICE
            )
            
            logger.info(f"Executing query with params: {params}")
            results = self.db.execute_query(query, params)
            logger.info(f"Query returned {len(results) if results else 0} records")
            
            # Clear previous chart data (equivalent to DSeriesPr->Clear())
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
                
                # Clear previous plot
                self.ax.clear()
                
                # Plot data (equivalent to DSeriesPr->Add())
                x_positions = list(range(len(z_pokaz_values)))
                self.ax.plot(x_positions, z_pokaz_values, marker='o', linestyle='-', linewidth=2, markersize=8)
                self.ax.set_xticks(x_positions)
                self.ax.set_xticklabels(labels, rotation=45, ha='right')
                
                # Set labels and title
                self.ax.set_xlabel('Період (Рік/Квартал)', fontsize=10)
                self.ax.set_ylabel('Ціна (z_pokaz)', fontsize=10)
                self.ax.set_title('Динаміка цін', fontsize=12, fontweight='bold')
                self.ax.grid(True, alpha=0.3)
                
                # Set y-axis range (already set above, but ensure it's correct)
                if len(z_pokaz_values) > 0:
                    data_min = min(z_pokaz_values)
                    data_max = max(z_pokaz_values)
                    padding = max(10, (data_max - data_min) * 0.1)
                    self.ax.set_ylim(data_min - padding, data_max + padding)
                
                # Update canvas
                self.figure.tight_layout()
                self.canvas.draw()
                logger.info("Chart updated successfully")
            else:
                # No data to display
                logger.warning("No data to display")
                self.ax.clear()
                self.ax.text(0.5, 0.5, 'Немає даних для відображення\n\nПеревірте фільтри періоду', 
                           ha='center', va='center', transform=self.ax.transAxes,
                           fontsize=12, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
                self.ax.set_xlabel('Період (Рік/Квартал)')
                self.ax.set_ylabel('Ціна (z_pokaz)')
                self.ax.set_title('Динаміка цін')
                self.canvas.draw()
                
        except Exception as e:
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Ошибка при загрузке данных:\n{str(e)}"
            )
    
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
    
    def chart_click(self):
        """
        Chart click event (equivalent to Chart1Click in C++)
        """
        # Set window to stay on top (equivalent to FormStyle=fsStayOnTop)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.show()
        
        # If Input_Form exists, set it to normal
        # This would need reference to Input_Form
        # For now, just ensure this window stays on top
    
    def refresh_chart(self):
        """
        Public method to refresh chart data
        Can be called from RentForm when period changes
        """
        self.form_activate()

