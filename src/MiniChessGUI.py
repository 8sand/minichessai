import builtins
import copy
import os
import signal
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from AutoMoveType import AutoMoveType
from MiniChessAI import MiniChessAI
from MiniChessLogic import MiniChessLogic
from MiniChessSkeletonCode import MiniChess
from PlayerColor import PlayerColor
from PlayerConfig import PlayerConfig
from PlayerMode import PlayerMode
from Utilities import to_chess_notation, get_game_over_message, ease_in_out_quad, is_game_over, simulate_move
from ValidMove import *
from GameOverException import GameOverException
from InMenuException import InMenuException

class MiniChessGUI(MiniChessLogic):
    # --------------------------------------
    # Setup
    # --------------------------------------

    def __init__(self, p1_config: PlayerConfig = None, p2_config: PlayerConfig = None):
        """
        Initializes the game window and board
        """
        super().__init__(p1_config, p2_config)

        self.project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.base_path_images = os.path.join(self.project_root, "images")
        self.base_path_piece_images = os.path.join(self.base_path_images, "pieces")

        self.window = tk.Tk()
        self.window.title("MSN Challenger")
        self.window.iconbitmap(f"{os.path.join(self.base_path_images, 'msn_butterfly.ico')}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.selected_square = None
        self.dragged_piece = None
        self.dragged_piece_image = None

        self.tile_size = 100
        self.piece_size_percent = 0.9
        self.shadow_size_percent = 0.05

        self.piece_size = int(self.tile_size * self.piece_size_percent)
        self.shadow_size = self.tile_size * self.shadow_size_percent
        self.valid_color = "green"
        self.capture_color = "red"
        width = self.tile_size * 5
        height = self.tile_size * 5

        self.board_squares = []
        self.board_squares_display = []
        self.menu_ui = []
        self.logo_image = None
        self.black_dropdown_var  = None
        self.black_dropdown = None
        self.white_dropdown_var = None
        self.white_dropdown = None

        self.dark_square_color = "#B0B0B0"
        self.light_square_color = "#ffffff"
        self.light_shadow_color = "#dbdbdb"
        self.dark_shadow_color = "#979797"

        self.enable_animations = True

        self.is_animating = False
        self.first_run_trough = True
        self.is_in_game = False
        self.has_started = False
        self.ai_white_first_move = None

        self.canvas = tk.Canvas(self.window, width=width, height=height)
        self.canvas.pack()

        self.piece_images = self.load_piece_images()
        self.create_board()
        self.show_menu()
        self.init_button_style()

    def add_listeners(self):
        """
        Adds event listeners for user interaction
        """
        self.canvas.bind("<Button-1>", self.on_piece_press)
        self.canvas.bind("<B1-Motion>", self.on_piece_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_piece_release)

        self.window.bind("[", lambda event: self.trigger_auto_move(AutoMoveType.FIRST_AVAILABLE))
        self.window.bind("]", lambda event: self.trigger_auto_move(AutoMoveType.RANDOM_AVAILABLE))
        self.window.bind("\\", lambda event: self.trigger_auto_move(AutoMoveType.MINIMAX))
        self.window.bind("\\", lambda event: self.trigger_auto_move(AutoMoveType.MINIMAX))

    def remove_listeners(self):
        """
        Removes event listeners for user interaction
        """
        self.canvas.unbind("<Button-1>")
        self.canvas.unbind("<B1-Motion>")
        self.canvas.unbind("<ButtonRelease-1>")

        self.window.unbind("[")
        self.window.unbind("]")

    def load_piece_images(self):
        """
        Load and resize the chess piece images

        :return: A dictionary mapping piece notation (e.g. wK) to images that work with Tkinter
        """
        # Map chess piece notation to image file names
        pieces = {
            "wp": "white_pawn.png", "wN": "white_knight.png", "wB": "white_bishop.png",
            "wR": "white_rook.png", "wQ": "white_queen.png", "wK": "white_king.png",
            "bp": "black_pawn.png", "bN": "black_knight.png", "bB": "black_bishop.png",
            "bR": "black_rook.png", "bQ": "black_queen.png", "bK": "black_king.png"
        }
        images = {}

        for piece, filename in pieces.items():
            filepath = os.path.join(self.base_path_piece_images, filename)
            try:
                img = Image.open(filepath).resize((self.piece_size, self.piece_size), Image.Resampling.LANCZOS)
                images[piece] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error loading image for {piece}: {e}")
        return images

    def create_board(self):
        """
        Create the board graphics
        """

        self.notation_labels = []

        for row in range(5):
            row_squares = []
            row_squares_display = []
            for col in range(5):
                x1, y1 = col * self.tile_size, row * self.tile_size
                x2, y2 = x1 + self.tile_size, y1 + self.tile_size

                # Draw the main square
                is_light_square = (row + col) % 2 == 0
                square_color = self.light_square_color if is_light_square else self.dark_square_color
                square = self.canvas.create_rectangle(x1, y1, x2, y2, fill=square_color, outline="")
                row_squares.append(square)

                # Draw the shadows
                shadow_color = self.light_shadow_color if is_light_square else self.dark_shadow_color
                self.create_square_shadow(shadow_color, x1, x2, y1, y2)

                # Draw the black outline
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="black", width=1)

                # Create hidden square to display valid moves
                square_display = self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.valid_color, stipple="gray75")
                row_squares_display.append(square_display)
                self.canvas.itemconfig(square_display, state="hidden")

                # Add chess notation inside the board
                notation_x = x1 + 5
                notation_y = y2 - 5
                file = chr(ord('A') + col)
                rank = str(5 - row)

                # Change text color based on square color
                text_color = self.dark_shadow_color if is_light_square else self.light_shadow_color
                notation_label = self.canvas.create_text(
                    notation_x, notation_y, text=f"{file}{rank}", anchor=tk.SW,
                    font=("Arial", 12, "bold"), fill=text_color, tags="notation"
                )
                self.notation_labels.append(notation_label)

            self.board_squares.append(row_squares)
            self.board_squares_display.append(row_squares_display)

        self.update_piece_images()

    # --------------------------------------
    # Input Handling
    # --------------------------------------

    def on_piece_press(self, event):
        """
        Handles the event when a chess piece is clicked. Gets the piece that was clicked and makes sure it's actually the player's turn before attempting to move it.
        Creates a draggable image for the piece and hides the original.
        Highlights the valid moves for this piece.

        :param event: x, y coordinates of the mouse click
        """
        board = get_board(self.current_game_state)
        current_turn = get_turn(self.current_game_state).value[0]

        col, row = event.x // self.tile_size, event.y // self.tile_size
        piece = get_piece_at(board, row, col)
        if piece != ".":
            if piece[0] != current_turn:
                return

            self.selected_square = (row, col)
            self.dragged_piece = piece
            self.dragged_piece_image = self.canvas.create_image(event.x, event.y, image=self.piece_images[piece], anchor=tk.CENTER, tags="dragging")

            tag = f"piece_{piece}_{row}_{col}"
            self.canvas.itemconfig(tag, state="hidden")

            piece_color = piece[0]
            piece_type = determine_piece_type(piece)
            valid_moves = get_valid_moves_for_piece(board, piece_color, row, col, piece_type)

            self.show_valid_moves(piece_color, valid_moves)

    def on_piece_drag(self, event):
        """
        Handles the dragging of the piece

        :param event: x, y coordinates of the current mouse position
        """
        if self.dragged_piece_image:
            self.canvas.coords(self.dragged_piece_image, event.x, event.y)

    def on_piece_release(self, event):
        """
        Handles the event when a dragged piece is released. Determines the new board position of the dragged piece.
        Prints the move to chess notation in the console. Checks if the move is valid before updating the board.
        If invalid, un-hides the original piece. Valid move highlights are cleared.

        :param event: x, y coordinates of the mouse release
        """
        if not self.dragged_piece or not self.selected_square:
            return

        new_col, new_row = event.x // self.tile_size, event.y // self.tile_size
        move = (self.selected_square, (new_row, new_col))

        if is_valid_move(self.current_game_state, move):
            try:
                self.make_move(self.current_game_state, move)
            except InMenuException:
                return
        else:
            print("Invalid move. Try again.")

            tag = f"piece_{self.dragged_piece}_{self.selected_square[0]}_{self.selected_square[1]}"
            self.canvas.itemconfig(tag, state="normal")

        self.force_delete_dragged_piece()
        self.update_piece_images()
        self.selected_square = None
        self.dragged_piece = None
        self.clear_valid_moves_display()

    def force_delete_dragged_piece(self):
        """
        Forces the deletion of the dragged piece
        """

        if self.dragged_piece_image:
            self.canvas.delete(self.dragged_piece_image)
            self.dragged_piece_image = None

    def handle_game_over(self, is_gui=True):
        """
        Handles the game over. Resets the board. Displays the game over message

        :param is_gui: Necessary param for overriding base method
        """

        self.remove_listeners()

        self.display_board(self.current_game_state)
        self.clear_valid_moves_display()
        self.force_delete_dragged_piece()

        self.is_in_game = False

        super().handle_game_over(is_gui)

        title, message = get_game_over_message(self.current_game_state)
        self.window.after(100, self.show_game_over_popup, title, message)

    def display_final_state(self, player_config, move):
		# Only needed for CLI version, so override and don't do anything
        pass

    # --------------------------------------
    # Game Loop
    # --------------------------------------

    def make_move(self, game_state, move):
        """
        Make a move on the board. If the next player is AI, trigger its move.
        """

        self.simulate_cli_move_input(move)

        if is_game_over(game_state):
            return None

        try:
            updated_game_state = super().make_move(game_state, move)

            if is_game_over(game_state):
                self.handle_game_over()
                return None

            # Determine AI move type
            next_turn = get_turn(self.current_game_state).value[0]

            if next_turn == "w" and self._p1_config.mode == PlayerMode.AI:
                move_type = AutoMoveType.ALPHA_BETA if self._p1_config.alpha_beta_enabled else AutoMoveType.MINIMAX
                self.trigger_auto_move(move_type)

            elif next_turn == "b" and self._p2_config.mode == PlayerMode.AI:
                move_type = AutoMoveType.ALPHA_BETA if self._p2_config.alpha_beta_enabled else AutoMoveType.MINIMAX
                self.trigger_auto_move(move_type)

            else:
                self.display_board(self.current_game_state, update_gui=False)
                self.show_cli_move_prompt(self.current_game_state)

            return updated_game_state

        except GameOverException:
            self.handle_game_over()
            return None

    def play(self):
        """
        Starts a background thread for the CLI and runs the GUI in the main thread
        """

        self.add_listeners()

        threading.Thread(target=self.run_cli_game_via_gui, daemon=True).start()
        self.run_gui()

    def run_cli_game_via_gui(self):
        """
        Run the CLI version while in GUI mode
        """

        # Wait until menu is closed
        while not self.is_in_game:
            time.sleep(0.1)

        try:
            if self.first_run_trough:
                self.first_run_trough = False
                super().play()
            else:
                self.reset_game_state()
        except InMenuException:
            pass

    def run_gui(self):
        """
        Calls the window's main loop function
        """

        self.window.mainloop()

    def show_game_over_popup(self, title, message):
        """
        Show's the game over popup

        :param title: The popup's title
        :param message: The popup's message
        """

        messagebox.showinfo(title, f"{message}")
        self.show_menu()

    def show_menu(self):
        """
        Show the menu
        """

        self.is_in_game = False
        self.clear_board()
        self.create_menu()

        # Hide notation labels
        for label in self.notation_labels:
            self.canvas.itemconfig(label, state="hidden")

    def start_game(self):
        """
        Starts the game. Prevents fake cli prompt from showing up on the first run through
        """

        if self.has_started:
            print("Restarting Mini Chess!")

        self.is_in_game = True

        # Get player 1 (White) settings
        player_mode_1 = PlayerMode.HUMAN if self.white_dropdown_var.get() == "Human" else PlayerMode.AI
        heuristic_p1 = self.white_heuristic_var.get()
        alpha_beta_p1 = self.white_alpha_beta_var.get() == "On"

        # Get player 2 (Black) settings
        player_mode_2 = PlayerMode.HUMAN if self.black_dropdown_var.get() == "Human" else PlayerMode.AI
        heuristic_p2 = self.black_heuristic_var.get()
        alpha_beta_p2 = self.black_alpha_beta_var.get() == "On"

        self._p1_config = PlayerConfig(PlayerColor.WHITE, player_mode_1, heuristic_p1, alpha_beta_p1)
        self._p2_config = PlayerConfig(PlayerColor.BLACK, player_mode_2, heuristic_p2, alpha_beta_p2)

        self.print_player_settings(self._p1_config, self._p2_config)

        self.ai = MiniChessAI(self._p1_config, self._p2_config, self.depth_limit, self.max_time)

        self.hide_menu()
        self.reset_game_state()

        # Show notation labels
        for label in self.notation_labels:
            self.canvas.itemconfig(label, state="normal")

        if not self.first_run_trough:
            self.show_cli_move_prompt(self.current_game_state)

    def try_start_as_white_ai(self):
        if self.has_tried_to_start_as_white_ai:
            return
        self.has_tried_to_start_as_white_ai = True

        if self._p1_config.mode != PlayerMode.AI:
            return

        move_type = AutoMoveType.ALPHA_BETA if self._p1_config.alpha_beta_enabled else AutoMoveType.MINIMAX
        self.ai_white_first_move = self.trigger_auto_move(move_type)

        if self.ai_white_first_move:
            # Delay so that we can wait for the tags to be created
            self.window.after(100, self.hide_ai_first_move_piece)

    def hide_ai_first_move_piece(self):
        """
        Hides the AI's first moved piece after a short delay.
        """
        if not self.ai_white_first_move:
            return

        start_row, start_col = self.ai_white_first_move[0]
        piece = get_piece_at(get_board(self.current_game_state), start_row, start_col)

        tag = f"piece_{piece}_{start_row}_{start_col}"

        if self.canvas.find_withtag(tag):
            self.canvas.itemconfig(tag, state="hidden")
            self.canvas.update_idletasks()

    def reset_game_state(self):
        """
        Resets game state variables
        """

        super().reset_game_state()

        self.is_animating = False

        self.delete_piece_images()
        self.clear_valid_moves_display()

        self.selected_square = None
        self.dragged_piece = None
        self.add_listeners()

        if not self.first_run_trough:
            self.display_board(self.current_game_state)

    # --------------------------------------
    # Board Rendering
    # --------------------------------------

    def update_piece_images(self, game_state=None):
        """
        Updates the chess pieces.
        Deletes the current images, gets the current board and redraws the pieces in their updated positions.
        """

        if not game_state:
            game_state = self.current_game_state

        self.delete_piece_images()
        board = get_board(game_state)

        offset = (self.tile_size - self.piece_size) / 2

        for row in range(5):
            for col in range(5):
                piece = get_piece_at(board, row, col)
                if piece != ".":
                    x, y = col * self.tile_size + offset, row * self.tile_size + offset
                    tag = f"piece_{piece}_{row}_{col}"
                    self.canvas.create_image(x, y, anchor=tk.NW, image=self.piece_images.get(piece, ""), tags=tag)

    def display_board(self, game_state, update_gui=True):
        """
        Displays the board and udpates the piece images
        """

        # We only print out white AI's first move.
        # This is a little hack to get around not having to touch the skeleton code but still have the GUI version's CLI display correctly.
        if self.ai_white_first_move:
            self.simulate_cli_move_input(self.ai_white_first_move)
            self.ai_white_first_move = None
            # display_board called from skeleton code for white AI's first move. Make sure we don't update the gui so that the first piece's original piece remains hidden while animating.
            update_gui = False


        super().display_board(game_state)

        if update_gui:
            self.update_piece_images()

    def clear_board(self):
        """
        Clears the board so that there are no pieces at all
        """

        for row in range(5):
            for col in range(5):
                self.current_game_state["board"][row][col] = "."

        self.update_piece_images()

    def delete_piece_images(self):
        """
        Delete all the piece images
        """

        for item in self.canvas.find_all():
            tags = self.canvas.gettags(item)
            for tag in tags:
                if tag.startswith("piece_"):
                    self.canvas.delete(item)

    def show_valid_moves(self, piece_color, valid_moves):
        """
        Render a display the valid moves on the board (green for empty square, red for square with capturable piece)

        :param piece_color: The piece's colour
        :param valid_moves: List of valid moves
        """
        board = get_board(self.current_game_state)

        for valid_move in valid_moves:
            end_row, end_col = valid_move[1]

            square = self.board_squares_display[end_row][end_col]
            square_color = self.valid_color
            other_piece = get_piece_at(board, end_row, end_col)
            other_piece_color = other_piece[0]

            if other_piece != "." and piece_color != other_piece_color:
                square_color = self.capture_color

            self.canvas.itemconfig(square, state="normal", fill=square_color)

    def clear_valid_moves_display(self):
        """
        Clear the rendered display for valid moves
        """

        for row in self.board_squares_display:
            for square in row:
                self.canvas.itemconfig(square, state="hidden", fill=self.valid_color)

    def create_square_shadow(self, shadow_color, x1, x2, y1, y2):
        """
        Creates a slight for a square on the board to make it look 3D
        """

        # Bottom shadow in the shape of a trapezoid
        self.canvas.create_polygon(
            x1, y2,
            x1 + self.shadow_size, y2 - self.shadow_size,
            x2 - self.shadow_size, y2 - self.shadow_size,
            x2, y2,
            fill=shadow_color
        )
        # Right shadow in the shape of a trapezoid
        self.canvas.create_polygon(
            x2, y1,
            x2 - self.shadow_size, y1 + self.shadow_size,
            x2 - self.shadow_size, y2 - self.shadow_size,
            x2, y2,
            fill=shadow_color
        )

    # --------------------------------------
    # Animation
    # --------------------------------------

    def trigger_auto_move(self, movement_type=None):
        """
        Trigger auto movement for AI
        """

        # Prevent move spam during animation
        if hasattr(self, "is_animating") and self.is_animating:
            return

        current_turn = get_turn(self.current_game_state).value[0]
        move = None

        if self.turn == PlayerColor.WHITE:
            isAlphaBeta = self._p1_config.alpha_beta_enabled
        else:
            isAlphaBeta = self._p2_config.alpha_beta_enabled

        if current_turn == "w" and self._p1_config.mode == PlayerMode.AI:
            move = self.ai.get_best_move(self.current_game_state, self.turn.value, self.num_turns, isAlphaBeta)
        elif current_turn == "b" and self._p2_config.mode == PlayerMode.AI:
            move = self.ai.get_best_move(self.current_game_state, self.turn.value, self.num_turns, isAlphaBeta)

        if move:
            if self.enable_animations:
                self.make_move_with_animation(move)
            else:
                self.finalize_move(move, None)
            return move
        else:
            print("No valid move available.")
            return None

    def make_move_with_animation(self, move):
        """
        Animate a piece moving from start to end
        """

        # Prevents spamming moves
        self.is_animating = True

        start_row, start_col = move[0]
        end_row, end_col = move[1]

        start_x = start_col * self.tile_size + self.tile_size // 2
        start_y = start_row * self.tile_size + self.tile_size // 2
        end_x = end_col * self.tile_size + self.tile_size // 2
        end_y = end_row * self.tile_size + self.tile_size // 2

        moving_piece = get_piece_at(get_board(self.current_game_state), start_row, start_col)

        if moving_piece == ".":
            return

        # Create animated piece
        piece_image = self.canvas.create_image(start_x, start_y, image=self.piece_images.get(moving_piece), anchor=tk.CENTER)



        # Hide original piece
        tag = f"piece_{moving_piece}_{start_row}_{start_col}"
        self.window.after(100, self.hide_piece_at_tag, tag)


        self.animate_piece_movement(piece_image, start_x, start_y, end_x, end_y,
                                    callback=lambda: self.finalize_move(move, piece_image))

    def animate_piece_movement(self, piece_image, start_x, start_y, end_x, end_y, steps=20, step=0, callback=None):
        """
        Smoothly animate the piece image from start to end
        """

        if step >= steps:
            self.canvas.coords(piece_image, end_x, end_y)
            if callback:
                self.window.after(50, callback)
            return

        # Ease-in-out movement
        t = step / steps
        ease_t = ease_in_out_quad(t)
        new_x = start_x + (end_x - start_x) * ease_t
        new_y = start_y + (end_y - start_y) * ease_t

        self.canvas.coords(piece_image, new_x, new_y)
        self.window.after(20, self.animate_piece_movement, piece_image, start_x, start_y, end_x, end_y, steps, step + 1, callback)

    def hide_piece_at_tag(self, tag):
        self.canvas.itemconfig(tag, state="hidden")

    def finalize_move(self, move, animated_piece):
        """
        Once the piece animation is complete, delete the animated piece.
        Perform the actual move on the board and handle a possible game over
        """

        if animated_piece:
            self.canvas.delete(animated_piece)

        try:
            super().make_move(self.current_game_state, move)

            self.display_board(self.current_game_state, update_gui=False)

            self.show_cli_move_prompt(self.current_game_state)

            self.update_piece_images()

            self.is_animating = False
        except GameOverException:
            self.handle_game_over()

    # --------------------------------------
    # Menu
    # --------------------------------------

    def init_button_style(self):
        """
        Initialize the button style
        """

        style = ttk.Style()
        style.configure(
            "Menu.TButton",
            font=("Arial", 20, "bold"),
            background=self.dark_shadow_color,
            foreground="#555555",
            padding=5,
            borderwidth=3,
            outline="black"
        )

        style.map(
            "Menu.TButton",
            background=[
                ("active", self.dark_shadow_color),
                ("pressed", self.dark_shadow_color),
                ("!active", self.dark_shadow_color)
            ],
            foreground=[
                ("active", "#555555"),
                ("pressed", "#555555"),
                ("!active", "#555555")
            ]
        )

    def load_logo(self, size=(273, 169)):
        """
        Loads the MSN Challenger logo in the menu
        """

        filepath = os.path.join(self.base_path_images, "msn_challenger_logo.png")
        try:
            img = Image.open(filepath).convert("RGBA")
            img = img.resize(size, Image.Resampling.LANCZOS)
            self.logo_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("Error loading logo:", e)
            self.logo_image = None

    def create_menu(self):
        """
        Create the main menu inside a Frame, placed exactly where the rectangle was.
        """
        menu_width = 3 * self.tile_size  # Match the rectangle's width
        menu_height = 2 * self.tile_size  # Match the rectangle's height
        menu_x = 1 * self.tile_size  # X position (menu_start_col * tile_size)
        menu_y = 2 * self.tile_size  # Y position (menu_start_row * tile_size)

        self.menu_frame = tk.Frame(
            self.window,
            bg=self.dark_shadow_color,
            width=menu_width,
            height=menu_height
        )
        self.menu_frame.place(x=menu_x, y=menu_y)

        # Prevents expansion beyond the specified width
        self.menu_frame.grid_propagate(False)  # Disable auto-resizing based on content
        self.menu_frame.pack_propagate(False)  # Prevents widgets from changing frame size

        # Add the logo
        self.load_logo()
        if self.logo_image:
            self.canvas.create_image(250, 104, image=self.logo_image, anchor=tk.CENTER, tags="menu")

        self.add_player_selection_menu(self.menu_frame)  # Add dropdowns
        self.add_menu_start_button()  # Add start button

    def hide_menu(self):
        """
        Hides the menu
        """
        self.canvas.delete("menu")
        self.menu_frame.place_forget()

        if hasattr(self, "start_button"):
            self.start_button.place_forget()

    def add_player_selection_menu(self, menu_frame):
        """
        Player selection portion of the menu containing Human/AI dropdowns.
        """
        self.add_menu_dropdowns(menu_frame)  # Dropdowns will be inside the menu frame

    def add_menu_start_button(self):
        """
        Creates the menu start button and stores it for later hiding.
        """
        button_width = self.tile_size * 2
        button_height = self.tile_size // 2
        button_x = self.tile_size * 1.5
        button_y = self.tile_size * 3.25

        self.start_button = ttk.Button(
            self.window,
            text="Start game",
            style="Menu.TButton",
            command=self.start_game,
        )
        self.start_button.place(x=button_x, y=button_y, width=button_width, height=button_height)
        self.menu_ui.append(self.start_button)  # Store for later reference

    def add_menu_dropdowns(self, menu_frame):
        """
        Creates the dropdowns for player selection (Human/AI).
        If AI is selected, also shows options for heuristic and Alpha-Beta pruning.
        """

        dropdown_frame = tk.Frame(menu_frame, bg=self.dark_shadow_color)
        dropdown_frame.pack(pady=10)

        # Configure fixed columns so the layout does not shift
        dropdown_frame.grid_columnconfigure(0, minsize=80)  # Alpha-Beta column
        dropdown_frame.grid_columnconfigure(1, minsize=80)  # Heuristic column
        dropdown_frame.grid_columnconfigure(2, minsize=120)  # AI/Human dropdown (fixed position)


        # White player selection
        self.white_alpha_beta_var = tk.StringVar(value="Off")
        self.white_alpha_beta_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.white_alpha_beta_var,
                                                      state="readonly", width=5)
        self.white_alpha_beta_dropdown["values"] = ("On", "Off")
        self.white_alpha_beta_dropdown.grid(row=1, column=0, padx=10, pady=5)

        self.white_heuristic_var = tk.StringVar(value="e0")
        self.white_heuristic_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.white_heuristic_var,
                                                     state="readonly", width=5)
        self.white_heuristic_dropdown["values"] = ("e0", "e1", "e2")
        self.white_heuristic_dropdown.grid(row=1, column=1, padx=10, pady=5)

        self.white_dropdown_var = tk.StringVar(value="Human")
        self.white_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.white_dropdown_var, state="readonly",
                                           width=12)
        self.white_dropdown["values"] = ("Human", "AI")
        self.white_dropdown.grid(row=1, column=2, padx=10, pady=5)
        self.white_dropdown.bind("<<ComboboxSelected>>", lambda event: self.toggle_ai_options(
            self.white_dropdown_var, self.white_heuristic_dropdown, self.white_alpha_beta_dropdown
        ))

        # Black player selection
        self.black_alpha_beta_var = tk.StringVar(value="Off")
        self.black_alpha_beta_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.black_alpha_beta_var,
                                                      state="readonly", width=5)
        self.black_alpha_beta_dropdown["values"] = ("On", "Off")
        self.black_alpha_beta_dropdown.grid(row=2, column=0, padx=10, pady=5)

        self.black_heuristic_var = tk.StringVar(value="e0")
        self.black_heuristic_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.black_heuristic_var,
                                                     state="readonly", width=5)
        self.black_heuristic_dropdown["values"] = ("e0", "e1", "e2")
        self.black_heuristic_dropdown.grid(row=2, column=1, padx=10, pady=5)

        self.black_dropdown_var = tk.StringVar(value="Human")
        self.black_dropdown = ttk.Combobox(dropdown_frame, textvariable=self.black_dropdown_var, state="readonly",
                                           width=12)
        self.black_dropdown["values"] = ("Human", "AI")
        self.black_dropdown.grid(row=2, column=2, padx=10, pady=5)
        self.black_dropdown.bind("<<ComboboxSelected>>", lambda event: self.toggle_ai_options(
            self.black_dropdown_var, self.black_heuristic_dropdown, self.black_alpha_beta_dropdown
        ))

        # Hide AI options initially
        self.toggle_ai_options(self.white_dropdown_var, self.white_heuristic_dropdown, self.white_alpha_beta_dropdown)
        self.toggle_ai_options(self.black_dropdown_var, self.black_heuristic_dropdown, self.black_alpha_beta_dropdown)

    def toggle_ai_options(self, player_var, heuristic_dropdown, alpha_beta_dropdown):
        """
        Show heuristic & Alpha-Beta options if AI is selected, hide them if Human is selected.

        Ensures that AI/Human dropdowns always remain aligned while hiding/showing AI options.
        """
        # Determine the row, defaulting to row 1 or 2 based on player type
        grid_info = heuristic_dropdown.grid_info()
        row = grid_info["row"] if "row" in grid_info else (1 if player_var == self.white_dropdown_var else 2)

        if player_var.get() == "AI":
            heuristic_dropdown.grid(row=row, column=1, padx=10, pady=5)  # Show heuristic dropdown
            alpha_beta_dropdown.grid(row=row, column=0, padx=10, pady=5)  # Show Alpha-Beta dropdown
        else:
            heuristic_dropdown.grid_remove()  # Hide heuristic dropdown
            alpha_beta_dropdown.grid_remove()  # Hide Alpha-Beta dropdown

    def on_closing(self):
        # Simulates CTRL+C to force stop the input. This prevents errors when the game is closed
        os.kill(os.getpid(), signal.SIGINT)

        self.window.quit()
        self.window.destroy()

def run_game():
    """
    Run the game
    """

    # Use default player modes just to init, they will be chosen via dropdown before the game.
    game = MiniChessGUI(PlayerConfig(), PlayerConfig())
    game.play()

if __name__ == "__main__":
    """
    Main entry point for the GUI version of the game
    """
    run_game()