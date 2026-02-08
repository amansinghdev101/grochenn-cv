# core/sku_generator.py
"""
SKU (Stock Keeping Unit) Generator
Feature-based unique product identifiers generate karta hai
"""

import re
from datetime import datetime
from typing import Optional
from ai_brain.utils.config import get_config


class SKUGenerator:
    """SKU generation with auto-increment and sanitization"""
    
    def __init__(self):
        """Initialize SKU generator"""
        self.config = get_config()
        self.prefix = self.config.get('sku.prefix', 'PROD')
        self.separator = self.config.get('sku.separator', '_')
        self.number_padding = self.config.get('sku.number_padding', 3)
        self.include_date = self.config.get('sku.include_date', False)
        self.date_format = self.config.get('sku.date_format', '%Y%m%d')
    
    def sanitize_name(self, name: str) -> str:
        """
        Product name ko sanitize karein (spaces, special chars remove)
        
        Args:
            name: Raw product name
        
        Returns:
            Sanitized name (alphanumeric only)
        
        Example:
            "Chings Noodles!" → "ChingsNoodles"
        """
        # Remove special characters, keep only alphanumeric
        sanitized = re.sub(r'[^a-zA-Z0-9]', '', name)
        
        # Capitalize first letter of each word
        return sanitized.title()
    
    def generate(self, product_name: str, number: int = 1, 
                 category: Optional[str] = None) -> str:
        """
        Generate SKU for product
        
        Args:
            product_name: Product का नाम
            number: Auto-increment number (default: 1)
            category: Optional category name
        
        Returns:
            Generated SKU
        
        Example:
            generate("Chings Noodles", 1) → "PROD_ChingsNoodles_001"
            generate("Maggi", 5, "Food") → "PROD_Food_Maggi_005"
        """
        # Sanitize product name
        clean_name = self.sanitize_name(product_name)
        
        # Build SKU parts
        parts = [self.prefix]
        
        # Add category if provided
        if category:
            clean_category = self.sanitize_name(category)
            parts.append(clean_category)
        
        # Add product name
        parts.append(clean_name)
        
        # Add date if configured
        if self.include_date:
            date_str = datetime.now().strftime(self.date_format)
            parts.append(date_str)
        
        # Add padded number
        padded_number = str(number).zfill(self.number_padding)
        parts.append(padded_number)
        
        # Join with separator
        sku = self.separator.join(parts)
        
        return sku
    
    def extract_number(self, sku: str) -> Optional[int]:
        """
        Extract number from existing SKU
        
        Args:
            sku: Existing SKU
        
        Returns:
            Extracted number or None
        
        Example:
            extract_number("PROD_ChingsNoodles_001") → 1
        """
        # Split by separator
        parts = sku.split(self.separator)
        
        # Last part should be the number
        if parts:
            try:
                return int(parts[-1])
            except ValueError:
                return None
        
        return None
    
    def increment_sku(self, sku: str) -> str:
        """
        Increment SKU number by 1
        
        Args:
            sku: Existing SKU
        
        Returns:
            New SKU with incremented number
        
        Example:
            increment_sku("PROD_ChingsNoodles_001") → "PROD_ChingsNoodles_002"
        """
        parts = sku.split(self.separator)
        
        if not parts:
            return sku
        
        # Get last part (number)
        try:
            current_num = int(parts[-1])
            new_num = current_num + 1
            
            # Replace last part with incremented number
            parts[-1] = str(new_num).zfill(self.number_padding)
            
            return self.separator.join(parts)
        except ValueError:
            # If last part is not a number, append 001
            parts.append('001')
            return self.separator.join(parts)
    
    def validate_sku(self, sku: str) -> bool:
        """
        Validate SKU format
        
        Args:
            sku: SKU to validate
        
        Returns:
            True if valid, False otherwise
        """
        # Check if starts with prefix
        if not sku.startswith(self.prefix):
            return False
        
        # Check if contains separator
        if self.separator not in sku:
            return False
        
        # Check if ends with number
        parts = sku.split(self.separator)
        if parts:
            try:
                int(parts[-1])
                return True
            except ValueError:
                return False
        
        return False


# Global instance
_sku_generator = None


def get_sku_generator() -> SKUGenerator:
    """Get global SKU generator instance (singleton)"""
    global _sku_generator
    if _sku_generator is None:
        _sku_generator = SKUGenerator()
    return _sku_generator
