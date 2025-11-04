"""
Product Price Chart Form
Equivalent to ProdPr_Unit in C++ Builder
Displays price data by product with multiple series (one per product)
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
from core.constants import ID_POKAZ_PRICE, COMBOBOX_ALL_VALUE

logger = logging.getLogger(__name__)


class ProdPrForm(QMainWindow):
    """
    Product Price Chart Form
    Displays price indicators by product with multiple series
    Equivalent to TProdPr_Form
    """
    
    def __init__(self, rent_form=None, input_form=None, parent=None):
        """
        Initialize Product Price Form
        
        Args:
            rent_form: Reference to Rent_Form for filter values
            input_form: Reference to Input_Form for product checklist
            parent: Parent widget
        """
        super().__init__(parent)
        self.rent_form = rent_form
        self.input_form = input_form
        self.db = get_database_manager()
        
        self.setWindowTitle("Ціни по продуктах")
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
        Loads and displays chart data with multiple series (one per product)
        """
        try:
            # We'll calculate min/max from actual loaded data below
            
            # Get all products (equivalent to select * from prod)
            # Only internal products (id_prod < 9100) for this chart
            # Data is already in Ukrainian, no need for fix_text_encoding
            products_query = "SELECT id_prod, nam_prod FROM prod WHERE id_prod < 9100 ORDER BY id_prod"
            products = self.db.execute_query(products_query)
            
            if not products:
                logger.warning("No internal products found")
                return
            
            n_prod = len(products)
            logger.info(f"Found {n_prod} internal products")
            
            # Get selected products from InputForm's product checklist
            # Equivalent to Rent_Form->CheckListBox3->Checked[i]
            # Only include internal products (id_prod < 9100)
            selected_product_ids = []
            selected_product_names = {}
            
            if self.input_form and hasattr(self.input_form, 'prod_list'):
                for i in range(self.input_form.prod_list.count()):
                    item = self.input_form.prod_list.item(i)
                    if item and item.checkState() == Qt.Checked:
                        # Find product ID by name
                        prod_name = item.text()
                        for prod in products:
                            if prod['nam_prod'] == prod_name and prod['id_prod'] < 9100:
                                selected_product_ids.append(prod['id_prod'])
                                selected_product_names[prod['id_prod']] = prod['nam_prod']
                                break
            
            # If no products selected, use all internal products
            if not selected_product_ids:
                for prod in products:
                    if prod['id_prod'] < 9100:
                        selected_product_ids.append(prod['id_prod'])
                        selected_product_names[prod['id_prod']] = prod['nam_prod']
            
            logger.info(f"Selected products: {selected_product_ids}")
            
            # Get period filters from RentForm
            # Equivalent to Rent_Form->ComboBox3, ComboBox4, ComboBox15, ComboBox16
            start_year, start_quarter = None, None
            end_year, end_quarter = None, None
            
            if self.rent_form:
                # Note: ProdPr uses ComboBox3, ComboBox4, ComboBox15, ComboBox16
                # For now, we'll use the same get_start_period/get_end_period methods
                # This may need adjustment if RentForm has separate combos for different charts
                start_year, start_quarter = self.rent_form.get_start_period()
                end_year, end_quarter = self.rent_form.get_end_period()
            
            # Clear chart
            self.ax.clear()
            
            # Prepare colors for multiple series
            colors = plt.cm.tab10(np.linspace(0, 1, len(selected_product_ids)))
            all_labels = []  # Store labels from all products
            has_data = False  # Track if any data was plotted
            
            # Load and plot data for each selected product
            for idx, prod_id in enumerate(selected_product_ids):
                prod_name = selected_product_names.get(prod_id)
                if not prod_name:
                    # Fallback: get name from products list
                    for p in products:
                        if p['id_prod'] == prod_id:
                            prod_name = p['nam_prod']
                            break
                    if not prod_name:
                        prod_name = f"Product {prod_id}"
                logger.info(f"Processing product {prod_id}: name='{prod_name}'")
                
                # Build query for this product
                if (start_year and start_year != COMBOBOX_ALL_VALUE and
                    end_year and end_year != COMBOBOX_ALL_VALUE and
                    start_quarter and start_quarter != COMBOBOX_ALL_VALUE and
                    end_quarter and end_quarter != COMBOBOX_ALL_VALUE):
                    # Filter by period range
                    query = """
                        SELECT DISTINCT zn_pokaz, 
                            (SELECT god FROM period WHERE period.id_per = prod_itog.id_per) as god,
                            (SELECT kvrt FROM period WHERE period.id_per = prod_itog.id_per) as kvrt
                        FROM prod_itog 
                        WHERE id_pokaz = :id_pokaz 
                            AND id_prod = :id_prod
                            AND id_per BETWEEN 
                                (SELECT id_per FROM period WHERE god = :start_year AND kvrt = :start_quarter)
                                AND
                                (SELECT id_per FROM period WHERE god = :end_year AND kvrt = :end_quarter)
                        ORDER BY god, kvrt
                    """
                    params = {
                        'id_pokaz': ID_POKAZ_PRICE,
                        'id_prod': prod_id,
                        'start_year': int(start_year),
                        'start_quarter': int(start_quarter),
                        'end_year': int(end_year),
                        'end_quarter': int(end_quarter)
                    }
                else:
                    # No filter - all periods
                    query = """
                        SELECT DISTINCT zn_pokaz, 
                            (SELECT god FROM period WHERE period.id_per = prod_itog.id_per) as god,
                            (SELECT kvrt FROM period WHERE period.id_per = prod_itog.id_per) as kvrt
                        FROM prod_itog 
                        WHERE id_pokaz = :id_pokaz 
                            AND id_prod = :id_prod
                        ORDER BY god, kvrt
                    """
                    params = {
                        'id_pokaz': ID_POKAZ_PRICE,
                        'id_prod': prod_id
                    }
                
                results = self.db.execute_query(query, params)
                
                if results and len(results) > 0:
                    zn_values = []
                    labels = []
                    
                    for row in results:
                        zn = float(row['zn_pokaz']) if row['zn_pokaz'] is not None else 0.0
                        god = str(row['god']) if row['god'] is not None else ''
                        kvrt = str(row['kvrt']) if row['kvrt'] is not None else ''
                        
                        zn_values.append(zn)
                        label = f"{god}/{kvrt}"
                        labels.append(label)
                        if label not in all_labels:
                            all_labels.append(label)
                    
                    if zn_values:
                        # Plot series for this product
                        line = self.ax.plot(range(len(zn_values)), zn_values, 
                                          marker='o', linestyle='-', linewidth=2,
                                          label=prod_name, color=colors[idx])
                        has_data = True
                        logger.info(f"Plotted {len(zn_values)} points for product {prod_id} ({prod_name}), label='{prod_name}'")
            
            # Configure chart
            self.ax.set_xlabel("Період")
            self.ax.set_ylabel("Ціна")
            self.ax.set_title("Ціни по продуктах")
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
            elif not has_data:
                # Show "No data" message
                self.ax.text(0.5, 0.5, 'Немає даних для відображення\n\nПеревірте фільтри та вибір продуктів', 
                            ha='center', va='center', transform=self.ax.transAxes, fontsize=12)
            
            # Adjust layout to make legend visible
            self.figure.tight_layout(rect=[0, 0, 0.95, 1])
            
            # Refresh canvas
            self.canvas.draw()
            
            logger.info("Chart updated successfully")
            
        except Exception as e:
            logger.error(f"Error loading chart data: {e}", exc_info=True)
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных графика:\n{str(e)}")
