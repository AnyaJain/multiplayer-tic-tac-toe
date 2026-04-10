import numpy as np

def create_board():
    return np.zeros((3, 3), dtype=int)

def place_marker(board, row, col, player):
    if board[row, col] == 0:
        board[row, col] = player
        return True
    return False

def check_win(board, player):
    # Check rows and columns 
    # checks if all on the axis are same 
    # rets what they are equal to
    if any(np.all(board == player, axis=0)) or any(np.all(board == player, axis=1)):
        return True
    # Check diagonals
    if np.all(np.diag(board) == player) or np.all(np.diag(np.fliplr(board)) == player):
        return True
    return False

def play_game():
    board = create_board()
    current_player = 1
    mapping = {0: " ", 1: "X", 2: "O"}
    
    print("Tic Tac Toe (NumPy Edition)")
    
    for _ in range(9):
        print("\n", np.vectorize(mapping.get)(board))
        # we convert out 0,1,2 into " ", "X", "0" for visualisation sake
        # seperated by \n
        try:
            row, col = map(int, input(f"Player {mapping[current_player]}, enter row and col (0-2): ").split())
            # not strict (don't get error) is why you use map
            if not place_marker(board, row, col, current_player):
                print("Cell occupied! Try again.")
                continue
        except (ValueError, IndexError):
            print("Invalid input! Use: row col (e.g., 0 2)")
            continue

        if check_win(board, current_player):
            print("\n", np.vectorize(mapping.get)(board))
            # again, board printed to show final state
            print(f"Player {mapping[current_player]} wins!")
            return

        current_player = 2 if current_player == 1 else 1
        # swaps player 1 and 2
    
    print("\n", np.vectorize(mapping.get)(board))
    print("It's a draw!")

if __name__ == "__main__":
    play_game()