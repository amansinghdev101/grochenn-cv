# utils/config.py - Enhanced Configuration Manager
"""
Configuration management system
YAML file se settings load karta hai, fallback to default values
"""

import yaml
import os
from pathlib import Path
from typing import Any, Dict

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent
CONFIG_FILE = PROJECT_ROOT / "config.yaml"

# Default configuration (fallback)
DEFAULT_CONFIG = {
    'camera': {
        'source': 0,
        'resolution': [1920, 1080],
        'fps': 30,
        'frame_skip': 2
    },
    'detection': {
        'model_path': 'models/unified_model_v1.pt',
        'confidence_threshold': 0.7,
        'nms_threshold': 0.45,
        'device': 'cuda',
        'max_detections': 10,
        'debounce_time': 2.0
    },
    'training': {
        'base_model': 'yolov8s.pt',
        'epochs': 100,
        'batch_size': 16,
        'image_size': 640,
        'augmentation': True,
        'train_val_split': 0.8,
        'sam2_checkpoint': 'models/sam2_checkpoint.pth'
    },
    'rotating_disk': {
        'enabled': True,
        'port': 'COM3',
        'baud_rate': 9600,
        'rotation_steps': 36,
        'rotation_speed': 50,
        'capture_delay': 1.0
    },
    'logging': {
        'enabled': True,
        'log_directory': 'logs',
        'archive_days': 30,
        'buffer_size': 100,
        'save_images': False
    },
    'sku': {
        'prefix': 'PROD',
        'separator': '_',
        'number_padding': 3
    },
    'ui': {
        'theme': 'light',
        'show_fps': True,
        'show_confidence': True,
        'bbox_color': [0, 255, 0],
        'bbox_thickness': 2
    }
}


class Config:
    """Configuration manager class"""
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration
        
        Args:
            config_path: Path to config.yaml file (optional)
        """
        self.config_path = Path(config_path) if config_path else CONFIG_FILE
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = yaml.safe_load(f)
                    print(f"✓ Configuration loaded from: {self.config_path}")
                    
                    # Merge with defaults (for missing keys)
                    return self._merge_configs(DEFAULT_CONFIG, loaded_config)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}")
                print("Using default configuration")
                return DEFAULT_CONFIG.copy()
        else:
            print(f"⚠️  Config file not found: {self.config_path}")
            print("Using default configuration")
            return DEFAULT_CONFIG.copy()
    
    def _merge_configs(self, default: Dict, loaded: Dict) -> Dict:
        """
        Merge loaded config with defaults (recursive)
        
        Args:
            default: Default configuration
            loaded: Loaded configuration
        
        Returns:
            Merged configuration
        """
        result = default.copy()
        
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            path: Configuration path (e.g., 'camera.source')
            default: Default value if not found
        
        Returns:
            Configuration value
        
        Example:
            config.get('camera.source')  # Returns 0
            config.get('detection.confidence_threshold')  # Returns 0.7
        """
        keys = path.split('.')
        value = self._config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, path: str, value: Any):
        """
        Set configuration value using dot notation
        
        Args:
            path: Configuration path (e.g., 'camera.source')
            value: New value
        """
        keys = path.split('.')
        config = self._config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
    
    def save(self):
        """Save current configuration to YAML file"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, default_flow_style=False, sort_keys=False)
            print(f"✓ Configuration saved to: {self.config_path}")
        except Exception as e:
            print(f"❌ Error saving config: {e}")
    
    def reload(self):
        """Reload configuration from file"""
        self._config = self._load_config()
    
    @property
    def all(self) -> Dict[str, Any]:
        """Get complete configuration dictionary"""
        return self._config.copy()


# Global configuration instance
_global_config = None


def get_config() -> Config:
    """Get global configuration instance (singleton)"""
    global _global_config
    if _global_config is None:
        _global_config = Config()
    return _global_config


def reload_config():
    """Reload global configuration"""
    global _global_config
    if _global_config:
        _global_config.reload()
    else:
        _global_config = Config()


# Backward compatibility - Legacy variables
config = get_config()
MODEL_NAME = config.get('detection.model_path', 'yolov8m.pt')
CONF_THRESHOLD = config.get('detection.confidence_threshold', 0.5)
CAMERA_SOURCE = config.get('camera.source', 0)
USE_GPU = config.get('detection.device', 'cuda') == 'cuda'
