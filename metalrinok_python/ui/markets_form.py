"""
Market Sales Chart Form
Equivalent to MarketS_Unit in C++ Builder
Displays sales data by market with multiple series (one per market)
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QMenu, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QShowEvent
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
import logging

from core.database import get_database_manager, fix_text_encoding
from core.constants import ID_POKAZ_VOLUME, COMBOBOX_ALL_VALUE

logger = logging.getLogger(__name__)


class MarketSForm(QMainWindow):
    """
    Market Sales Chart Form
    Displays sales indicators by market with multiple series
    Equivalent to TMarketS_Form
    """
    
    def __init__(self, rent_form=None, input_form=None, parent=None):
        """
        Initialize Market Sales Form
        
        Args:
            rent_form: Reference to Rent_Form for filter values
            input_form: Reference to Input_Form for market checklist (CheckListBox2)
            parent: Parent widget
        """
        super().__init__(parent)
        self.rent_form = rent_form
        self.input_form = input_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Продажі по ринках")
        self.setGeometry(100, 100, 800, 600)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup user interface components"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        self.figure = Figure(figsize=(10, 6), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        self.ax = self.figure.add_subplot(111)
        
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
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
            self, "Сохранить график", "",
            "PNG Files (*.png);;JPEG Files (*.jpg);;PDF Files (*.pdf)"
        )
        
        if filename:
            try:
                self.figure.savefig(filename, dpi=100, bbox_inches='tight')
                QMessageBox.information(self, "Успешно", "График сохранен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить график:\n{str(e)}")
    
    def showEvent(self, event: QShowEvent):
        """Override showEvent to reload chart when form is shown"""
        super().showEvent(event)
        if event.spontaneous():
            return
        self.form_activate()
    
    def refresh_chart(self):
        """Public method to refresh chart data"""
        self.form_activate()
    
    def form_activate(self):
        """
        Form activation handler (equivalent to FormActivate in C++)
        Uses CheckListBox2 for market selection
        Uses ComboBox11, ComboBox12, ComboBox23, ComboBox24 for period filters
        Uses market_itog table with znch_pokaz field, id_pokaz=ID_POKAZ_VOLUME (6)
        """
        try:
            # Get min/max values for Y-axis scaling
            min_max_query = """
                SELECT min(znch_pokaz) as minv, max(znch_pokaz) as maxv 
                FROM market_itog WHERE id_pokaz = :id_pokaz
            """
            min_max_result = self.db.execute_query(min_max_query, {'id_pokaz': ID_POKAZ_VOLUME})
            
            if min_max_result and len(min_max_result) > 0:
                min_val = float(min_max_result[0]['minv']) if min_max_result[0]['minv'] is not None else 0
                max_val = float(min_max_result[0]['maxv']) if min_max_result[0]['maxv'] is not None else 100
                self.ax.set_ylim(min_val - 10, max_val + 10)
            
            # Get all markets
            # Only internal markets (id_market < 9000) for this chart
            # Data is already in Ukrainian, no need for fix_text_encoding
            markets_query = "SELECT id_market, nam_market FROM market WHERE id_market < 9000 ORDER BY id_market"
            markets = self.db.execute_query(markets_query)
            
            if not markets:
                logger.warning("No internal markets found")
                return
            
            # Get selected markets from InputForm's market checklist (CheckListBox2 equivalent)
            # Only include internal markets (id_market < 9000)
            selected_market_ids = []
            selected_market_names = {}
            
            if self.input_form and hasattr(self.input_form, 'market_list'):
                for i in range(self.input_form.market_list.count()):
                    item = self.input_form.market_list.item(i)
                    if item and item.checkState() == Qt.Checked:
                        market_name = item.text()
                        for market in markets:
                            if market['nam_market'] == market_name and market['id_market'] < 9000:
                                selected_market_ids.append(market['id_market'])
                                selected_market_names[market['id_market']] = market['nam_market']
                                break
            
            # If no markets selected, use all internal markets
            if not selected_market_ids:
                for market in markets:
                    if market['id_market'] < 9000:
                        selected_market_ids.append(market['id_market'])
                        selected_market_names[market['id_market']] = market['nam_market']
            
            # Get period filters (ComboBox11, ComboBox12, ComboBox23, ComboBox24)
            start_year, start_quarter = None, None
            end_year, end_quarter = None, None
            
            if self.rent_form:
                start_year, start_quarter = self.rent_form.get_start_period()
                end_year, end_quarter = self.rent_form.get_end_period()
            
            # Clear chart
            self.ax.clear()
            
            # Prepare colors
            colors = plt.cm.tab10(np.linspace(0, 1, len(selected_market_ids)))
            all_labels = []  # Store labels from all markets
            has_data = False  # Track if any data was plotted
            
            # Load and plot data for each selected market
            for idx, market_id in enumerate(selected_market_ids):
                market_name = selected_market_names.get(market_id)
                if not market_name:
                    # Fallback: get name from markets list
                    for m in markets:
                        if m['id_market'] == market_id:
                            market_name = m['nam_market']
                            break
                    if not market_name:
                        market_name = f"Market {market_id}"
                logger.info(f"Processing market {market_id}: name='{market_name}'")
                
                # Build query for this market
                if (start_year and start_year != COMBOBOX_ALL_VALUE and
                    end_year and end_year != COMBOBOX_ALL_VALUE and
                    start_quarter and start_quarter != COMBOBOX_ALL_VALUE and
                    end_quarter and end_quarter != COMBOBOX_ALL_VALUE):
                    query = """
                        SELECT DISTINCT znch_pokaz, 
                            (SELECT god FROM period WHERE period.id_per = market_itog.id_per) as god,
                            (SELECT kvrt FROM period WHERE period.id_per = market_itog.id_per) as kvrt
                        FROM market_itog 
                        WHERE id_pokaz = :id_pokaz 
                            AND id_market = :id_market
                            AND id_per BETWEEN 
                                (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                                AND
                                (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
                        ORDER BY god, kvrt
                    """
                    params = {
                        'id_pokaz': ID_POKAZ_VOLUME,
                        'id_market': market_id,
                        'start_year': int(start_year),
                        'start_quarter': int(start_quarter),
                        'end_year': int(end_year),
                        'end_quarter': int(end_quarter)
                    }
                else:
                    query = """
                        SELECT DISTINCT znch_pokaz, 
                            (SELECT god FROM period WHERE period.id_per = market_itog.id_per) as god,
                            (SELECT kvrt FROM period WHERE period.id_per = market_itog.id_per) as kvrt
                        FROM market_itog 
                        WHERE id_pokaz = :id_pokaz 
                            AND id_market = :id_market
                        ORDER BY god, kvrt
                    """
                    params = {
                        'id_pokaz': ID_POKAZ_VOLUME,
                        'id_market': market_id
                    }
                
                results = self.db.execute_query(query, params)
                
                if results and len(results) > 0:
                    zn_values = []
                    labels = []
                    
                    for row in results:
                        zn = float(row['znch_pokaz']) if row['znch_pokaz'] is not None else 0.0
                        god = str(row['god']) if row['god'] is not None else ''
                        kvrt = str(row['kvrt']) if row['kvrt'] is not None else ''
                        
                        zn_values.append(zn)
                        label = f"{god}/{kvrt}"
                        labels.append(label)
                        if label not in all_labels:
                            all_labels.append(label)
                    
                    if zn_values:
                        line = self.ax.plot(range(len(zn_values)), zn_values, 
                                          marker='o', linestyle='-', linewidth=2,
                                          label=market_name, color=colors[idx])
                        has_data = True
                        logger.info(f"Plotted {len(zn_values)} points for market {market_id} ({market_name}), label='{market_name}'")
            
            # Configure chart
            self.ax.set_xlabel("Період")
            self.ax.set_ylabel("Продажі")
            self.ax.set_title("Продажі по ринках")
            self.ax.grid(True, alpha=0.3)
            
            if has_data and all_labels:
                self.ax.set_xticks(range(len(all_labels)))
                self.ax.set_xticklabels(all_labels, rotation=45, ha='right')
                # Add legend - matplotlib should automatically collect handles/labels from plot calls
                handles, labels_legend = self.ax.get_legend_handles_labels()
                if handles and labels_legend:
                    logger.info(f"Creating legend with {len(handles)} items: {labels_legend}")
                    leg = self.ax.legend(handles, labels_legend, loc='upper left', bbox_to_anchor=(1.02, 1), borderaxespad=0)
                    logger.info(f"Legend created successfully, contains {len(leg.get_texts())} entries")
                else:
                    logger.warning(f"No handles/labels found for legend. Handles: {len(handles) if handles else 0}, Labels: {len(labels_legend) if labels_legend else 0}")
            else:
                # Show "No data" message
                self.ax.text(0.5, 0.5, 'Немає даних для відображення\n\nПеревірте фільтри та вибір ринків', 
                            ha='center', va='center', transform=self.ax.transAxes, fontsize=12)
            
            # Adjust layout to make legend visible
            self.figure.tight_layout(rect=[0, 0, 0.95, 1])
            self.canvas.draw()
            
            logger.info("Chart updated successfully")
            
        except Exception as e:
            logger.error(f"Error loading chart data: {e}", exc_info=True)
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных графика:\n{str(e)}")
