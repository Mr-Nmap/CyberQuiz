"""
Base Model - Basis-Klasse für alle Models
"""

from typing import Dict, Any
from abc import ABC, abstractmethod
import json


class BaseModel(ABC):
    """
    Abstrakte Basis-Klasse für alle Models
    Bietet grundlegende Funktionalität für Serialisierung und Validierung
    """
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Konvertiert das Model zu einem Dictionary
        Kann in Subklassen überschrieben werden für custom Serialisierung
        
        Returns:
            Dictionary-Repräsentation des Models
        """
        result = {}
        for key, value in self.__dict__.items():
            if not key.startswith('_'):
                if isinstance(value, BaseModel):
                    result[key] = value.to_dict()
                elif isinstance(value, list):
                    result[key] = [
                        item.to_dict() if isinstance(item, BaseModel) else item
                        for item in value
                    ]
                else:
                    result[key] = value
        return result
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseModel':
        """
        Erstellt eine Model-Instanz aus einem Dictionary
        Muss in Subklassen implementiert werden
        
        Args:
            data: Dictionary mit Model-Daten
            
        Returns:
            Model-Instanz
        """
        pass
    
    def to_json(self) -> str:
        """
        Konvertiert das Model zu JSON
        
        Returns:
            JSON-String
        """
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'BaseModel':
        """
        Erstellt eine Model-Instanz aus JSON
        
        Args:
            json_str: JSON-String
            
        Returns:
            Model-Instanz
        """
        data = json.loads(json_str)
        return cls.from_dict(data)
    
    def validate(self) -> bool:
        """
        Validiert das Model
        Kann in Subklassen überschrieben werden
        
        Returns:
            True wenn valide, sonst False
        """
        return True
    
    def __repr__(self) -> str:
        """String-Repräsentation für Debugging"""
        class_name = self.__class__.__name__
        attrs = ', '.join(f"{k}={v!r}" for k, v in self.__dict__.items() if not k.startswith('_'))
        return f"{class_name}({attrs})"
    
    def __eq__(self, other) -> bool:
        """Gleichheits-Vergleich basierend auf Attributen"""
        if not isinstance(other, self.__class__):
            return False
        return self.__dict__ == other.__dict__
