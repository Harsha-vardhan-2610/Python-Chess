from PIL import Image as PILImage, ImageTk
from tkinter import *
import chess
import os

class ChessGUI:
    def __init__(self):
        self.window = Tk()
        self.window.title("Python Chess")
        self.window.configure(bg = "#f0f0f0")

        self.width = 800
        self.height = 700

        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()

        self.x = (self.screen_width // 2) - (self.width // 2)
        self.y = (self.screen_height // 2) - (self.height // 2)

        self.window.geometry(f"{self.width}x{self.height}+{self.x}-{self.y}")
        self.window.resizable(False, False)

        self.BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

        self.undo_stack = []
        self.redo_stack = []

        self.selected_square = None
        self.legal_squares = []
        self.captured_squares = []
        self.board_busy = False

        self.promotion_window = None
        self.promotion_source = None
        self.promotion_destination = None
        self.promotion_color = None

        self.captured_white = []
        self.captured_black = []

        self.chess_board = chess.Board()
        
        self.widgets()
        self.load_images()

        self.refresh_board()
        self.update_turn()

    def load_piece(self, filename):
        img = PILImage.open(os.path.join(self.BASE_DIR, filename)).convert("RGBA")
        img = img.resize((60, 60), PILImage.LANCZOS)
        return ImageTk.PhotoImage(img)
    
    def load_images(self):
        self.piece_images = {
            "r": self.load_piece("black_rock.png"),
            "n": self.load_piece("black_knight.png"),
            "b": self.load_piece("black_bishop.png"),
            "q": self.load_piece("black_queen.png"),
            "k": self.load_piece("black_king.png"),
            "p": self.load_piece("black_pawn.png"),

            "R": self.load_piece("white_rock.png"),
            "N": self.load_piece("white_knight.png"),
            "B": self.load_piece("white_bishop.png"),
            "Q": self.load_piece("white_queen.png"),
            "K": self.load_piece("white_king.png"),
            "P": self.load_piece("white_pawn.png"),
        }
    
    def refresh_board(self):
        self.canvas_board.delete("all")
        self.draw_board()
        self.draw_pieces()
        self.draw_captured()

    def draw_board(self):
        size = 75
        for row in range(8):
            for col in range(8):
                x1 = col * size
                y1 = row * size
                x2 = x1 + size
                y2 = y1 + size

                square = chess.square(col, 7 - row)
                        
                if (row + col) % 2 == 0:
                    color = "#F0D9B5"
                else:
                    color = "#B58863"

                if square == self.selected_square:
                    color = "#f6f669"

                if self.chess_board.is_checkmate():
                    winner = not self.chess_board.turn
                    winner_square = self.chess_board.king(winner)
                    loser_square = self.chess_board.king(self.chess_board.turn)

                    if square == loser_square:
                        color = "#ff4d4d"
                    elif square == winner_square:
                        color = "#7cfc00"

                elif self.chess_board.is_check():
                    king_square = self.chess_board.king(self.chess_board.turn)
                    if square == king_square:
                        color = "#ff6b6b"

                self.canvas_board.create_rectangle(x1, y1, x2, y2, outline = "", fill = color)

                if square in self.captured_squares:
                    self.canvas_board.create_rectangle(x1, y1, x2, y2, fill = "#ff6b6b", outline = "")
                    
                if square in self.legal_squares:
                    cx = x1 + 75 // 2
                    cy = y1 + 75 // 2
                    self.canvas_board.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill = "#7fbf7f", outline = "")
                                  
    def draw_pieces(self):
        size = 75
        for row in range(8):
            for col in range(8):
                x = col * size
                y = row * size

                cx = x + size // 2
                cy = y + size // 2

                square = chess.square(col, 7 - row)
                piece = self.chess_board.piece_at(square)

                if piece:
                    piece_key = str(piece)
                    image = self.piece_images[piece_key]
                    self.canvas_board.create_image(cx, cy, image = image)
    
    def draw_captured(self):
        self.left_view.delete("all")
        self.right_view.delete("all")

        for i, piece in enumerate(self.captured_white):
            x = 25 + (i % 2) * 45
            y = 25 + (i // 2) * 45
            self.left_view.create_image(x, y, image = self.piece_images[piece])
            
        for i, piece in enumerate(self.captured_black):
            x = 25 + (i % 2) * 45
            y = 25 + (i // 2) * 45
            self.right_view.create_image(x, y, image = self.piece_images[piece])
        
    def update_turn(self):
        if self.chess_board.turn:
            if self.chess_board.is_checkmate():
                self.turn.config(text = "Black Wins")
            elif self.chess_board.is_check():
                self.turn.config(text = "White King in Danger!")
            else:
                self.turn.config(text = "White turn to move")
        else:
            if self.chess_board.is_checkmate():
                self.turn.config(text = "White wins")
            elif self.chess_board.is_check():
                self.turn.config(text = "Black King in Danger!")
            else:
                self.turn.config(text = "Black turn to move")
    
    def update_legal_moves(self):
        self.legal_squares.clear()
        self.captured_squares.clear()

        for move in self.chess_board.legal_moves:
            if move.from_square == self.selected_square:
                if self.chess_board.piece_at(move.to_square):
                    self.captured_squares.append(move.to_square)
                else:
                    self.legal_squares.append(move.to_square)

    def onClick(self, event):
        if self.board_busy:
            return
        self.board_busy = True

        try:            
            col = event.x // 75
            row = event.y // 75

            square = chess.square(col, 7 - row)
            piece = self.chess_board.piece_at(square)

            if self.selected_square is None:
                if piece:
                    self.selected_square = square
                    self.update_legal_moves()
                    self.refresh_board()
            
            else:
                selected_piece = self.chess_board.piece_at(self.selected_square)

                if piece and piece.color == selected_piece.color:
                    self.selected_square = square
                    self.update_legal_moves()
                    self.refresh_board()

                else:
                    source = chess.square_name(self.selected_square)
                    destination = chess.square_name(square)

                    if selected_piece.piece_type == chess.PAWN:

                        promotion_move = chess.Move.from_uci(source + destination + "q")
                        if promotion_move in self.chess_board.legal_moves:

                            if destination.endswith("8"):
                                self.promotion_source = source
                                self.promotion_destination = destination
                                self.promotion_color = chess.WHITE

                                self.show_promotion_popup(event.x_root, event.y_root)
                                return

                            elif destination.endswith("1"):
                                self.promotion_source = source
                                self.promotion_destination = destination
                                self.promotion_color = chess.BLACK

                                self.show_promotion_popup(event.x_root, event.y_root)
                                return
                        
                    move = chess.Move.from_uci(source + destination)
                    if move in self.chess_board.legal_moves:

                        captured_piece = self.chess_board.piece_at(square)
                        if captured_piece:
                            if captured_piece.color == chess.WHITE:
                                self.captured_white.append(str(captured_piece))
                            else:
                                self.captured_black.append(str(captured_piece))
                        
                        self.chess_board.push(move)
                        self.update_turn()

                        self.undo_stack.append((move, captured_piece))
                        self.redo_stack.clear()

                        self.legal_squares.clear()
                        self.captured_squares.clear()

                self.refresh_board()
                self.selected_square = None
        finally:
            if not (self.promotion_window and self.promotion_window.winfo_exists()):
                self.board_busy = False

    def show_promotion_popup(self, x, y):
        self.promotion_window = Toplevel(self.window)
        self.promotion_window.title("Choose promotion")
        self.promotion_window.geometry(f"+{x - 120}+{y - 80}")
        self.promotion_window.transient(self.window)
        self.promotion_window.grab_set()
        self.promotion_window.protocol("WM_DELETE_WINDOW", self.cancel_promotion)

        if self.promotion_color == chess.WHITE:
            Button(self.promotion_window, image = self.piece_images['Q'], command = lambda: self.promote('q')).grid(row = 0, column = 1)
            Button(self.promotion_window, image = self.piece_images['R'], command = lambda: self.promote('r')).grid(row = 0, column = 2)
            Button(self.promotion_window, image = self.piece_images['B'], command = lambda: self.promote('b')).grid(row = 0, column = 3)
            Button(self.promotion_window, image = self.piece_images['N'], command = lambda: self.promote('n')).grid(row = 0, column = 4)
        
        elif self.promotion_color == chess.BLACK:
            Button(self.promotion_window, image = self.piece_images['q'], command = lambda: self.promote('q')).grid(row = 0, column = 1)
            Button(self.promotion_window, image = self.piece_images['r'], command = lambda: self.promote('r')).grid(row = 0, column = 2)
            Button(self.promotion_window, image = self.piece_images['b'], command = lambda: self.promote('b')).grid(row = 0, column = 3)
            Button(self.promotion_window, image = self.piece_images['n'], command = lambda: self.promote('n')).grid(row = 0, column = 4)
    
    def promote(self, piece):
        try:
            self.selected_square = None
            self.legal_squares.clear()
            self.captured_squares.clear()

            move = chess.Move.from_uci(self.promotion_source + self.promotion_destination + piece)

            captured_piece = self.chess_board.piece_at(move.to_square)
            if captured_piece:
                if captured_piece.color == chess.WHITE:
                    self.captured_white.append(str(captured_piece))
                else:
                    self.captured_black.append(str(captured_piece))
            
            self.chess_board.push(move)
            self.undo_stack.append((move, captured_piece))
            self.redo_stack.clear()
            
            self.promotion_window.destroy()
            self.update_turn()
            self.refresh_board()
        finally:
            self.board_busy = False
    
    def cancel_promotion(self):
        self.promotion_window.destroy()
        self.promotion_window = None
        self.promotion_source = None
        self.selected_square = None
        self.legal_squares.clear()
        self.captured_squares.clear()
        self.board_busy = False
        self.refresh_board()
    
    def undo_move(self):
        if self.board_busy:
            return
        self.board_busy = True

        try:
            if self.undo_stack:
                move, captured_piece = self.undo_stack.pop()
                self.chess_board.pop()

                if captured_piece:
                    if captured_piece.color == chess.WHITE:
                        if self.captured_white:
                            self.captured_white.pop()
                    else:
                        if self.captured_black:
                            self.captured_black.pop()

                self.update_turn()
                self.redo_stack.append((move, captured_piece))

                self.legal_squares.clear()
                self.captured_squares.clear()

            self.refresh_board()
        finally:
            self.board_busy = False
        
        
    def reset_game(self):
        if self.board_busy:
            return
        self.board_busy = True

        try:
            self.chess_board = chess.Board()
            self.update_turn()

            self.undo_stack.clear()
            self.redo_stack.clear()        

            self.selected_square = None
            self.legal_squares.clear()

            self.captured_squares.clear()
            self.captured_black.clear()
            self.captured_white.clear()
            
            self.refresh_board()
        finally:
            self.board_busy = False

    def redo_move(self):
        if self.board_busy:
            return
        self.board_busy = True

        try:
            if self.redo_stack:
                move, captured_piece = self.redo_stack.pop()
                self.chess_board.push(move)

                if captured_piece:
                    if captured_piece.color == chess.WHITE:
                        self.captured_white.append(str(captured_piece))
                    else:
                        self.captured_black.append(str(captured_piece))

                self.update_turn()
                self.undo_stack.append((move, captured_piece))
                            
                self.legal_squares.clear()
                self.captured_squares.clear()
            self.refresh_board()       
        finally:
            self.board_busy = False

    def widgets(self):        
        top_controls = Frame(self.window)
        top_controls.grid(row = 0, column = 0, columnspan = 3)


        undo_btn = Button(top_controls, text="↶ Undo", fg = "grey", relief = "flat", command = self.undo_move, font = (("Segoe UI"), 12), padx = 15)
        undo_btn.grid(row = 0, column = 1, padx = (0, 20))

        reset_btn = Button(top_controls, text="↺ Reset", fg = "grey", relief = "flat", command = self.reset_game, font = (("Segoe UI"), 12), padx = 15)
        reset_btn.grid(row = 0, column = 2, padx = 20)

        redo_btn = Button(top_controls, text="↷ Redo", fg = "grey", relief = "flat", command = self.redo_move, font = (("Segoe UI"), 12), padx = 15)
        redo_btn.grid(row = 0, column = 3, padx = (20, 0))


        self.turn = Label(self.window, text = "White turn to move", bg = "#2c3e50", fg = "white", font = ("Arial", 30, "bold"), relief = "flat")
        self.turn.grid(row = 1, column = 0, columnspan = 3, sticky = "ew")

        self.left_view = Canvas(self.window, bg = "#eaeaea", width = "100", height = "600", relief = "flat", highlightthickness = 0)
        self.left_view.grid(row = 2, column = 0)

        self.canvas_board = Canvas(self.window, width = 600, height = 600, bg = "#f0d9b5", relief = "flat", highlightthickness = 0, bd = 0)
        self.canvas_board.grid(row = 2, column = 1)
        self.canvas_board.bind("<Button-1>", self.onClick)

        self.right_view = Canvas(self.window, bg = "#eaeaea", width = "100", height = "600", relief = "flat", highlightthickness = 0)
        self.right_view.grid(row = 2, column = 2)

    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = ChessGUI()
    app.run()
