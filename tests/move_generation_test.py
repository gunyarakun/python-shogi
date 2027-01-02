#
# This file is part of the python-shogi library.
# Copyright (C) 2015- Tasuku SUENAGA <tasuku-s-github@titech.ac>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.


"""
Compares the move generation with a slow but simple reference implementation,
which tries every move by pushing it and checks attacks for each piece type.
"""

import random
import unittest

import shogi

POSITIONS = [
    shogi.STARTING_SFEN,
    # Many drops
    "l6nl/5+P1gk/2np1S3/p1p4Pp/3P2Sp1/1PPb2P1P/P5GS1/R8/LN4bKL w GR5pnsg 1",
    "R8/2K1S1SSk/4B4/9/9/9/9/9/1L1L1L3 b RBGSNLP3g3n17p 1",
    # Check
    "l7l/5bS2/p1np5/6Sk1/4p2B1/PSpPPn1G1/1P1G2g1N/2+l6/L1KN1+r3 b R3Pgs7p 1",
    # Only one or no king
    "4k4/9/9/9/9/9/9/9/9 b 16P 1",
    "9/9/9/4r4/9/4G4/9/4K4/9 b P 1",
    "9/9/9/4r4/9/4G4/9/9/9 b P 1",
]

PIECE_FLAGS = [
    None,
    "pawns",
    "lances",
    "knights",
    "silvers",
    "golds",
    "bishops",
    "rooks",
    "kings",
    "prom_pawns",
    "prom_lances",
    "prom_knights",
    "prom_silvers",
    "prom_bishops",
    "prom_rooks",
]


def reference_attackers(board, color, square):
    return {
        from_square
        for from_square in shogi.SQUARES
        if board.occupied[color] & shogi.BB_SQUARES[from_square]
        and shogi.Board.attacks_from(board.piece_type_at(from_square), from_square, board.occupied, color)
        & shogi.BB_SQUARES[square]
    }


def reference_pseudo_legal_moves(board):
    turn = board.turn
    moves = []
    for piece_type in shogi.PIECE_TYPES:
        for from_square in shogi.SQUARES:
            if board.piece_at(from_square) != shogi.Piece(piece_type, turn):
                continue
            attacks = shogi.Board.attacks_from(piece_type, from_square, board.occupied, turn)
            for to_square in shogi.SQUARES:
                if not attacks & ~board.occupied[turn] & shogi.BB_SQUARES[to_square]:
                    continue
                if shogi.can_move_without_promotion(to_square, piece_type, turn):
                    moves.append(shogi.Move(from_square, to_square))
                if shogi.can_promote(from_square, piece_type, turn) or shogi.can_promote(to_square, piece_type, turn):
                    moves.append(shogi.Move(from_square, to_square, True))
    for to_square in shogi.SQUARES:
        if board.piece_type_at(to_square):
            continue
        for piece_type in range(shogi.PAWN, shogi.KING):
            if (
                board.has_piece_in_hand(piece_type, turn)
                and shogi.can_move_without_promotion(to_square, piece_type, turn)
                and not board.is_double_pawn(to_square, piece_type)
            ):
                moves.append(shogi.Move(None, to_square, False, piece_type))
    return moves


def reference_is_legal(board, move):
    board.push(move)
    king_square = board.king_squares[board.turn ^ 1]
    is_suicide = king_square is not None and bool(reference_attackers(board, board.turn, king_square))
    is_check_by_dropping_pawn = board.was_check_by_dropping_pawn(move)
    board.pop()
    return not is_suicide and not is_check_by_dropping_pawn


def random_board(rng):
    """Scatters pieces, so that there are many checks and pins."""
    board = shogi.Board()
    board.clear()
    squares = rng.sample(shogi.SQUARES, rng.randint(6, 24))
    for color in shogi.COLORS:
        board.set_piece_at(squares.pop(), shogi.Piece(shogi.KING, color))
    sliders = [shogi.LANCE, shogi.BISHOP, shogi.ROOK, shogi.PROM_BISHOP, shogi.PROM_ROOK]
    for square in squares:
        piece_type = rng.choice(sliders if rng.random() < 0.4 else shogi.PIECE_TYPES_WITHOUT_KING)
        color = rng.choice(shogi.COLORS)
        if shogi.can_move_without_promotion(square, piece_type, color):
            board.set_piece_at(square, shogi.Piece(piece_type, color))
    for color in shogi.COLORS:
        for piece_type in rng.sample(range(shogi.PAWN, shogi.KING), 2):
            board.add_piece_into_hand(piece_type, color)
    board.turn = rng.choice(shogi.COLORS)
    return board


class MoveGenerationTestCase(unittest.TestCase):
    def assert_same_as_reference(self, board):
        """Checks the moves including their order, and returns the legal moves."""
        sfen = board.sfen()
        king_squares = board.king_squares[:]

        def run(function, *args):
            # If there are two kings, push() and pop() change which one is tracked.
            board.king_squares = king_squares[:]
            return function(*args)

        pseudo_legal_moves = run(reference_pseudo_legal_moves, board)
        board.king_squares = king_squares[:]
        legal_moves = [move for move in pseudo_legal_moves if reference_is_legal(board, move)]

        self.assertEqual(run(list, board.generate_pseudo_legal_moves()), pseudo_legal_moves, sfen)
        self.assertEqual(run(list, board.generate_legal_moves()), legal_moves, sfen)
        self.assertEqual(run(len, board.pseudo_legal_moves), len(pseudo_legal_moves), sfen)
        self.assertEqual(run(len, board.legal_moves), len(legal_moves), sfen)
        self.assertEqual(board.sfen(), sfen)
        return legal_moves

    def test_positions(self):
        for sfen in POSITIONS:
            for turn in shogi.COLORS:
                board = shogi.Board(sfen)
                board.turn = turn
                self.assert_same_as_reference(board)

    def test_random_games(self):
        rng = random.Random(0)
        for sfen in POSITIONS[:2] * 3:
            board = shogi.Board(sfen)
            for _ in range(60):
                legal_moves = self.assert_same_as_reference(board)
                if not legal_moves:
                    break
                board.push(rng.choice(legal_moves))

    def test_random_positions(self):
        rng = random.Random(0)
        checks = double_checks = pins = 0
        for _ in range(400):
            board = random_board(rng)
            self.assert_same_as_reference(board)
            king_square = board.king_squares[board.turn]
            checkers = reference_attackers(board, board.turn ^ 1, king_square)
            checks += len(checkers) == 1
            double_checks += len(checkers) > 1
            pins += bool(board._pinned_pieces(board.turn, king_square))
        # Make sure that the positions are worth testing.
        self.assertGreater(checks, 20)
        self.assertGreater(double_checks, 20)
        self.assertGreater(pins, 20)

    def test_edited_kings(self):
        # A removed king and two kings
        for piece in (None, shogi.Piece(shogi.KING, shogi.BLACK)):
            board = shogi.Board("4r4/9/9/9/9/4G4/9/4K4/4k4 b P 1")
            if piece:
                board.set_piece_at(shogi.C3, piece)
            else:
                board.remove_piece_at(shogi.H5)
            self.assert_same_as_reference(board)

    def test_checkmate_by_dropping_pawn(self):
        for sfen, usi in (
            ("7nk/9/7G1/9/9/9/9/9/4K4 b P 1", "P*1b"),
            ("4k4/9/9/9/9/9/1g7/9/KN7 w p 1", "P*9h"),
        ):
            board = shogi.Board(sfen)
            move = shogi.Move.from_usi(usi)
            self.assertIn(move, list(board.generate_pseudo_legal_moves()))
            self.assertNotIn(move, self.assert_same_as_reference(board))

    def test_push_and_pop(self):
        def state(board):
            return (
                board.piece_bb[:],
                board.pieces[:],
                board.occupied.by_color[:],
                (board.occupied.bits, board.occupied.l90, board.occupied.r45, board.occupied.l45),
                [dict(hand) for hand in board.pieces_in_hand],
                board.king_squares[:],
                board.turn,
                board.move_number,
                board.zobrist_hash(),
            )

        rng = random.Random(3)
        for sfen in POSITIONS[:2] * 3:
            board = shogi.Board(sfen)
            states = []
            for _ in range(100):
                # Incrementally updated state is same as one from scratch.
                self.assertEqual(state(board), state(shogi.Board(board.sfen())))
                self.assertEqual(board.incremental_zobrist_hash, board.board_zobrist_hash(shogi.DEFAULT_RANDOM_ARRAY))
                moves = list(board.legal_moves)
                if not moves:
                    break
                states.append((state(board), +board.transpositions))
                board.push(rng.choice(moves))
                self.assertEqual(
                    board.transpositions[board.zobrist_hash()],
                    1 + sum(s[0][-1] == board.zobrist_hash() for s in states),
                )
            while states:
                board.pop()
                self.assertEqual((state(board), +board.transpositions), states.pop())

    def test_attackers(self):
        rng = random.Random(1)
        for _ in range(50):
            board = random_board(rng)
            for color in shogi.COLORS:
                for square in shogi.SQUARES:
                    attackers = reference_attackers(board, color, square)
                    self.assertEqual(set(board.attackers(color, square)), attackers)
                    self.assertEqual(board.is_attacked_by(color, square), bool(attackers))
                    rooks = {s for s in attackers if board.piece_type_at(s) == shogi.ROOK}
                    self.assertEqual(board.is_attacked_by(color, square, [shogi.ROOK]), bool(rooks))

    def test_flags(self):
        rng = random.Random(2)
        boards = [shogi.Board(sfen) for sfen in POSITIONS[:3]] + [random_board(rng) for _ in range(20)]
        for board in boards:
            moves = list(board.legal_moves)
            for piece_type in shogi.PIECE_TYPES:
                expected = [m for m in moves if m.drop_piece_type or board.piece_type_at(m.from_square) != piece_type]
                flag = PIECE_FLAGS[piece_type]
                self.assertEqual(list(board.generate_legal_moves(**{flag: False})), expected)
                if piece_type < shogi.KING:
                    expected = [m for m in moves if m.drop_piece_type != piece_type]
                    self.assertEqual(list(board.generate_legal_moves(**{flag + "_drop": False})), expected)

    def test_zobrist_hash_values(self):
        # The values should not change between versions.
        for sfen, zobrist_hash in (
            ("lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1", 0xABC0EDAC16205773),
            ("l6nl/5+P1gk/2np1S3/p1p4Pp/3P2Sp1/1PPb2P1P/P5GS1/R8/LN4bKL w GR5pnsg 1", 0xDDA3CA7F4AB9C39F),
            ("4k4/9/9/9/9/9/9/9/4K4 b RB2G2S2N2L9Prb2g2s2n2l9p 1", 0xD8D1412BF24B9C5A),
        ):
            self.assertEqual(shogi.Board(sfen).zobrist_hash(), zobrist_hash)

    def test_bit_scan(self):
        for b in (0, 1, 0b101000, shogi.BB_I1, shogi.BB_ALL):
            for n in range(83):
                expected = next((i for i in range(n, 81) if b >> i & 1), None)
                # gmpy2 returns None and the others return -1 when not found.
                actual = shogi.bit_scan(b, n)
                self.assertEqual(None if actual == -1 else actual, expected)

    def test_contains(self):
        # `move in board.legal_moves` agrees with the generated moves, also for
        # moves and drops to any square.
        rng = random.Random(4)
        boards = [shogi.Board(sfen) for sfen in POSITIONS[:4]] + [random_board(rng) for _ in range(10)]
        for board in boards:
            sfen = board.sfen()
            pseudo_legal_moves = set(board.generate_pseudo_legal_moves())
            legal_moves = set(board.generate_legal_moves())
            moves = [
                shogi.Move(None, to_square, False, piece_type)
                for to_square in shogi.SQUARES
                for piece_type in range(shogi.PAWN, shogi.KING)
            ]
            for from_square in shogi.SQUARES:
                if board.occupied[board.turn] & shogi.BB_SQUARES[from_square]:
                    moves += [shogi.Move(from_square, to_square) for to_square in shogi.SQUARES]
                    moves += [shogi.Move(from_square, to_square, True) for to_square in shogi.SQUARES]
            for move in moves:
                self.assertEqual(move in board.pseudo_legal_moves, move in pseudo_legal_moves, (sfen, move))
                self.assertEqual(move in board.legal_moves, move in legal_moves, (sfen, move))


if __name__ == "__main__":
    unittest.main()
