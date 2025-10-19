"""
Configuration management system for AutoSniper
"""

import json
import os
from typing import List, Dict, Any
from pathlib import Path
from src.config import Config

class ConfigManager:
    def __init__(self):
        self.config_file = Path("config.json")
        self.default_config = {
            "price_threshold_percentage": 15,
            "monitored_models": ["Honda Civic", "Toyota Corolla", "Suzuki Alto", "Honda City"],
            "scraping_interval_minutes": 5,
            "whatsapp_enabled": True,
            "ai_analysis_enabled": True,
            # Advanced filters
            "year_filter": None,  # None means all years, or specific year like 2022
            "city_filter": None,  # None means all cities, or specific city like "Lahore"
            "make_filter": None,  # None means all makes, or specific make like "Honda"
            "model_filter": None,  # None means all models, or specific model like "Civic"
            "price_range_min": None,  # Minimum price filter
            "price_range_max": None,  # Maximum price filter
        }
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                merged_config = {**self.default_config, **config}
                return merged_config
            else:
                # Create default config file
                self._save_config(self.default_config)
                return self.default_config
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.default_config
    
    def _save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self.config.copy()
    
    def update_config(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update configuration with new values"""
        try:
            # Validate updates
            validated_updates = self._validate_updates(updates)
            
            # Update config
            self.config.update(validated_updates)
            
            # Save to file
            self._save_config(self.config)
            
            # Update environment variables for immediate effect
            self._update_environment()
            
            return self.config.copy()
        except Exception as e:
            print(f"Error updating config: {e}")
            raise
    
    def _validate_updates(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration updates"""
        validated = {}
        
        if "price_threshold_percentage" in updates:
            threshold = updates["price_threshold_percentage"]
            if isinstance(threshold, (int, float)) and 0 <= threshold <= 100:
                validated["price_threshold_percentage"] = float(threshold)
            else:
                raise ValueError("Price threshold must be between 0 and 100")
        
        if "monitored_models" in updates:
            models = updates["monitored_models"]
            if isinstance(models, list) and all(isinstance(m, str) for m in models):
                validated["monitored_models"] = [m.strip() for m in models if m.strip()]
            else:
                raise ValueError("Monitored models must be a list of strings")
        
        if "scraping_interval_minutes" in updates:
            interval = updates["scraping_interval_minutes"]
            if isinstance(interval, (int, float)) and 1 <= interval <= 60:
                validated["scraping_interval_minutes"] = int(interval)
            else:
                raise ValueError("Scraping interval must be between 1 and 60 minutes")
        
        if "whatsapp_enabled" in updates:
            validated["whatsapp_enabled"] = bool(updates["whatsapp_enabled"])
        
        if "ai_analysis_enabled" in updates:
            validated["ai_analysis_enabled"] = bool(updates["ai_analysis_enabled"])
        
        # Advanced filters validation
        if "year_filter" in updates:
            year = updates["year_filter"]
            if year is None or (isinstance(year, int) and 1990 <= year <= 2025):
                validated["year_filter"] = year
            else:
                raise ValueError("Year filter must be None or a year between 1990-2025")
        
        if "city_filter" in updates:
            city = updates["city_filter"]
            if city is None or (isinstance(city, str) and city.strip()):
                validated["city_filter"] = city.strip() if city else None
            else:
                raise ValueError("City filter must be None or a non-empty string")
        
        if "make_filter" in updates:
            make = updates["make_filter"]
            if make is None or (isinstance(make, str) and make.strip()):
                validated["make_filter"] = make.strip() if make else None
            else:
                raise ValueError("Make filter must be None or a non-empty string")
        
        if "model_filter" in updates:
            model = updates["model_filter"]
            if model is None or (isinstance(model, str) and model.strip()):
                validated["model_filter"] = model.strip() if model else None
            else:
                raise ValueError("Model filter must be None or a non-empty string")
        
        if "price_range_min" in updates:
            min_price = updates["price_range_min"]
            if min_price is None or (isinstance(min_price, (int, float)) and min_price >= 0):
                validated["price_range_min"] = float(min_price) if min_price is not None else None
            else:
                raise ValueError("Minimum price must be None or a positive number")
        
        if "price_range_max" in updates:
            max_price = updates["price_range_max"]
            if max_price is None or (isinstance(max_price, (int, float)) and max_price >= 0):
                validated["price_range_max"] = float(max_price) if max_price is not None else None
            else:
                raise ValueError("Maximum price must be None or a positive number")
        
        return validated
    
    def _update_environment(self):
        """Update environment variables with new config"""
        try:
            # Update environment variables for immediate effect
            os.environ["PRICE_THRESHOLD_PERCENTAGE"] = str(self.config["price_threshold_percentage"])
            os.environ["MONITORED_MODELS"] = ", ".join(self.config["monitored_models"])
            os.environ["SCRAPING_INTERVAL_MINUTES"] = str(self.config["scraping_interval_minutes"])
        except Exception as e:
            print(f"Error updating environment: {e}")
    
    def get_price_threshold(self) -> float:
        """Get current price threshold percentage"""
        return self.config["price_threshold_percentage"]
    
    def get_monitored_models(self) -> List[str]:
        """Get current monitored models"""
        return self.config["monitored_models"].copy()
    
    def get_scraping_interval(self) -> int:
        """Get current scraping interval in minutes"""
        return self.config["scraping_interval_minutes"]
    
    def is_whatsapp_enabled(self) -> bool:
        """Check if WhatsApp notifications are enabled"""
        return self.config["whatsapp_enabled"]
    
    def is_ai_analysis_enabled(self) -> bool:
        """Check if AI analysis is enabled"""
        return self.config["ai_analysis_enabled"]
    
    def get_year_filter(self) -> int:
        """Get year filter"""
        return self.config.get("year_filter")
    
    def get_city_filter(self) -> str:
        """Get city filter"""
        return self.config.get("city_filter")
    
    def get_make_filter(self) -> str:
        """Get make filter"""
        return self.config.get("make_filter")
    
    def get_model_filter(self) -> str:
        """Get model filter"""
        return self.config.get("model_filter")
    
    def get_price_range_min(self) -> float:
        """Get minimum price filter"""
        return self.config.get("price_range_min")
    
    def get_price_range_max(self) -> float:
        """Get maximum price filter"""
        return self.config.get("price_range_max")
    
    def reset_to_defaults(self) -> Dict[str, Any]:
        """Reset configuration to defaults"""
        self.config = self.default_config.copy()
        self._save_config(self.config)
        self._update_environment()
        return self.config.copy()

# Global config manager instance
config_manager = ConfigManager()
