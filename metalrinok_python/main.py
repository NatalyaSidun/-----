"""
Main Application Entry Point
Equivalent to MetalRinok_Project.cpp
Initializes database, creates forms, and runs application
"""

import sys
import os
import logging
from pathlib import Path
import platform

# Fix Qt library conflicts on macOS/Anaconda
# Must set before importing PyQt5
if platform.system() == 'Darwin':  # macOS
    # Set Qt plugin path to use PyQt5's plugins
    import site
    import sys
    
    # Check virtual environment first, then system packages
    venv_sitepack = None
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        # Running in virtual environment
        venv_path = os.path.dirname(os.path.dirname(sys.executable))
        venv_sitepack = os.path.join(
            venv_path, 
            'lib', 
            f'python{sys.version_info.major}.{sys.version_info.minor}',
            'site-packages'
        )
    
    # Search paths: venv first, then system
    search_paths = []
    if venv_sitepack and os.path.exists(venv_sitepack):
        search_paths.append(venv_sitepack)
    search_paths.extend(site.getsitepackages())
    
    for sitepack in search_paths:
        qt5_plugin_path = os.path.join(sitepack, 'PyQt5', 'Qt5', 'plugins')
        if os.path.exists(qt5_plugin_path):
            os.environ['QT_PLUGIN_PATH'] = qt5_plugin_path
            os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = qt5_plugin_path
            break

from PyQt5.QtWidgets import QApplication, QMessageBox

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import core modules
from core.database import get_database_manager, close_database
from core.constants import ERROR_CONNECTION, ERROR_INSTANCE

# Import UI forms
from ui.splash_screen import SplashScreen
from ui.rent_form import RentForm
from ui.dynpr_form import DynPrForm
from ui.dyns_form import DynSForm
from ui.prodpr_form import ProdPrForm
from ui.prods_form import ProdSForm
from ui.marketpr_form import MarketPrForm
from ui.markets_form import MarketSForm
from ui.input_form import InputForm
from ui.addprod_form import AddProdForm
from ui.addmarket_form import AddMarketForm
from ui.author_form import AuthorForm
from ui.help_form import HelpForm
from ui.math_form import MathForm
from ui.rezults_form import RezultsForm
from ui.output_form import OutputForm


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('metalrinok.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MetalRinokApplication:
    """Main application class"""
    
    def __init__(self):
        """Initialize application"""
        # Set environment variables to fix Qt conflicts on macOS
        if platform.system() == 'Darwin':
            # Prevent Anaconda Qt from being loaded
            os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH', None)
            # Use PyQt5's plugins
            import site
            for sitepack in site.getsitepackages():
                qt5_plugin_path = os.path.join(sitepack, 'PyQt5', 'Qt5', 'plugins')
                if os.path.exists(qt5_plugin_path):
                    os.environ['QT_PLUGIN_PATH'] = qt5_plugin_path
                    break
        
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("MetalRinok")
        self.app.setApplicationVersion("1.0.0")
        
        # Form references (equivalent to global form variables in C++)
        self.splash_screen = None
        self.rent_form = None
        self.dynpr_form = None
        self.input_form = None
        # Add other forms as needed
        
        # Database manager
        self.db = None
        
        # Check for single instance (equivalent to mutex in C++)
        self.check_single_instance()
    
    def check_single_instance(self):
        """
        Check if application is already running
        Equivalent to mutex check in C++
        """
        if platform.system() == 'Windows':
            try:
                import win32event
                import win32api
                mutex = win32event.CreateMutex(None, False, "OneInstanceAllowed")
                if win32api.GetLastError() == win32api.ERROR_ALREADY_EXISTS:
                    QMessageBox.warning(None, "Помилка", ERROR_INSTANCE)
                    sys.exit(0)
            except ImportError:
                logger.warning("pywin32 not installed, skipping single instance check")
        else:
            # For Linux/Mac, use file-based locking
            lock_file = Path.home() / '.metalrinok.lock'
            if lock_file.exists():
                try:
                    # Check if process is still running
                    with open(lock_file, 'r') as f:
                        pid = int(f.read().strip())
                    # Check if process exists
                    if self.is_process_running(pid):
                        QMessageBox.warning(None, "Помилка", ERROR_INSTANCE)
                        sys.exit(0)
                except (OSError, IOError, ValueError):
                    pass
            
            # Create lock file
            try:
                with open(lock_file, 'w') as f:
                    f.write(str(os.getpid()))
            except (OSError, IOError):
                pass
    
    def is_process_running(self, pid):
        """Check if process is running"""
        try:
            if platform.system() == 'Windows':
                import psutil
                return psutil.pid_exists(pid)
            else:
                os.kill(pid, 0)
                return True
        except (OSError, ProcessLookupError):
            return False
    
    def initialize_database(self):
        """Initialize database connection"""
        try:
            logger.info("Initializing database connection...")
            self.db = get_database_manager()
            logger.info("Database connection established")
            return True
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            QMessageBox.critical(
                None,
                "Помилка",
                f"{ERROR_CONNECTION}\n\n{str(e)}"
            )
            return False
    
    def create_forms(self, splash: SplashScreen):
        """
        Create all application forms with progress updates
        Equivalent to Application->CreateForm() calls in C++
        """
        try:
            # Create Rent_Form
            splash.set_status("Створення форми <Rent_Form>")
            splash.increment_progress(6)
            self.rent_form = RentForm()
            self.app.processEvents()
            
            # Create Input_Form first (need it for forms_dict)
            splash.set_status("Створення форми <Input_Form>")
            splash.increment_progress(6)
            # Prepare forms dictionary for navigation
            forms_dict = {
                'dynpr_form': None,  # Will be set after creation
                'dyns_form': None,
                'prodpr_form': None,
                'prods_form': None,
                'marketpr_form': None,
                'markets_form': None,
                'addprod_form': None,
                'addmarket_form': None,
                'output_form': None,
                'rezults_form': None,
                'help_form': None,
                'math_form': None,
                'author_form': None
            }
            self.input_form = InputForm(rent_form=self.rent_form, forms_dict=forms_dict)
            self.app.processEvents()
            
            # Create DynPr_Form
            splash.set_status("Створення форми <DynPr_Form>")
            splash.increment_progress(6)
            self.dynpr_form = DynPrForm(rent_form=self.rent_form)
            # Connect rent form period changes to chart refresh
            if self.rent_form and self.dynpr_form:
                self.rent_form.period_changed.connect(self.dynpr_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['dynpr_form'] = self.dynpr_form
            self.app.processEvents()
            
            # Create DynS_Form (Dynamic Sales)
            splash.set_status("Створення форми <DynS_Form>")
            splash.increment_progress(6)
            self.dyns_form = DynSForm(rent_form=self.rent_form)
            if self.rent_form and self.dyns_form:
                self.rent_form.period_changed.connect(self.dyns_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['dyns_form'] = self.dyns_form
            self.app.processEvents()
            
            # Create ProdPr_Form (Product Prices)
            splash.set_status("Створення форми <ProdPr_Form>")
            splash.increment_progress(6)
            self.prodpr_form = ProdPrForm(rent_form=self.rent_form, input_form=self.input_form)
            if self.rent_form and self.prodpr_form:
                self.rent_form.period_changed.connect(self.prodpr_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['prodpr_form'] = self.prodpr_form
            self.app.processEvents()
            
            # Create ProdS_Form (Product Sales)
            splash.set_status("Створення форми <ProdS_Form>")
            splash.increment_progress(6)
            self.prods_form = ProdSForm(rent_form=self.rent_form, input_form=self.input_form)
            if self.rent_form and self.prods_form:
                self.rent_form.period_changed.connect(self.prods_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['prods_form'] = self.prods_form
            self.app.processEvents()
            
            # Create MarketPr_Form (Market Prices)
            splash.set_status("Створення форми <MarketPr_Form>")
            splash.increment_progress(6)
            self.marketpr_form = MarketPrForm(rent_form=self.rent_form, input_form=self.input_form)
            if self.rent_form and self.marketpr_form:
                self.rent_form.period_changed.connect(self.marketpr_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['marketpr_form'] = self.marketpr_form
            self.app.processEvents()
            
            # Create MarketS_Form (Market Sales)
            splash.set_status("Створення форми <MarketS_Form>")
            splash.increment_progress(6)
            self.markets_form = MarketSForm(rent_form=self.rent_form, input_form=self.input_form)
            if self.rent_form and self.markets_form:
                self.rent_form.period_changed.connect(self.markets_form.refresh_chart)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['markets_form'] = self.markets_form
            self.app.processEvents()
            
            # Create AddProd_Form
            splash.set_status("Створення форми <AddProd_Form>")
            splash.increment_progress(6)
            self.addprod_form = AddProdForm(input_form=self.input_form)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['addprod_form'] = self.addprod_form
            self.app.processEvents()
            
            # Create AddMarket_Form
            splash.set_status("Створення форми <AddMarket_Form>")
            splash.increment_progress(6)
            self.addmarket_form = AddMarketForm(input_form=self.input_form)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['addmarket_form'] = self.addmarket_form
            self.app.processEvents()
            
            # Create Output_Form
            splash.set_status("Створення форми <Output_Form>")
            splash.increment_progress(6)
            self.output_form = OutputForm()
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['output_form'] = self.output_form
            self.app.processEvents()
            
            # Create Author_Form
            splash.set_status("Створення форми <Author_Form>")
            splash.increment_progress(6)
            self.author_form = AuthorForm()
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['author_form'] = self.author_form
            self.app.processEvents()
            
            # Create Help_Form
            splash.set_status("Створення форми <Help_Form>")
            splash.increment_progress(6)
            self.help_form = HelpForm()
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['help_form'] = self.help_form
            self.app.processEvents()
            
            # Create Math_Form
            splash.set_status("Створення форми <Math_Form>")
            splash.increment_progress(6)
            self.math_form = MathForm()
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['math_form'] = self.math_form
            self.app.processEvents()
            
            # Create Rezults_Form
            splash.set_status("Створення форми <Rezults_Form>")
            splash.increment_progress(6)
            self.rezults_form = RezultsForm()
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                self.input_form.forms_dict['rezults_form'] = self.rezults_form
            self.app.processEvents()
            
            # Update all form references in input_form's forms_dict (final sync)
            if self.input_form and hasattr(self.input_form, 'forms_dict'):
                # Ensure all forms are registered
                if hasattr(self, 'dynpr_form'):
                    self.input_form.forms_dict['dynpr_form'] = self.dynpr_form
                if hasattr(self, 'dyns_form'):
                    self.input_form.forms_dict['dyns_form'] = self.dyns_form
                if hasattr(self, 'prodpr_form'):
                    self.input_form.forms_dict['prodpr_form'] = self.prodpr_form
                if hasattr(self, 'prods_form'):
                    self.input_form.forms_dict['prods_form'] = self.prods_form
                if hasattr(self, 'marketpr_form'):
                    self.input_form.forms_dict['marketpr_form'] = self.marketpr_form
                if hasattr(self, 'markets_form'):
                    self.input_form.forms_dict['markets_form'] = self.markets_form
                if hasattr(self, 'addprod_form'):
                    self.input_form.forms_dict['addprod_form'] = self.addprod_form
                if hasattr(self, 'addmarket_form'):
                    self.input_form.forms_dict['addmarket_form'] = self.addmarket_form
                if hasattr(self, 'output_form'):
                    self.input_form.forms_dict['output_form'] = self.output_form
                if hasattr(self, 'rezults_form'):
                    self.input_form.forms_dict['rezults_form'] = self.rezults_form
                if hasattr(self, 'help_form'):
                    self.input_form.forms_dict['help_form'] = self.help_form
                if hasattr(self, 'math_form'):
                    self.input_form.forms_dict['math_form'] = self.math_form
                if hasattr(self, 'author_form'):
                    self.input_form.forms_dict['author_form'] = self.author_form
            
            splash.set_status("Ініціалізація завершена")
            splash.increment_progress(6)
            
        except Exception as e:
            logger.error(f"Error creating forms: {str(e)}")
            QMessageBox.critical(
                None,
                "Помилка",
                f"Помилка при створенні форм:\n{str(e)}"
            )
            raise
    
    def run(self):
        """Run application"""
        try:
            # Show splash screen
            splash = SplashScreen()
            splash.show()
            self.splash_screen = splash
            self.app.processEvents()
            
            # Initialize database
            splash.set_status("Підключення до бази даних...")
            splash.increment_progress(10)
            db_connected = self.initialize_database()
            if not db_connected:
                # Show warning but continue anyway (for testing UI)
                splash.set_status("База даних не підключена. Продовження...")
                self.app.processEvents()
                import time
                time.sleep(1)  # Brief pause to show message
            
            # Create forms
            splash.set_status("Створення форм...")
            self.create_forms(splash)
            
            # Close splash screen
            splash.close()
            
            # Show main forms
            if self.rent_form:
                self.rent_form.show()
            
            if self.dynpr_form:
                # Show DynPr form for testing
                self.dynpr_form.show()
                self.dynpr_form.raise_()  # Bring to front
                self.dynpr_form.activateWindow()  # Activate
            
            # Show Input form for testing
            if self.input_form:
                self.input_form.show()
            
            # Run application
            return self.app.exec_()
            
        except Exception as e:
            logger.error(f"Application error: {str(e)}")
            QMessageBox.critical(
                None,
                "Критична помилка",
                f"Критична помилка додатку:\n{str(e)}"
            )
            return 1
        finally:
            # Cleanup
            if self.db:
                close_database()


def main():
    """Main entry point"""
    try:
        app = MetalRinokApplication()
        sys.exit(app.run())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        QMessageBox.critical(
            None,
            "Фатальна помилка",
            f"Фатальна помилка:\n{str(e)}"
        )
        sys.exit(1)


if __name__ == '__main__':
    main()

