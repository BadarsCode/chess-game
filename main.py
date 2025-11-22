import tkinter as tk
from tkinter import messagebox
import copy

class ChessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Chess Game")
        self.root.resizable(False, False)
        
        self.board_size = 8
        self.square_size = 70
        self.selected_piece = None
        self.selected_pos = None
        self.current_player = "white"
        self.move_history = []
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_rook_a_moved = False
        self.white_rook_h_moved = False
        self.black_rook_a_moved = False
        self.black_rook_h_moved = False
        self.en_passant_target = None
        
        # Initialize board
        self.board = self.create_initial_board()
        
        # Create UI
        self.create_widgets()
        self.draw_board()
        
    def create_initial_board(self):
        board = [[None for _ in range(8)] for _ in range(8)]
        
        # Place pawns
        for col in range(8):
            board[1][col] = {"type": "pawn", "color": "black"}
            board[6][col] = {"type": "pawn", "color": "white"}
        
        # Place other pieces
        pieces = ["rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook"]
        for col, piece in enumerate(pieces):
            board[0][col] = {"type": piece, "color": "black"}
            board[7][col] = {"type": piece, "color": "white"}
        
        return board
    
    def create_widgets(self):
        self.info_frame = tk.Frame(self.root)
        self.info_frame.pack(pady=10)
        
        self.turn_label = tk.Label(self.info_frame, text="White's Turn", font=("Arial", 14, "bold"))
        self.turn_label.pack()
        
        self.canvas = tk.Canvas(
            self.root,
            width=self.square_size * self.board_size,
            height=self.square_size * self.board_size
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_square_click)
        
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(pady=10)
        
        self.reset_button = tk.Button(self.button_frame, text="New Game", command=self.reset_game)
        self.reset_button.pack()
    
    def draw_board(self):
        self.canvas.delete("all")
        
        # Draw squares
        for row in range(self.board_size):
            for col in range(self.board_size):
                x1 = col * self.square_size
                y1 = row * self.square_size
                x2 = x1 + self.square_size
                y2 = y1 + self.square_size
                
                color = "#F0D9B5" if (row + col) % 2 == 0 else "#B58863"
                
                # Highlight selected square
                if self.selected_pos and self.selected_pos == (row, col):
                    color = "#BACA44"
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
        
        # Draw pieces
        for row in range(self.board_size):
            for col in range(self.board_size):
                piece = self.board[row][col]
                if piece:
                    self.draw_piece(row, col, piece)
    
    def draw_piece(self, row, col, piece):
        x = col * self.square_size + self.square_size // 2
        y = row * self.square_size + self.square_size // 2
        
        symbols = {
            "king": "♔♚", "queen": "♕♛", "rook": "♖♜",
            "bishop": "♗♝", "knight": "♘♞", "pawn": "♙♟"
        }
        
        symbol = symbols[piece["type"]][0 if piece["color"] == "white" else 1]
        
        self.canvas.create_text(
            x, y, text=symbol, font=("Arial", 40),
            fill="white" if piece["color"] == "white" else "black"
        )
    
    def on_square_click(self, event):
        col = event.x // self.square_size
        row = event.y // self.square_size
        
        if 0 <= row < 8 and 0 <= col < 8:
            if self.selected_piece:
                self.try_move(row, col)
            else:
                self.select_piece(row, col)
    
    def select_piece(self, row, col):
        piece = self.board[row][col]
        if piece and piece["color"] == self.current_player:
            self.selected_piece = piece
            self.selected_pos = (row, col)
            self.draw_board()
    
    def try_move(self, to_row, to_col):
        from_row, from_col = self.selected_pos
        
        if self.is_valid_move(from_row, from_col, to_row, to_col):
            # Check for castling
            if self.selected_piece["type"] == "king" and abs(to_col - from_col) == 2:
                self.perform_castling(from_row, from_col, to_row, to_col)
            else:
                # Store en passant info
                en_passant_capture = None
                if (self.selected_piece["type"] == "pawn" and 
                    to_col != from_col and self.board[to_row][to_col] is None):
                    en_passant_capture = (from_row, to_col)
                
                # Make the move
                captured = self.board[to_row][to_col]
                self.board[to_row][to_col] = self.selected_piece
                self.board[from_row][from_col] = None
                
                # Handle en passant capture
                if en_passant_capture:
                    self.board[en_passant_capture[0]][en_passant_capture[1]] = None
                
                # Update en passant target
                if self.selected_piece["type"] == "pawn" and abs(to_row - from_row) == 2:
                    self.en_passant_target = ((from_row + to_row) // 2, from_col)
                else:
                    self.en_passant_target = None
                
                # Check for pawn promotion
                if self.selected_piece["type"] == "pawn" and (to_row == 0 or to_row == 7):
                    self.promote_pawn(to_row, to_col)
                
                # Update castling flags
                self.update_castling_flags(from_row, from_col)
            
            # Switch players
            self.current_player = "black" if self.current_player == "white" else "white"
            self.turn_label.config(text=f"{self.current_player.capitalize()}'s Turn")
            
            # Check for checkmate or stalemate
            if self.is_checkmate(self.current_player):
                winner = "Black" if self.current_player == "white" else "White"
                messagebox.showinfo("Checkmate!", f"{winner} wins!")
            elif self.is_stalemate(self.current_player):
                messagebox.showinfo("Stalemate!", "The game is a draw!")
        
        self.selected_piece = None
        self.selected_pos = None
        self.draw_board()
    
    def perform_castling(self, from_row, from_col, to_row, to_col):
        # Move king
        self.board[to_row][to_col] = self.selected_piece
        self.board[from_row][from_col] = None
        
        # Move rook
        if to_col > from_col:  # Kingside
            rook = self.board[from_row][7]
            self.board[from_row][5] = rook
            self.board[from_row][7] = None
        else:  # Queenside
            rook = self.board[from_row][0]
            self.board[from_row][3] = rook
            self.board[from_row][0] = None
        
        self.en_passant_target = None
    
    def update_castling_flags(self, from_row, from_col):
        piece = self.board[from_row][from_col] if from_row < 8 and from_col < 8 else None
        
        if self.selected_piece["type"] == "king":
            if self.selected_piece["color"] == "white":
                self.white_king_moved = True
            else:
                self.black_king_moved = True
        elif self.selected_piece["type"] == "rook":
            if self.selected_piece["color"] == "white":
                if from_col == 0:
                    self.white_rook_a_moved = True
                elif from_col == 7:
                    self.white_rook_h_moved = True
            else:
                if from_col == 0:
                    self.black_rook_a_moved = True
                elif from_col == 7:
                    self.black_rook_h_moved = True
    
    def promote_pawn(self, row, col):
        self.board[row][col] = {"type": "queen", "color": self.current_player}
    
    def is_valid_move(self, from_row, from_col, to_row, to_col):
        piece = self.board[from_row][from_col]
        target = self.board[to_row][to_col]
        
        # Can't capture own piece
        if target and target["color"] == piece["color"]:
            return False
        
        # Check piece-specific movement
        valid = False
        if piece["type"] == "pawn":
            valid = self.is_valid_pawn_move(from_row, from_col, to_row, to_col)
        elif piece["type"] == "rook":
            valid = self.is_valid_rook_move(from_row, from_col, to_row, to_col)
        elif piece["type"] == "knight":
            valid = self.is_valid_knight_move(from_row, from_col, to_row, to_col)
        elif piece["type"] == "bishop":
            valid = self.is_valid_bishop_move(from_row, from_col, to_row, to_col)
        elif piece["type"] == "queen":
            valid = self.is_valid_queen_move(from_row, from_col, to_row, to_col)
        elif piece["type"] == "king":
            valid = self.is_valid_king_move(from_row, from_col, to_row, to_col)
        
        if not valid:
            return False
        
        # Check if move would put own king in check
        return not self.would_be_in_check(from_row, from_col, to_row, to_col, piece["color"])
    
    def is_valid_pawn_move(self, from_row, from_col, to_row, to_col):
        piece = self.board[from_row][from_col]
        target = self.board[to_row][to_col]
        direction = -1 if piece["color"] == "white" else 1
        
        # Forward move
        if from_col == to_col:
            if to_row == from_row + direction and target is None:
                return True
            # Double move from starting position
            start_row = 6 if piece["color"] == "white" else 1
            if (from_row == start_row and to_row == from_row + 2 * direction and
                target is None and self.board[from_row + direction][from_col] is None):
                return True
        
        # Capture
        if abs(to_col - from_col) == 1 and to_row == from_row + direction:
            if target and target["color"] != piece["color"]:
                return True
            # En passant
            if self.en_passant_target == (to_row, to_col):
                return True
        
        return False
    
    def is_valid_rook_move(self, from_row, from_col, to_row, to_col):
        if from_row != to_row and from_col != to_col:
            return False
        return self.is_path_clear(from_row, from_col, to_row, to_col)
    
    def is_valid_knight_move(self, from_row, from_col, to_row, to_col):
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        return (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)
    
    def is_valid_bishop_move(self, from_row, from_col, to_row, to_col):
        if abs(to_row - from_row) != abs(to_col - from_col):
            return False
        return self.is_path_clear(from_row, from_col, to_row, to_col)
    
    def is_valid_queen_move(self, from_row, from_col, to_row, to_col):
        return (self.is_valid_rook_move(from_row, from_col, to_row, to_col) or
                self.is_valid_bishop_move(from_row, from_col, to_row, to_col))
    
    def is_valid_king_move(self, from_row, from_col, to_row, to_col):
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Normal king move
        if row_diff <= 1 and col_diff <= 1:
            return True
        
        # Castling
        if row_diff == 0 and col_diff == 2:
            return self.can_castle(from_row, from_col, to_row, to_col)
        
        return False
    
    def can_castle(self, from_row, from_col, to_row, to_col):
        piece = self.board[from_row][from_col]
        
        # Check if king has moved
        if piece["color"] == "white" and self.white_king_moved:
            return False
        if piece["color"] == "black" and self.black_king_moved:
            return False
        
        # Check if king is in check
        if self.is_in_check(piece["color"]):
            return False
        
        # Kingside castling
        if to_col > from_col:
            rook = self.board[from_row][7]
            if not rook or rook["type"] != "rook":
                return False
            if piece["color"] == "white" and self.white_rook_h_moved:
                return False
            if piece["color"] == "black" and self.black_rook_h_moved:
                return False
            
            # Check path is clear
            for col in range(from_col + 1, 7):
                if self.board[from_row][col] is not None:
                    return False
            
            # Check king doesn't pass through check
            for col in range(from_col, to_col + 1):
                if self.would_be_in_check(from_row, from_col, from_row, col, piece["color"]):
                    return False
        
        # Queenside castling
        else:
            rook = self.board[from_row][0]
            if not rook or rook["type"] != "rook":
                return False
            if piece["color"] == "white" and self.white_rook_a_moved:
                return False
            if piece["color"] == "black" and self.black_rook_a_moved:
                return False
            
            # Check path is clear
            for col in range(1, from_col):
                if self.board[from_row][col] is not None:
                    return False
            
            # Check king doesn't pass through check
            for col in range(to_col, from_col + 1):
                if self.would_be_in_check(from_row, from_col, from_row, col, piece["color"]):
                    return False
        
        return True
    
    def is_path_clear(self, from_row, from_col, to_row, to_col):
        row_step = 0 if from_row == to_row else (1 if to_row > from_row else -1)
        col_step = 0 if from_col == to_col else (1 if to_col > from_col else -1)
        
        current_row = from_row + row_step
        current_col = from_col + col_step
        
        while current_row != to_row or current_col != to_col:
            if self.board[current_row][current_col] is not None:
                return False
            current_row += row_step
            current_col += col_step
        
        return True
    
    def would_be_in_check(self, from_row, from_col, to_row, to_col, color):
        # Make temporary move
        temp_board = copy.deepcopy(self.board)
        temp_board[to_row][to_col] = temp_board[from_row][from_col]
        temp_board[from_row][from_col] = None
        
        # Find king position
        king_pos = None
        for row in range(8):
            for col in range(8):
                piece = temp_board[row][col]
                if piece and piece["type"] == "king" and piece["color"] == color:
                    king_pos = (row, col)
                    break
            if king_pos:
                break
        
        # Check if any opponent piece can attack the king
        opponent_color = "black" if color == "white" else "white"
        for row in range(8):
            for col in range(8):
                piece = temp_board[row][col]
                if piece and piece["color"] == opponent_color:
                    if self.can_attack(row, col, king_pos[0], king_pos[1], temp_board):
                        return True
        
        return False
    
    def can_attack(self, from_row, from_col, to_row, to_col, board):
        piece = board[from_row][from_col]
        
        if piece["type"] == "pawn":
            direction = -1 if piece["color"] == "white" else 1
            return abs(to_col - from_col) == 1 and to_row == from_row + direction
        elif piece["type"] == "knight":
            row_diff = abs(to_row - from_row)
            col_diff = abs(to_col - from_col)
            return (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)
        elif piece["type"] == "bishop":
            if abs(to_row - from_row) != abs(to_col - from_col):
                return False
            return self.is_path_clear(from_row, from_col, to_row, to_col)
        elif piece["type"] == "rook":
            if from_row != to_row and from_col != to_col:
                return False
            return self.is_path_clear(from_row, from_col, to_row, to_col)
        elif piece["type"] == "queen":
            if from_row != to_row and from_col != to_col and abs(to_row - from_row) != abs(to_col - from_col):
                return False
            return self.is_path_clear(from_row, from_col, to_row, to_col)
        elif piece["type"] == "king":
            return abs(to_row - from_row) <= 1 and abs(to_col - from_col) <= 1
        
        return False
    
    def is_in_check(self, color):
        # Find king
        king_pos = None
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece["type"] == "king" and piece["color"] == color:
                    king_pos = (row, col)
                    break
            if king_pos:
                break
        
        # Check if any opponent piece attacks the king
        opponent_color = "black" if color == "white" else "white"
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece["color"] == opponent_color:
                    if self.can_attack(row, col, king_pos[0], king_pos[1], self.board):
                        return True
        
        return False
    
    def is_checkmate(self, color):
        if not self.is_in_check(color):
            return False
        
        # Check if any move can get out of check
        for from_row in range(8):
            for from_col in range(8):
                piece = self.board[from_row][from_col]
                if piece and piece["color"] == color:
                    for to_row in range(8):
                        for to_col in range(8):
                            if self.is_valid_move(from_row, from_col, to_row, to_col):
                                return False
        
        return True
    
    def is_stalemate(self, color):
        if self.is_in_check(color):
            return False
        
        # Check if player has any valid moves
        for from_row in range(8):
            for from_col in range(8):
                piece = self.board[from_row][from_col]
                if piece and piece["color"] == color:
                    for to_row in range(8):
                        for to_col in range(8):
                            if self.is_valid_move(from_row, from_col, to_row, to_col):
                                return False
        
        return True
    
    def reset_game(self):
        self.board = self.create_initial_board()
        self.current_player = "white"
        self.selected_piece = None
        self.selected_pos = None
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_rook_a_moved = False
        self.white_rook_h_moved = False
        self.black_rook_a_moved = False
        self.black_rook_h_moved = False
        self.en_passant_target = None
        self.turn_label.config(text="White's Turn")
        self.draw_board()

if __name__ == "__main__":
    root = tk.Tk()
    game = ChessGame(root)
    root.mainloop()