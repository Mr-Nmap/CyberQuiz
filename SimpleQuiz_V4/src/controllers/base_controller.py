"""
Base Controller - Basis-Klasse für alle Controllers
"""

from abc import ABC
from typing import Optional
from src.events.event_bus import EventBus


class BaseController(ABC):
    """
    Abstrakte Basis-Klasse für alle Controllers
    Verbindet Models und Views, verwaltet Business Logic
    """
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        """
        Initialisiert den Controller
        
        Args:
            event_bus: EventBus-Instanz für Event-Handling
        """
        self.event_bus = event_bus or EventBus()
        self._event_subscriptions = []
    
    def subscribe_to_event(self, event_type: type, callback):
        """
        Registriert einen Event-Handler
        
        Args:
            event_type: Typ des Events
            callback: Callback-Funktion
        """
        self.event_bus.subscribe(event_type, callback)
        self._event_subscriptions.append((event_type, callback))
    
    def publish_event(self, event):
        """
        Veröffentlicht ein Event
        
        Args:
            event: Event-Instanz
        """
        self.event_bus.publish(event)
    
    def cleanup(self):
        """
        Räumt Event-Subscriptions auf
        Sollte beim Zerstören des Controllers aufgerufen werden
        """
        for event_type, callback in self._event_subscriptions:
            self.event_bus.unsubscribe(event_type, callback)
        self._event_subscriptions.clear()
    
    def __del__(self):
        """Destruktor - räumt automatisch auf"""
        try:
            self.cleanup()
        except:
            pass
