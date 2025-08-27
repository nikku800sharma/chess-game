# chess_console.py
# Simple console chess: legal piece moves, captures, check-prevention, auto-queen promotion.
# Missing (for now): castling, en passant, checkmate/stalemate detection.

from copy import deepcopy

FILES = "abcdefgh"
RANKS = "12345678"

def start_board():
    # 8x8 board, board[r][c], r=0 top (black side), r=7 bottom (white side)
    b = [["."]*8 for _ in range(8)]
    # black
    b[0] = list("rnbqkbnr")
    b[1] = list("pppppppp")
    # white
    b[6] = list("PPPPPPPP")
    b[7] = list("RNBQKBNR")
    return b

def print_board(b):
    print("\n    a b c d e f g h")
    print("   -----------------")
    for r in range(8):
        row = f"{8-r} | "
        row += " ".join(b[r][c] for c in range(8))
        print(row + f" | {8-r}")
    print("   -----------------")
    print("    a b c d e f g h\n")

def in_bounds(r, c):
    return 0 <= r < 8 and 0 <= c < 8

def parse_move(s):
    s = s.strip().lower().replace(" ", "")
    if len(s) != 4:
        return None
    f1, r1, f2, r2 = s[0], s[1], s[2], s[3]
    if f1 not in FILES or f2 not in FILES or r1 not in RANKS or r2 not in RANKS:
        return None
    c1 = FILES.index(f1); r1 = 8 - int(r1)
    c2 = FILES.index(f2); r2 = 8 - int(r2)
    return (r1, c1, r2, c2)

def is_white(p): return p.isupper()
def is_black(p): return p.islower()

def path_clear(b, r1, c1, r2, c2):
    dr = (r2 - r1); dc = (c2 - c1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)
    step_c = 0 if dc == 0 else (1 if dc > 0 else -1)
    r, c = r1 + step_r, c1 + step_c
    while (r, c) != (r2, c2):
        if b[r][c] != ".": return False
        r += step_r; c += step_c
    return True

def pawn_moves_legal(b, r1, c1, r2, c2, white_turn):
    p = b[r1][c1]
    dir = -1 if white_turn else 1  # white moves up (towards r decreasing)
    start_rank = 6 if white_turn else 1
    # simple forward
    if c1 == c2 and r2 == r1 + dir and b[r2][c2] == ".":
        return True
    # two-step from start if clear
    if c1 == c2 and r1 == start_rank and r2 == r1 + 2*dir and b[r1+dir][c1] == "." and b[r2][c2] == ".":
        return True
    # capture diagonally
    if abs(c2 - c1) == 1 and r2 == r1 + dir and b[r2][c2] != ".":
        if white_turn and is_black(b[r2][c2]): return True
        if not white_turn and is_white(b[r2][c2]): return True
    return False

def knight_legal(r1,c1,r2,c2):
    return (abs(r2-r1), abs(c2-c1)) in [(1,2),(2,1)]

def bishop_legal(b,r1,c1,r2,c2):
    return abs(r2-r1) == abs(c2-c1) and path_clear(b,r1,c1,r2,c2)

def rook_legal(b,r1,c1,r2,c2):
    return (r1==r2 or c1==c2) and path_clear(b,r1,c1,r2,c2)

def queen_legal(b,r1,c1,r2,c2):
    diag = abs(r2-r1) == abs(c2-c1)
    ortho = (r1==r2 or c1==c2)
    if diag or ortho:
        return path_clear(b,r1,c1,r2,c2)
    return False

def king_legal(r1,c1,r2,c2):
    return max(abs(r2-r1), abs(c2-c1)) == 1

def square_attacked_by(b, r, c, by_white):
    # generate pseudo-attacks for side by_white
    for rr in range(8):
        for cc in range(8):
            p = b[rr][cc]
            if p == ".": continue
            if by_white and not is_white(p): continue
            if not by_white and not is_black(p): continue
            if (rr,cc) == (r,c): continue
            if can_piece_attack(b, rr, cc, r, c, by_white):
                return True
    return False

def can_piece_attack(b, r1, c1, r2, c2, white_piece):
    p = b[r1][c1]
    target = b[r2][c2]
    # Temporarily treat target as opposite or empty; attack patterns:
    if p.upper() == "P":
        dir = -1 if white_piece else 1
        return (r2 == r1 + dir) and (abs(c2 - c1) == 1)
    if p.upper() == "N":
        return knight_legal(r1,c1,r2,c2)
    if p.upper() == "B":
        return bishop_legal(b,r1,c1,r2,c2)
    if p.upper() == "R":
        return rook_legal(b,r1,c1,r2,c2)
    if p.upper() == "Q":
        return queen_legal(b,r1,c1,r2,c2)
    if p.upper() == "K":
        return king_legal(r1,c1,r2,c2)
    return False

def find_king(b, white):
    target = "K" if white else "k"
    for r in range(8):
        for c in range(8):
            if b[r][c] == target:
                return (r,c)
    return None

def in_check(b, white_turn):
    kr, kc = find_king(b, white_turn)
    return square_attacked_by(b, kr, kc, by_white=not white_turn)

def legal_move(b, r1, c1, r2, c2, white_turn):
    if not in_bounds(r1,c1) or not in_bounds(r2,c2): return False, "Out of bounds"
    piece = b[r1][c1]
    if piece == ".": return False, "No piece at source"
    if white_turn and not is_white(piece): return False, "It's White's turn"
    if not white_turn and not is_black(piece): return False, "It's Black's turn"
    if (r1,c1) == (r2,c2): return False, "Same square"
    target = b[r2][c2]
    if target != ".":
        if is_white(piece) and is_white(target): return False, "Can't capture own piece"
        if is_black(piece) and is_black(target): return False, "Can't capture own piece"
    P = piece.upper()
    ok = False
    if P == "P": ok = pawn_moves_legal(b, r1, c1, r2, c2, white_turn)
    elif P == "N": ok = knight_legal(r1,c1,r2,c2)
    elif P == "B": ok = bishop_legal(b,r1,c1,r2,c2)
    elif P == "R": ok = rook_legal(b,r1,c1,r2,c2)
    elif P == "Q": ok = queen_legal(b,r1,c1,r2,c2)
    elif P == "K": ok = king_legal(r1,c1,r2,c2)
    if not ok: return False, f"Illegal {P} move"

    # make move on copy, ensure own king not in check
    nb = deepcopy(b)
    nb[r2][c2] = nb[r1][c1]
    nb[r1][c1] = "."
    # auto-queen promotion
    if nb[r2][c2] == "P" and r2 == 0: nb[r2][c2] = "Q"
    if nb[r2][c2] == "p" and r2 == 7: nb[r2][c2] = "q"
    if in_check(nb, white_turn):
        return False, "Move leaves king in check"
    return True, nb

def any_legal_move_exists(b, white_turn):
    # quick utility (for future use: checkmate/stalemate)
    for r1 in range(8):
        for c1 in range(8):
            p = b[r1][c1]
            if p == ".": continue
            if white_turn and not is_white(p): continue
            if not white_turn and not is_black(p): continue
            for r2 in range(8):
                for c2 in range(8):
                    ok, res = legal_move(b, r1, c1, r2, c2, white_turn)
                    if ok: return True
    return False

def main():
    board = start_board()
    white_turn = True
    print("Simple Chess (console). Moves like e2e4, g1f3. Type 'help' or 'quit'.")
    print_board(board)
    while True:
        side = "White" if white_turn else "Black"
        move = input(f"{side} to move > ").strip().lower()
        if move in ("q","quit","exit"): print("Goodbye!"); break
        if move in ("h","help"):
            print("Enter moves as e2e4 (from-to). No castling/en passant yet. Promotion auto-Queens.\n")
            continue
        parsed = parse_move(move)
        if not parsed:
            print("Invalid format. Try like e2e4."); continue
        r1,c1,r2,c2 = parsed
        ok, res = legal_move(board, r1,c1,r2,c2, white_turn)
        if not ok:
            print("Illegal:", res); continue
        board = res
        # announce check if opponent in check
        if in_check(board, not white_turn):
            print(f"{'Black' if white_turn else 'White'} is in CHECK!")
        print_board(board)
        white_turn = not white_turn

if __name__ == "__main__":
    main()
