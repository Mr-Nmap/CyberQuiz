"""
Quiz View Callbacks - Callback-Methoden für QuizView
"""

def add_quiz_view_callbacks(quiz_view):
    """Fügt Callback-Methoden zum QuizView hinzu"""
    
    def _on_filter_changed(self):
        """Callback für Filter-Änderung"""
        if self.on_filter_changed:
            self.on_filter_changed(self.filter_var.get())
    
    def _on_random_changed(self):
        """Callback für Random-Modus"""
        if self.on_random_changed:
            self.on_random_changed(self.random_var.get())
    
    def _on_shuffle_changed(self):
        """Callback für Shuffle-Modus"""
        if self.on_shuffle_changed:
            self.on_shuffle_changed(self.shuffle_var.get())
    
    def _on_favorite_clicked(self):
        """Callback für Favoriten-Button"""
        if self.on_favorite_clicked:
            self.on_favorite_clicked()
    
    def update_favorite_button(self, is_favorite: bool):
        """Aktualisiert Favoriten-Button"""
        if is_favorite:
            self.favorite_button.config(text="★ Favorit")
        else:
            self.favorite_button.config(text="☆ Favorit")
    
    # Füge Methoden zum View hinzu
    quiz_view._on_filter_changed = lambda: _on_filter_changed(quiz_view)
    quiz_view._on_random_changed = lambda: _on_random_changed(quiz_view)
    quiz_view._on_shuffle_changed = lambda: _on_shuffle_changed(quiz_view)
    quiz_view._on_favorite_clicked = lambda: _on_favorite_clicked(quiz_view)
    quiz_view.update_favorite_button = lambda is_fav: update_favorite_button(quiz_view, is_fav)
