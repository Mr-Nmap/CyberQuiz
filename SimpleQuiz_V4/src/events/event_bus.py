"""
Event Bus - Central Event Management System
Singleton pattern for global event distribution
"""

import threading
from typing import Callable, Dict, List, Any
from collections import defaultdict


class EventBus:
    """
    Singleton Event Bus für Publish-Subscribe Pattern
    Thread-safe Implementation für Event-Handling
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._subscribers: Dict[type, List[Callable]] = defaultdict(list)
        self._lock = threading.Lock()
        self._initialized = True
    
    def subscribe(self, event_type: type, callback: Callable) -> None:
        """
        Registriert einen Callback für einen Event-Typ
        
        Args:
            event_type: Typ des Events (Event-Klasse)
            callback: Callback-Funktion die aufgerufen wird
        """
        with self._lock:
            if callback not in self._subscribers[event_type]:
                self._subscribers[event_type].append(callback)
    
    def unsubscribe(self, event_type: type, callback: Callable) -> None:
        """
        Entfernt einen Callback für einen Event-Typ
        
        Args:
            event_type: Typ des Events
            callback: Zu entfernende Callback-Funktion
        """
        with self._lock:
            if callback in self._subscribers[event_type]:
                self._subscribers[event_type].remove(callback)
    
    def publish(self, event: Any) -> None:
        """
        Veröffentlicht ein Event an alle Subscriber
        
        Args:
            event: Event-Instanz die veröffentlicht wird
        """
        event_type = type(event)
        
        with self._lock:
            subscribers = self._subscribers[event_type].copy()
        
        for callback in subscribers:
            try:
                callback(event)
            except Exception as e:
                print(f"Error in event callback: {e}")
    
    def clear(self) -> None:
        """Entfernt alle Subscriber (für Tests)"""
        with self._lock:
            self._subscribers.clear()
    
    def get_subscriber_count(self, event_type: type) -> int:
        """Gibt Anzahl der Subscriber für einen Event-Typ zurück"""
        with self._lock:
            return len(self._subscribers[event_type])
