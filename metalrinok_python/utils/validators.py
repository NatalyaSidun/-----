"""
Input Validation Utilities
Provides validation functions to prevent SQL injection and invalid data
"""

from typing import Union
from core.constants import COMBOBOX_ALL_VALUE
from core.exceptions import ValidationError


class Validator:
    """Input validation utilities"""
    
    @staticmethod
    def is_valid_year(value: Union[str, int]) -> bool:
        """
        Validate year value
        
        Args:
            value: Year to validate
            
        Returns:
            True if valid year, False otherwise
        """
        try:
            year = int(value)
            return 1900 <= year <= 2100
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_valid_quarter(value: Union[str, int]) -> bool:
        """
        Validate quarter value (1-4)
        
        Args:
            value: Quarter to validate
            
        Returns:
            True if valid quarter, False otherwise
        """
        try:
            quarter = int(value)
            return 1 <= quarter <= 4
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_numeric(value: str) -> bool:
        """
        Check if value is numeric
        
        Args:
            value: Value to check
            
        Returns:
            True if numeric, False otherwise
        """
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_not_all(value: str) -> bool:
        """
        Check if value is not "Все" (All)
        
        Args:
            value: Value to check
            
        Returns:
            True if not "Все", False otherwise
        """
        return value != COMBOBOX_ALL_VALUE and value != "" and value is not None
    
    @staticmethod
    def validate_and_convert_int(value: Union[str, int], field_name: str = "value") -> int:
        """
        Validate and convert value to integer
        
        Args:
            value: Value to convert
            field_name: Name of field for error message
            
        Returns:
            Integer value
            
        Raises:
            ValidationError: If value cannot be converted
        """
        try:
            return int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid integer value for {field_name}: {value}")
    
    @staticmethod
    def validate_year_quarter(year: Union[str, int], quarter: Union[str, int]) -> tuple:
        """
        Validate year and quarter combination
        
        Args:
            year: Year value
            quarter: Quarter value
            
        Returns:
            Tuple of (valid_year, valid_quarter)
            
        Raises:
            ValidationError: If validation fails
        """
        if not Validator.is_valid_year(year):
            raise ValidationError(f"Invalid year: {year}")
        
        if not Validator.is_valid_quarter(quarter):
            raise ValidationError(f"Invalid quarter: {quarter}")
        
        return int(year), int(quarter)

