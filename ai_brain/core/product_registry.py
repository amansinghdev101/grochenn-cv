# core/product_registry.py
"""
Product Registry System
JSON-based product database management
Products ko register, lookup, update, delete karta hai
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from ai_brain.core.sku_generator import get_sku_generator


class ProductRegistry:
    """Product database manager"""
    
    def __init__(self, db_path: str = "data/products.json"):
        """
        Initialize product registry
        
        Args:
            db_path: Path to products JSON database
        """
        self.db_path = Path(db_path)
        self.sku_generator = get_sku_generator()
        self._ensure_db_exists()
        self.products = self._load_products()
    
    def _ensure_db_exists(self):
        """Ensure database file exists"""
        if not self.db_path.exists():
            # Create parent directory if needed
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create empty database
            initial_data = {
                "products": [],
                "metadata": {
                    "version": "1.0",
                    "last_updated": datetime.now().isoformat(),
                    "total_products": 0
                }
            }
            
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
    
    def _load_products(self) -> List[Dict[str, Any]]:
        """Load products from JSON database"""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('products', [])
        except Exception as e:
            print(f"❌ Error loading products: {e}")
            return []
    
    def _save_products(self):
        """Save products to JSON database"""
        try:
            data = {
                "products": self.products,
                "metadata": {
                    "version": "1.0",
                    "last_updated": datetime.now().isoformat(),
                    "total_products": len(self.products)
                }
            }
            
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"❌ Error saving products: {e}")
            return False
    
    def add_product(self, name: str, category: str = "General",
                    training_images: int = 0, class_id: Optional[int] = None,
                    **kwargs) -> Optional[Dict[str, Any]]:
        """
        Add new product to registry
        
        Args:
            name: Product name
            category: Product category
            training_images: Number of training images
            class_id: YOLO class ID (auto-assigned if None)
            **kwargs: Additional product metadata
        
        Returns:
            Product dictionary or None if failed
        """
        # Check if product already exists
        existing = self.find_by_name(name)
        if existing:
            print(f"⚠️  Product already exists: {name} (SKU: {existing['sku']})")
            return None
        
        # Generate SKU
        # Find highest number for this product name
        similar_products = [p for p in self.products 
                           if self.sku_generator.sanitize_name(name) in p['sku']]
        
        if similar_products:
            # Get highest number
            numbers = [self.sku_generator.extract_number(p['sku']) 
                      for p in similar_products]
            numbers = [n for n in numbers if n is not None]
            next_number = max(numbers) + 1 if numbers else 1
        else:
            next_number = 1
        
        sku = self.sku_generator.generate(name, next_number, category)
        
        # Auto-assign class ID if not provided
        if class_id is None:
            # Find highest class ID and increment
            # Start from 80 to avoid COCO class conflict (COCO: 0-79)
            if self.products:
                max_class_id = max(p.get('class_id', 79) for p in self.products)
                class_id = max_class_id + 1
            else:
                class_id = 80  # First custom product after COCO classes
        
        # Create product entry
        product = {
            "sku": sku,
            "name": name,
            "category": category,
            "class_id": class_id,
            "date_added": datetime.now().isoformat(),
            "training_images": training_images,
            "model_confidence_avg": 0.0,
            "detection_count": 0,
            "last_detected": None,
            "active": True,
            **kwargs  # Additional metadata
        }
        
        # Add to registry
        self.products.append(product)
        
        # Save to disk
        if self._save_products():
            print(f"✓ Product added: {name} (SKU: {sku}, Class ID: {class_id})")
            return product
        else:
            # Rollback
            self.products.pop()
            return None
    
    def find_by_sku(self, sku: str) -> Optional[Dict[str, Any]]:
        """
        Find product by SKU
        
        Args:
            sku: Product SKU
        
        Returns:
            Product dictionary or None
        """
        for product in self.products:
            if product['sku'] == sku:
                return product
        return None
    
    def find_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Find product by name (case-insensitive)
        
        Args:
            name: Product name
        
        Returns:
            Product dictionary or None
        """
        name_lower = name.lower()
        for product in self.products:
            if product['name'].lower() == name_lower:
                return product
        return None
    
    def find_by_class_id(self, class_id: int) -> Optional[Dict[str, Any]]:
        """
        Find product by YOLO class ID
        
        Args:
            class_id: YOLO class ID
        
        Returns:
            Product dictionary or None
        """
        for product in self.products:
            if product.get('class_id') == class_id:
                return product
        return None
    
    def update_product(self, sku: str, **updates) -> bool:
        """
        Update product information
        
        Args:
            sku: Product SKU
            **updates: Fields to update
        
        Returns:
            True if successful
        """
        product = self.find_by_sku(sku)
        
        if not product:
            print(f"❌ Product not found: {sku}")
            return False
        
        # Update fields
        for key, value in updates.items():
            if key != 'sku':  # Don't allow SKU changes
                product[key] = value
        
        # Update timestamp
        product['last_updated'] = datetime.now().isoformat()
        
        # Save to disk
        return self._save_products()
    
    def increment_detection_count(self, sku: str, confidence: float = 0.0) -> bool:
        """
        Increment detection count for product
        
        Args:
            sku: Product SKU
            confidence: Detection confidence score
        
        Returns:
            True if successful
        """
        product = self.find_by_sku(sku)
        
        if not product:
            return False
        
        # Increment count
        product['detection_count'] = product.get('detection_count', 0) + 1
        
        # Update last detected timestamp
        product['last_detected'] = datetime.now().isoformat()
        
        # Update average confidence (running average)
        current_avg = product.get('model_confidence_avg', 0.0)
        count = product['detection_count']
        
        if count == 1:
            new_avg = confidence
        else:
            new_avg = ((current_avg * (count - 1)) + confidence) / count
        
        product['model_confidence_avg'] = round(new_avg, 4)
        
        # Save to disk
        return self._save_products()
    
    def delete_product(self, sku: str) -> bool:
        """
        Delete product from registry
        
        Args:
            sku: Product SKU
        
        Returns:
            True if successful
        """
        product = self.find_by_sku(sku)
        
        if not product:
            print(f"❌ Product not found: {sku}")
            return False
        
        # Remove from list
        self.products.remove(product)
        
        # Save to disk
        if self._save_products():
            print(f"✓ Product deleted: {sku}")
            return True
        else:
            # Rollback
            self.products.append(product)
            return False
    
    def get_all_products(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """
        Get all products
        
        Args:
            active_only: Return only active products
        
        Returns:
            List of product dictionaries
        """
        if active_only:
            return [p for p in self.products if p.get('active', True)]
        return self.products.copy()
    
    def get_class_mapping(self) -> Dict[int, str]:
        """
        Get YOLO class ID to SKU mapping
        
        Returns:
            Dictionary {class_id: sku}
        """
        mapping = {}
        for product in self.products:
            if product.get('active', True):
                class_id = product.get('class_id')
                if class_id is not None:
                    mapping[class_id] = product['sku']
        return mapping
    
    def get_class_names(self) -> Dict[int, str]:
        """
        Get YOLO class ID to product name mapping
        
        Returns:
            Dictionary {class_id: product_name}
        """
        mapping = {}
        for product in self.products:
            if product.get('active', True):
                class_id = product.get('class_id')
                if class_id is not None:
                    mapping[class_id] = product['name']
        return mapping
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get registry statistics
        
        Returns:
            Statistics dictionary
        """
        active_products = [p for p in self.products if p.get('active', True)]
        
        total_detections = sum(p.get('detection_count', 0) for p in active_products)
        avg_confidence = sum(p.get('model_confidence_avg', 0.0) 
                           for p in active_products) / len(active_products) if active_products else 0.0
        
        return {
            "total_products": len(self.products),
            "active_products": len(active_products),
            "inactive_products": len(self.products) - len(active_products),
            "total_detections": total_detections,
            "avg_confidence": round(avg_confidence, 4),
            "categories": len(set(p['category'] for p in self.products))
        }
    
    def reload(self):
        """Reload products from database"""
        self.products = self._load_products()


# Global instance
_product_registry = None


def get_product_registry() -> ProductRegistry:
    """Get global product registry instance (singleton)"""
    global _product_registry
    if _product_registry is None:
        _product_registry = ProductRegistry()
    return _product_registry
