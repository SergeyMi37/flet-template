import json
import os
from typing import Dict, Any

class SettingsStorage:
    def __init__(self, filename: str = "settings.json"):
        self.filename = filename

    def save_settings(self, settings: Dict[str, Any]) -> bool:
        """Сохранить настройки в файл"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
            return False

    def load_settings(self) -> Dict[str, Any]:
        """Загрузить настройки из файла"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return self.get_default_settings()
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
            return self.get_default_settings()

    def get_default_settings(self) -> Dict[str, Any]:
        """Получить настройки по умолчанию"""
        return {
            "theme": "light",
            "notifications": True,
            "language": "Русский",
            "geolocation_url": "",
            "geolocation_interval": 60,
            "geolocation_enabled": False
        }