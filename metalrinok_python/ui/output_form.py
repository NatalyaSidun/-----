"""
Output Form
Equivalent to Output_Unit in C++ Builder
Performs calculations and exports results to document
"""

from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QLineEdit,
    QPushButton, QComboBox, QMessageBox, QGroupBox, QTextEdit
)
from PyQt5.QtGui import QShowEvent, QRegExpValidator
from PyQt5.QtCore import QRegExp
from core.database import get_database_manager
from core.constants import COMBOBOX_ALL_VALUE
import logging

logger = logging.getLogger(__name__)


class OutputForm(QMainWindow):
    """
    Output Form
    Equivalent to TOutput_Form
    Performs profitability calculations and exports to document
    """
    
    def __init__(self, parent=None):
        """
        Initialize Output Form
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.db = get_database_manager()
        
        self.setWindowTitle("Розрахунок рентабельності")
        self.setGeometry(200, 200, 700, 600)
        
        self.setup_ui()
        self.load_initial_data()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Input parameters group
        params_group = QGroupBox("Параметри розрахунку")
        params_layout = QVBoxLayout(params_group)
        
        # Product selection
        prod_layout = QHBoxLayout()
        prod_layout.addWidget(QLabel("Продукт:"))
        self.combo_product = QComboBox()
        prod_layout.addWidget(self.combo_product)
        params_layout.addLayout(prod_layout)
        
        # Period selection
        period_layout = QHBoxLayout()
        period_layout.addWidget(QLabel("Квартал:"))
        self.combo_quarter = QComboBox()
        self.combo_quarter.addItems(["1", "2", "3", "4"])
        period_layout.addWidget(self.combo_quarter)
        
        period_layout.addWidget(QLabel("Рік:"))
        self.combo_year = QComboBox()
        period_layout.addWidget(self.combo_year)
        params_layout.addLayout(period_layout)
        
        # Market selection
        market_layout = QHBoxLayout()
        market_layout.addWidget(QLabel("Ринок:"))
        self.combo_market = QComboBox()
        market_layout.addWidget(self.combo_market)
        params_layout.addLayout(market_layout)
        
        # Percentage inputs
        perc_layout = QHBoxLayout()
        perc_layout.addWidget(QLabel("Зниження ціни (%):"))
        self.edit_price_reduction = QLineEdit()
        # Allow only numbers and decimal point
        validator = QRegExpValidator(QRegExp(r'^\d+\.?\d*$'))
        self.edit_price_reduction.setValidator(validator)
        perc_layout.addWidget(self.edit_price_reduction)
        
        perc_layout.addWidget(QLabel("Зниження обсягу (%):"))
        self.edit_volume_reduction = QLineEdit()
        self.edit_volume_reduction.setValidator(validator)
        perc_layout.addWidget(self.edit_volume_reduction)
        params_layout.addLayout(perc_layout)
        
        layout.addWidget(params_group)
        
        # Calculate button
        calc_btn = QPushButton("Розрахувати")
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)
        
        # ML/CM Analysis buttons
        ml_group = QGroupBox("Аналіз маржинального доходу (CM)")
        ml_layout = QVBoxLayout(ml_group)
        
        ml_buttons_layout = QHBoxLayout()
        self.btn_forecast = QPushButton("Прогноз CM (портфель)")
        self.btn_forecast.clicked.connect(self.on_forecast_clicked)
        ml_buttons_layout.addWidget(self.btn_forecast)
        
        self.btn_export_csv = QPushButton("Експорт CSV")
        self.btn_export_csv.clicked.connect(self.on_export_csv_clicked)
        ml_buttons_layout.addWidget(self.btn_export_csv)
        
        self.btn_export_xlsx = QPushButton("Експорт XLSX")
        self.btn_export_xlsx.clicked.connect(self.on_export_xlsx_clicked)
        ml_buttons_layout.addWidget(self.btn_export_xlsx)
        
        self.btn_explain = QPushButton("Пояснення (SHAP)")
        self.btn_explain.clicked.connect(self.on_explain_clicked)
        ml_buttons_layout.addWidget(self.btn_explain)
        
        ml_layout.addLayout(ml_buttons_layout)
        layout.addWidget(ml_group)
        
        # Results group
        results_group = QGroupBox("Результати розрахунку")
        results_layout = QVBoxLayout(results_group)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        results_layout.addWidget(self.results_text)
        
        layout.addWidget(results_group)
        
        # Export button (initially disabled)
        export_layout = QHBoxLayout()
        export_layout.addStretch()
        self.export_btn = QPushButton("Експорт в файл")
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self.export_results)
        export_layout.addWidget(self.export_btn)
        layout.addLayout(export_layout)
    
    def load_initial_data(self):
        """Load initial data for combo boxes"""
        try:
            # Clear combo boxes first to avoid duplicates
            self.combo_product.clear()
            self.combo_year.clear()
            self.combo_market.clear()
            
            # Load products (data is already in Ukrainian, no need for fix_text_encoding)
            products = self.db.execute_query(
                "SELECT nam_prod FROM prod ORDER BY nam_prod"
            )
            prod_names = [row['nam_prod'] for row in products] if products else []
            self.combo_product.addItems(prod_names)
            self.combo_product.addItem("По всім підприємствам")
            
            # Load years - filter out future years and get only years with actual data
            years = self.db.execute_query("""
                SELECT DISTINCT p.god 
                FROM period p
                WHERE EXISTS (
                    SELECT 1 FROM market_prod mp 
                    WHERE mp.id_per = p.id_per 
                    LIMIT 1
                )
                ORDER BY p.god DESC
            """)
            year_list = [str(row['god']) for row in years] if years else []
            
            # If no years found with data, fallback to all years but filter out future (> 2020)
            if not year_list:
                all_years = self.db.execute_query("SELECT DISTINCT god FROM period ORDER BY god DESC")
                year_list = [str(row['god']) for row in all_years 
                            if row['god'] and row['god'] <= 2020] if all_years else []
            
            self.combo_year.addItems(year_list)
            
            # Load markets (data is already in Ukrainian)
            markets = self.db.execute_query(
                "SELECT nam_market FROM market ORDER BY nam_market"
            )
            market_names = [row['nam_market'] for row in markets] if markets else []
            self.combo_market.addItems(market_names)
            
        except Exception as e:
            logger.error(f"Error loading initial data: {e}", exc_info=True)
            QMessageBox.warning(self, "Помилка", f"Помилка завантаження даних:\n{str(e)}")
    
    def calculate(self):
        """Perform calculations"""
        try:
            # Validate inputs
            if (self.combo_product.currentText() == COMBOBOX_ALL_VALUE or
                self.combo_quarter.currentText() == COMBOBOX_ALL_VALUE or
                self.combo_year.currentText() == COMBOBOX_ALL_VALUE or
                self.combo_market.currentText() == COMBOBOX_ALL_VALUE):
                QMessageBox.warning(self, "Увага", "Заповніть всі поля!")
                return
            
            price_red = self.edit_price_reduction.text().strip()
            volume_red = self.edit_volume_reduction.text().strip()
            
            if not price_red or not volume_red:
                QMessageBox.warning(self, "Увага", "Введіть значення зниження ціни/обсягу!")
                return
            
            price_reduction = float(price_red)
            volume_reduction = float(volume_red)
            
            if price_reduction >= 100 or volume_reduction >= 100:
                QMessageBox.warning(
                    self, "Увага",
                    "Відсоток зниження не може бути >= 100%!"
                )
                return
            
            # Get data from database
            product_name = self.combo_product.currentText()
            market_name = self.combo_market.currentText()
            quarter = self.combo_quarter.currentText()
            year = self.combo_year.currentText()
            
            if product_name == "По всім підприємствам":
                # Use market_itog
                query = """
                    SELECT znch_pokaz FROM market_itog
                    WHERE id_pokaz IN (0, 2, 3, 5, 6)
                        AND id_market = (SELECT id_market FROM market WHERE nam_market = :market)
                        AND id_per = (SELECT id_per FROM period WHERE kvrt = :quarter AND god = :year)
                    ORDER BY id_pokaz
                """
                params = {'market': market_name, 'quarter': int(quarter), 'year': int(year)}
                results = self.db.execute_query(query, params)
                
                if not results or len(results) != 5:
                    QMessageBox.warning(
                        self, "Внимание",
                        "Не все данные заполнены для расчета по выбранному периоду!"
                    )
                    return
                
                # Extract values
                azena = float(results[0]['znch_pokaz'])
                aperzatr = float(results[1]['znch_pokaz'])
                arentprod = float(results[2]['znch_pokaz'])
                postzatr = float(results[3]['znch_pokaz']) * 1000
                aprodvol = float(results[4]['znch_pokaz'])
                
                # Perform calculations
                results_text = self.calculate_all_products(
                    azena, aperzatr, arentprod, postzatr, aprodvol,
                    price_reduction, volume_reduction
                )
                
            else:
                # Use market_prod
                query = """
                    SELECT val_pokaz FROM market_prod
                    WHERE id_pokaz IN (0, 2, 3, 6, 7)
                        AND id_prod = (SELECT id_prod FROM prod WHERE nam_prod = :product)
                        AND id_market = (SELECT id_market FROM market WHERE nam_market = :market)
                        AND id_per = (SELECT id_per FROM period WHERE kvrt = :quarter AND god = :year)
                    ORDER BY id_pokaz
                """
                params = {
                    'product': product_name,
                    'market': market_name,
                    'quarter': int(quarter),
                    'year': int(year)
                }
                results = self.db.execute_query(query, params)
                
                if not results or len(results) != 5:
                    QMessageBox.warning(
                        self, "Внимание",
                        "Не все данные заполнены для расчета по выбранному периоду!"
                    )
                    return
                
                # Extract values
                zena = float(results[0]['val_pokaz'])
                perzatr = float(results[1]['val_pokaz'])
                rentprod = float(results[2]['val_pokaz'])
                prodvol = float(results[3]['val_pokaz'])
                dolya = float(results[4]['val_pokaz'])
                
                # Perform calculations
                results_text = self.calculate_single_product(
                    zena, perzatr, rentprod, prodvol, dolya,
                    price_reduction, volume_reduction
                )
            
            self.results_text.setPlainText(results_text)
            self.export_btn.setEnabled(True)
            
        except Exception as e:
            logger.error(f"Error in calculation: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка", f"Помилка розрахунку:\n{str(e)}")
    
    def calculate_all_products(self, azena, aperzatr, arentprod, postzatr, aprodvol,
                               price_reduction, volume_reduction):
        """Calculate for all products (market_itog)"""
        results = []
        results.append("РОЗРАХУНОК ДЛЯ ВСІХ ПІДПРИЄМСТВ\n")
        results.append("="*50 + "\n\n")
        
        # 1. Зміна обсягу виробництва
        nraschet = (postzatr * (1 + arentprod / 100)) / (azena - aperzatr - aperzatr * arentprod / 100)
        iraschet = (postzatr * (1 + arentprod / 100)) / (
            azena - azena * price_reduction / 100 - aperzatr - aperzatr * arentprod / 100
        )
        rezprodvol = nraschet - iraschet
        results.append(f"1. Зміна обсягу виробництва: {rezprodvol:.3f} тис(т/г)\n")
        
        # 2. Зміна рентабельності продукції
        nraschet = ((aprodvol * (azena - aperzatr) - postzatr) /
                   (postzatr + aprodvol * aperzatr)) * 100
        iraschet = (((aprodvol - aprodvol * volume_reduction / 100) * (azena - aperzatr) - postzatr) /
                   (postzatr + (aprodvol - aprodvol * volume_reduction / 100) * aperzatr)) * 100
        rezrentprod = nraschet - iraschet
        results.append(f"2. Зміна рентабельності продукції: {rezrentprod:.3f} %\n")
        
        # 3. Зміна змінних витрат
        nraschet = (aprodvol * azena - postzatr * (1 + arentprod / 100)) / (aprodvol * (1 + arentprod / 100))
        iraschet = (aprodvol * (azena - azena * price_reduction / 100) -
                   postzatr * (1 + arentprod / 100)) / (aprodvol * (1 + arentprod / 100))
        rezperzatr = nraschet - iraschet
        results.append(f"3. Зміна змінних витрат: {rezperzatr:.3f} тис/т\n")
        
        # 4. Беззбитковий обсяг виробництва
        nraschet = postzatr / (azena - aperzatr)
        bprodvol = nraschet
        iraschet = postzatr / ((azena - azena * price_reduction / 100) - aperzatr)
        rezbprodvol = nraschet - iraschet
        results.append(f"4. Зміна беззбиткового обсягу: {rezbprodvol:.3f} тис(т/г)\n")
        
        return "\n".join(results)
    
    def calculate_single_product(self, zena, perzatr, rentprod, prodvol, dolya,
                                price_reduction, volume_reduction):
        """Calculate for single product (market_prod)"""
        results = []
        results.append("РОЗРАХУНОК ДЛЯ ОДНОГО ПРОДУКТУ\n")
        results.append("="*50 + "\n\n")
        
        # Note: postzatr needs to be calculated from dolya or retrieved from database
        # For now, using simplified calculations
        results.append("Вихідні дані:\n")
        results.append(f"  Ціна: {zena:.3f}\n")
        results.append(f"  Змінні витрати: {perzatr:.3f}\n")
        results.append(f"  Рентабельність: {rentprod:.3f}%\n")
        results.append(f"  Обсяг виробництва: {prodvol:.3f}\n")
        results.append(f"  Частка: {dolya:.3f}\n\n")
        
        # Simplified calculations (full implementation would require postzatr)
        # 1. Зміна обсягу виробництва
        denominator = zena - perzatr * (1 + rentprod / 100)
        if denominator > 0:
            nraschet = (prodvol * (1 + rentprod / 100)) / denominator
            new_price = zena - zena * price_reduction / 100
            new_denominator = new_price - perzatr * (1 + rentprod / 100)
            if new_denominator > 0:
                iraschet = (prodvol * (1 + rentprod / 100)) / new_denominator
                rezprodvol = nraschet - iraschet
                results.append(f"1. Зміна обсягу виробництва: {rezprodvol:.3f} тис(т/г)\n")
        
        # 2. Зміна рентабельності продукції
        if prodvol > 0:
            nraschet = ((prodvol * (zena - perzatr)) / (prodvol * perzatr)) * 100
            new_vol = prodvol - prodvol * volume_reduction / 100
            if new_vol > 0 and new_vol * perzatr > 0:
                iraschet = ((new_vol * (zena - perzatr)) / (new_vol * perzatr)) * 100
                rezrentprod = nraschet - iraschet
                results.append(f"2. Зміна рентабельності продукції: {rezrentprod:.3f} %\n")
        
        # Additional calculations would be implemented here based on full C++ logic
        
        return "\n".join(results)
    
    def export_results(self):
        """Export results to text file"""
        from PyQt5.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getSaveFileName(
            self, "Зберегти результати", "",
            "Text Files (*.txt);;All Files (*.*)"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.results_text.toPlainText())
                QMessageBox.information(self, "Успішно", "Результати збережено!")
            except Exception as e:
                QMessageBox.critical(self, "Помилка", f"Не вдалося зберегти файл:\n{str(e)}")
    
    def on_forecast_clicked(self):
        """Handle forecast button click - show CM predictions"""
        try:
            from ml_module.ml_service import predict_margin
            df = predict_margin(level="portfolio_q")
            
            # Show last 4 quarters in results
            last_rows = df.tail(4)
            summary = "Прогноз CM (Портфель, по кварталах):\n" + "="*60 + "\n"
            summary += last_rows.to_string(index=False)
            summary += f"\n\nВсього записів: {len(df)}"
            
            self.results_text.setPlainText(summary)
            self.export_btn.setEnabled(True)
        except ImportError as e:
            QMessageBox.critical(
                self, "Помилка імпорту", 
                f"Не вдалося імпортувати ML модуль:\n{str(e)}\n\nВстановіть pandas: pip install pandas"
            )
        except Exception as e:
            logger.error(f"Error in forecast: {e}", exc_info=True)
            QMessageBox.critical(
                self, "Помилка прогнозу", 
                f"Помилка обчислення прогнозу:\n{str(e)}"
            )
    
    def on_export_csv_clicked(self):
        """Handle CSV export button click"""
        try:
            from ml_module.ml_service import build_cm_frame
            from ml_module.exporters import to_csv
            from PyQt5.QtWidgets import QFileDialog
            
            df = build_cm_frame()
            
            filename, _ = QFileDialog.getSaveFileName(
                self, "Експорт CSV", "cm_core_quarter.csv",
                "CSV Files (*.csv);;All Files (*.*)"
            )
            
            if filename:
                to_csv(df, filename)
                QMessageBox.information(self, "Успішно", f"Дані збережено: {filename}")
        except ImportError as e:
            QMessageBox.critical(
                self, "Помилка імпорту",
                f"Не вдалося імпортувати ML модуль:\n{str(e)}\n\nВстановіть pandas: pip install pandas"
            )
        except Exception as e:
            logger.error(f"Error exporting CSV: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка експорту CSV", f"Не вдалося експортувати:\n{str(e)}")
    
    def on_export_xlsx_clicked(self):
        """Handle XLSX export button click"""
        try:
            from ml_module.ml_service import build_cm_frame
            from ml_module.exporters import to_xlsx
            from PyQt5.QtWidgets import QFileDialog
            
            df = build_cm_frame()
            
            filename, _ = QFileDialog.getSaveFileName(
                self, "Експорт XLSX", "cm_quarter_reports.xlsx",
                "Excel Files (*.xlsx);;All Files (*.*)"
            )
            
            if filename:
                to_xlsx(df, filename)
                QMessageBox.information(self, "Успішно", f"Дані збережено: {filename}")
        except ImportError as e:
            error_msg = str(e)
            if "openpyxl" in error_msg.lower():
                QMessageBox.critical(
                    self, "Помилка імпорту",
                    f"Не вдалося експортувати в XLSX:\n{error_msg}\n\nВстановіть openpyxl: pip install openpyxl"
                )
            else:
                QMessageBox.critical(
                    self, "Помилка імпорту",
                    f"Не вдалося імпортувати ML модуль:\n{error_msg}\n\nВстановіть pandas: pip install pandas"
                )
        except Exception as e:
            logger.error(f"Error exporting XLSX: {e}", exc_info=True)
            QMessageBox.critical(self, "Помилка експорту XLSX", f"Не вдалося експортувати:\n{str(e)}")
    
    def on_explain_clicked(self):
        """Handle SHAP explanation button click"""
        try:
            from ml_module.ml_service import explain_margin
            
            # Get selected entity (default to portfolio)
            entity = {"type": "portfolio"}
            
            # Try to get product/market from combo boxes if selected
            product_name = self.combo_product.currentText()
            market_name = self.combo_market.currentText()
            
            if product_name and product_name != COMBOBOX_ALL_VALUE and product_name != "По всім підприємствам":
                entity = {"type": "prod", "name": product_name}
            elif market_name and market_name != COMBOBOX_ALL_VALUE:
                entity = {"type": "market", "name": market_name}
            
            # Generate explanation
            # Use 'linear' method by default as it works better with limited data (3 periods)
            # LightGBM often returns zeros with small datasets
            explanation = explain_margin(entity, method="linear")
            
            # Display in results text
            self.results_text.setPlainText(explanation)
            QMessageBox.information(
                self, "Пояснення готове",
                "Пояснення моделі згенеровано та відображено в полі результатів."
            )
        except ImportError as e:
            error_msg = str(e)
            if "shap" in error_msg.lower():
                QMessageBox.critical(
                    self, "Помилка імпорту",
                    f"SHAP не встановлено:\n{error_msg}\n\nВстановіть залежності:\npip install shap scikit-learn lightgbm catboost"
                )
            else:
                QMessageBox.critical(
                    self, "Помилка імпорту",
                    f"Не вдалося імпортувати ML модуль:\n{error_msg}\n\nВстановіть необхідні бібліотеки:\npip install shap scikit-learn lightgbm catboost"
                )
        except Exception as e:
            logger.error(f"Error generating explanation: {e}", exc_info=True)
            QMessageBox.critical(
                self, "Помилка пояснення",
                f"Не вдалося згенерувати пояснення:\n{str(e)}\n\nПеревірте, чи встановлені всі залежності."
            )
    
    def showEvent(self, event: QShowEvent):
        """Reload data when form is shown"""
        super().showEvent(event)
        # Only reload if combo boxes are empty (first show)
        if not event.spontaneous():
            if self.combo_year.count() == 0:
                self.load_initial_data()
