"""
Configuration Manager
Handles reading from config.ini file (equivalent to TIniFile in C++)
"""

import configparser
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration from config.ini file"""
    
    def __init__(self, config_file='config.ini'):
        """
        Initialize configuration manager
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file
        # Use ConfigParser that preserves case
        self.config = configparser.ConfigParser()
        # ConfigParser is case-insensitive by default, but we'll use lowercase keys
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        # Try current directory first (where script is run from)
        config_path = Path(self.config_file)
        if not config_path.is_absolute():
            # First try current working directory
            cwd_config = Path.cwd() / self.config_file
            if cwd_config.exists():
                config_path = cwd_config
            else:
                # Fall back to relative to this module
                config_path = Path(__file__).parent.parent.parent / self.config_file
        
        # Always start with fresh config parser to avoid cached values
        self.config = configparser.ConfigParser()
        
        if config_path.exists():
            # Read config file - returns list of successfully read files
            abs_path_str = str(config_path.resolve())
            read_files = self.config.read(abs_path_str, encoding='utf-8')
            
            # Check if file was read successfully
            # read() returns list of successfully read files
            # If read_files is non-empty, file was read successfully
            if not read_files:
                # File exists but couldn't be read (permissions, format error, etc.)
                logger.warning(f"Could not read config file {config_path}, using defaults")
                self._set_defaults()
            elif not self.config.sections():
                # File read but has no sections
                logger.warning(f"Config file {config_path} has no sections, using defaults")
                self._set_defaults()
            # Otherwise: Config loaded successfully from file - use it as-is, don't call _set_defaults()
        else:
            # Create default config file if it doesn't exist
            self.create_default_config()
    
    def _set_defaults(self):
        """Set default values in memory without writing to file"""
        if 'Options' not in self.config:
            self.config['Options'] = {}
        defaults = {
            'Server': 'localhost',
            'Port': '3306',
            'Database': 'diplom',
            'UID': 'root',
            'Password': ''
        }
        # Only set if not already present
        for key, value in defaults.items():
            if not self.config.has_option('Options', key):
                self.config['Options'][key] = str(value)
    
    def create_default_config(self):
        """Create default configuration file"""
        self.config['Options'] = {
            'Server': 'localhost',
            'Port': '3306',
            'Database': 'metalrinok',
            'UID': 'root',
            'Password': 'password'
        }
        self.save_config()
    
    def get_string(self, section, key, default='Def'):
        """
        Get string value from config (equivalent to Ini->ReadString)
        
        Args:
            section: Configuration section name (case-insensitive)
            key: Configuration key name (case-insensitive)
            default: Default value if not found
            
        Returns:
            Configuration value or default
        """
        try:
            # Use the already-loaded config (loaded correctly in load_config)
            if self.config.has_section(section) and self.config.has_option(section, key):
                return self.config.get(section, key, raw=True)
            return default
        except Exception as e:
            logger.warning(f"Error reading config: {e}, using default")
            return default
    
    def get_database_config(self):
        """
        Get database configuration as dictionary
        
        Returns:
            Dictionary with database connection parameters
        """
        # Get password - handle empty string, 'Def' default, or actual password
        password = self.get_string('Options', 'Password', '')
        # If password is 'Def' (default fallback) or empty, use empty string
        # Empty string will be converted to None in database.py
        if password == 'Def':
            password = ''
        
        return {
            'host': self.get_string('Options', 'Server', 'localhost'),
            'port': int(self.get_string('Options', 'Port', '3306')),
            'database': self.get_string('Options', 'Database', 'diplom'),
            'user': self.get_string('Options', 'UID', 'root'),
            'password': password if password else ''  # Ensure empty string, not None
        }
    
    def save_config(self):
        """Save configuration to file"""
        config_path = Path(self.config_file)
        if not config_path.is_absolute():
            config_path = Path(__file__).parent.parent.parent / self.config_file
        
        with open(config_path, 'w', encoding='utf-8') as f:
            self.config.write(f)


# Global config manager instance (equivalent to global DM in C++)
_config_manager = None


def get_config_manager(reload=False):
    """
    Get global configuration manager instance
    
    Args:
        reload: If True, reload configuration even if instance exists
    """
    global _config_manager
    if _config_manager is None or reload:
        _config_manager = ConfigManager()
    return _config_manager

