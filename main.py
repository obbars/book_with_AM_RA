"""
Крестики-нолики (Tic-Tac-Toe) на Kivy
"""

from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.popup import Popup
from kivy.clock import Clock

# Устанавливаем размер окна (для удобства на компьютере)
Window.size = (400, 500)


class TicTacToeGame:
    """Логика игры"""
    
    def __init__(self):
        self.board = [' '] * 9
        self.current_player = 'X'
        self.game_over = False
        self.winner = None
        
    def make_move(self, position):
        """Сделать ход"""
        if not self.game_over and self.board[position] == ' ':
            self.board[position] = self.current_player
            if self.check_winner():
                self.game_over = True
                self.winner = self.current_player
            elif ' ' not in self.board:
                self.game_over = True
                self.winner = 'Ничья'
            else:
                self.current_player = 'O' if self.current_player == 'X' else 'X'
            return True
        return False
    
    def check_winner(self):
        """Проверить победителя"""
        win_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # горизонтали
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # вертикали
            [0, 4, 8], [2, 4, 6]              # диагонали
        ]
        
        for combo in win_combinations:
            if (self.board[combo[0]] == self.board[combo[1]] == 
                self.board[combo[2]] != ' '):
                return True
        return False
    
    def reset(self):
        """Сбросить игру"""
        self.__init__()


class TicTacToeButton(Button):
    """Кнопка для игрового поля"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_size = 40
        self.background_color = (0.9, 0.9, 0.9, 1)
        self.background_normal = ''
        self.color = (0.2, 0.2, 0.2, 1)
        self.border = (2, 2, 2, 2)
        
        # Добавляем рамку
        with self.canvas.before:
            Color(0.5, 0.5, 0.5, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class TicTacToeBoard(GridLayout):
    """Игровое поле"""
    
    def __init__(self, game, **kwargs):
        super().__init__(**kwargs)
        self.game = game
        self.cols = 3
        self.spacing = 2
        self.padding = 2
        
        self.buttons = []
        for i in range(9):
            btn = TicTacToeButton()
            btn.bind(on_press=lambda btn, pos=i: self.on_button_press(pos))
            self.buttons.append(btn)
            self.add_widget(btn)
        
        # Обновляем кнопки
        self.update_buttons()
    
    def on_button_press(self, position):
        """Обработка нажатия на кнопку"""
        if self.game.make_move(position):
            self.update_buttons()
    
    def update_buttons(self):
        """Обновить текст на кнопках"""
        for i, btn in enumerate(self.buttons):
            btn.text = self.game.board[i]
            if self.game.board[i] == 'X':
                btn.background_color = (0.8, 0.9, 1, 1)  # Светло-голубой
                btn.color = (0, 0, 0.5, 1)
            elif self.game.board[i] == 'O':
                btn.background_color = (1, 0.8, 0.8, 1)  # Светло-розовый
                btn.color = (0.5, 0, 0, 1)
            else:
                btn.background_color = (0.95, 0.95, 0.95, 1)
                btn.color = (0.2, 0.2, 0.2, 1)


class TicTacToeApp(App):
    """Главное приложение"""
    
    def build(self):
        self.game = TicTacToeGame()
        
        # Главный контейнер
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Заголовок
        title = Label(
            text='Крестики-нолики',
            font_size=32,
            size_hint_y=0.15,
            color=(0.1, 0.1, 0.1, 1)
        )
        title.bind(size=self.update_title_rect)
        with title.canvas.before:
            Color(0.7, 0.7, 0.9, 1)
            title.rect = Rectangle(pos=title.pos, size=title.size)
        title.bind(pos=lambda w, p: setattr(w.rect, 'pos', p))
        title.bind(size=lambda w, s: setattr(w.rect, 'size', s))
        root.add_widget(title)
        
        # Информационная панель
        self.info_label = Label(
            text='Ход: X',
            font_size=20,
            size_hint_y=0.1,
            color=(0.2, 0.2, 0.2, 1)
        )
        root.add_widget(self.info_label)
        
        # Игровое поле
        self.board = TicTacToeBoard(self.game)
        root.add_widget(self.board)
        
        # Кнопки управления
        buttons_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=0.15,
            spacing=10
        )
        
        reset_btn = Button(
            text='Новая игра',
            font_size=18,
            background_color=(0.3, 0.6, 0.3, 1),
            background_normal='',
            color=(1, 1, 1, 1)
        )
        reset_btn.bind(on_press=self.reset_game)
        buttons_layout.add_widget(reset_btn)
        
        quit_btn = Button(
            text='Выход',
            font_size=18,
            background_color=(0.8, 0.3, 0.3, 1),
            background_normal='',
            color=(1, 1, 1, 1)
        )
        quit_btn.bind(on_press=self.stop)
        buttons_layout.add_widget(quit_btn)
        
        root.add_widget(buttons_layout)
        
        # Запускаем проверку состояния игры
        Clock.schedule_interval(self.check_game_state, 0.1)
        
        return root
    
    def update_title_rect(self, instance, value):
        instance.rect.pos = instance.pos
        instance.rect.size = instance.size
    
    def check_game_state(self, dt):
        """Проверить состояние игры и обновить информацию"""
        if self.game.game_over:
            if self.game.winner == 'Ничья':
                self.info_label.text = 'Ничья!'
            else:
                self.info_label.text = f'Победитель: {self.game.winner}!'
            self.info_label.color = (0.8, 0.2, 0.2, 1)
        else:
            self.info_label.text = f'Ход: {self.game.current_player}'
            self.info_label.color = (0.2, 0.2, 0.2, 1)
    
    def reset_game(self, instance):
        """Сбросить игру"""
        self.game.reset()
        self.board.game = self.game
        self.board.update_buttons()
        self.info_label.text = f'Ход: {self.game.current_player}'
        self.info_label.color = (0.2, 0.2, 0.2, 1)


if __name__ == '__main__':
    TicTacToeApp().run()