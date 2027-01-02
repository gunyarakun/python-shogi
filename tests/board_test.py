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

import unittest

import shogi


class BoardTestCase(unittest.TestCase):
    def test_default(self):
        board_none = shogi.Board()
        board_sfen = shogi.Board(shogi.STARTING_SFEN)
        self.assertEqual(board_none, board_sfen)
        self.assertEqual(board_none.sfen(), shogi.STARTING_SFEN)
        self.assertEqual(str(board_none), str(board_sfen))
        self.assertEqual(repr(board_none), repr(board_sfen))
        self.assertEqual(board_none.turn, shogi.BLACK)

    def test_stalemate(self):
        board = shogi.Board("+R+N+SGKG+S+N+R/+B+N+SG+LG+S+N+B/P+LPP+LPP+LP/1P2P2P1/9/9/9/9/6k2 b - 200")
        self.assertEqual(len(board.pseudo_legal_moves), 0)

    def test_bishop_center(self):
        board = shogi.Board("9/9/9/9/4B4/9/9/9/9 b - 1")
        self.assertTrue(shogi.Move.from_usi("5e4d") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e3c") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e2b") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e1a") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e6f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e7g") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e8h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e9i") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e4f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e3g") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e2h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e1i") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e6d") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e7c") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e8b") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e9a") in board.legal_moves)

        self.assertTrue(shogi.Move.from_usi("5e3c+") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e2b+") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e1a+") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e7c+") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e8b+") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5e9a+") in board.legal_moves)

        self.assertEqual(len(board.legal_moves), 22)

    def test_bishop_9a(self):
        board = shogi.Board("B8/9/9/9/9/9/9/9/9 b - 1")
        self.assertEqual(len(board.legal_moves), 16)

    def test_double_pawn_in_a_row(self):
        board = shogi.Board("k8/9/9/9/9/9/9/9/P8 b P 1")
        self.assertFalse(shogi.Move.from_usi("P*9b") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9c") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9d") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9e") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9f") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9g") in board.legal_moves)
        self.assertFalse(shogi.Move.from_usi("P*9h") in board.legal_moves)
        self.assertEqual(len(board.legal_moves), 65)

    def test_suicide(self):
        board = shogi.Board("1k7/9/1G7/9/9/9/9/9/9 w - 1")
        self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("8a8b")))
        self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("8a9b")))
        self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("8a7b")))
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("8a6b")))
        self.assertEqual(len(board.legal_moves), 2)

    def test_check_by_dropping_pawn(self):
        # check by dropping pawn
        board = shogi.Board("kn7/9/1G7/9/9/9/9/9/9 b P 1")
        self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 76)
        board = shogi.Board("kn7/9/9/1NN6/9/9/9/9/9 b P 1")
        self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 73)

        # king can escape
        board = shogi.Board("k8/9/9/9/9/9/9/9/9 b P 1")
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 72)

        # dropping pawn is not protected and king cannot escape
        board = shogi.Board("kn7/1n7/9/9/9/9/9/9/9 b P 1")
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 71)

        # dropping pawn is protected but king can escape
        board = shogi.Board("kn7/9/9/1N7/9/9/9/9/9 b P 1")
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 73)
        board = shogi.Board("k8/9/1S7/9/9/9/9/9/9 b P 1")
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 81)

        # dropping pawn can be captured other pieces besides king
        board = shogi.Board("kg7/9/1G7/9/9/9/9/9/9 b P 1")
        self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(shogi.Move.from_usi("P*9b")))
        self.assertEqual(len(board.legal_moves), 77)

    def test_check_by_dropping_pawn_with_pinned_piece(self):
        def assert_drop_is_illegal(sfen, usi):
            board = shogi.Board(sfen)
            move = shogi.Move.from_usi(usi)
            self.assertTrue(board.is_suicide_or_check_by_dropping_pawn(move))
            self.assertNotIn(move, board.legal_moves)

        def assert_drop_is_legal(sfen, usi):
            board = shogi.Board(sfen)
            move = shogi.Move.from_usi(usi)
            self.assertFalse(board.is_suicide_or_check_by_dropping_pawn(move))
            self.assertIn(move, board.legal_moves)

        # the only piece attacking the dropped pawn is pinned, so it cannot capture the pawn
        with self.subTest("pinned by a rook"):
            assert_drop_is_illegal("kgR6/9/1G7/9/9/9/9/9/9 b P 1", "P*9b")
        with self.subTest("pinned by a rook, white to move"):
            assert_drop_is_illegal("9/9/9/9/9/9/7g1/9/6rGK w p 1", "P*1h")
        with self.subTest("reported position"):
            assert_drop_is_illegal(
                "ln1p4b/r4+P1s+P/1p2+B1p2/p1P1g1ks+R/1P3p1p1/S3G3P/PLGP1n+nGN/L3KPS2/2+p3+l1+p b Pp 153",
                "P*3e",
            )

        # the rook is pinned by the lance, but it can capture the pawn along the pin
        with self.subTest("capture along the pin"):
            assert_drop_is_legal("kn7/9/1G7/r8/9/9/9/9/L8 b P 1", "P*9b")

        # the gold is pinned, but the rook can capture the pawn
        with self.subTest("another piece is not pinned"):
            assert_drop_is_legal("kgR6/9/1G7/r8/9/9/9/9/9 b P 1", "P*9b")

    def test_lance_move(self):
        board = shogi.Board("9/9/9/9/4L4/9/9/9/9 b - 1")
        self.assertEqual(len(board.legal_moves), 6)

    def test_is_fourfold_repetition(self):
        board = shogi.Board("ln3g2l/1r2g1sk1/1pp1ppn2/p2ps1ppp/1PP6/2GP4P/P1N1PPPP1/1R2S1SK1/L4G1NL w Bb 44")
        for move_str in [
            "9d9e",
            "8h6h",
            "8b6b",
            "6h8h",
            "6b8b",
            "8h6h",
            "8b6b",
            "6h8h",
            "6b8b",
            "8h6h",
            "8b6b",
            "6h8h",
        ]:
            board.push(shogi.Move.from_usi(move_str))
        self.assertFalse(board.is_fourfold_repetition())
        board.push(shogi.Move.from_usi("6b8b"))
        self.assertTrue(board.is_fourfold_repetition())

    def test_null_move_keeps_transpositions(self):
        board = shogi.Board()
        board.push_usi("7g7f")
        transpositions = dict(board.transpositions)

        board.push(shogi.Move.null())
        board.pop()
        self.assertEqual(dict(board.transpositions), transpositions)

    def test_is_fourfold_repetition_after_null_move(self):
        board = shogi.Board("4k4/9/9/9/9/9/9/9/4K4 b - 1")

        board.push(shogi.Move.null())
        board.pop()

        # Reach the same position as after the null move by losing a tempo.
        for usi in ["5i4h", "5a5b", "4h4i", "5b5a", "4i5i"]:
            board.push_usi(usi)
        self.assertEqual(board.sfen().split()[:3], ["4k4/9/9/9/9/9/9/9/4K4", "w", "-"])
        self.assertFalse(board.is_fourfold_repetition())

        for _ in range(3):
            for usi in ["5a5b", "5i5h", "5b5a", "5h5i"]:
                self.assertFalse(board.is_fourfold_repetition())
                board.push_usi(usi)
        self.assertTrue(board.is_fourfold_repetition())

    def test_legal_moves_in(self):
        # https://github.com/gunyarakun/python-shogi/issues/3
        board = shogi.Board()
        self.assertTrue(shogi.Move.from_usi("9g9f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("8g8f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("7g7f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("6g6f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5g5f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("4g4f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("3g3f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2g2f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("1g1f") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("9i9h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("1i1h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("7i7h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("7i6h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("3i4h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("3i3h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("6i7h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("6i6h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("6i5h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("4i5h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("4i4h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("4i3h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h7h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h6h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h5h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h4h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h3h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("2h1h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5i6h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5i5h") in board.legal_moves)
        self.assertTrue(shogi.Move.from_usi("5i4h") in board.legal_moves)

        # opposite turn
        self.assertFalse(shogi.Move.from_usi("9c9d") in board.legal_moves)

    def test_generate_legal_moves_flags(self):
        # All kinds of pieces are on the board and in hand, and no move is suicide or uchifuzume.
        board = shogi.Board("4k4/9/9/1P1L1N1S1/9/G1B1R1+P2/9/1+L1+N1+S3/+B3K3+R b RBGSNLP 1")
        pseudo_legal_moves = set(board.generate_pseudo_legal_moves())
        self.assertEqual(set(board.generate_legal_moves()), pseudo_legal_moves)

        piece_names = ["pawns", "lances", "knights", "silvers", "golds", "bishops", "rooks"]
        prom_names = ["prom_pawns", "prom_lances", "prom_knights", "prom_silvers", "prom_bishops", "prom_rooks"]

        def moves_of(piece_type):
            moves = {m for m in pseudo_legal_moves if m.from_square is not None}
            return {m for m in moves if board.piece_type_at(m.from_square) == piece_type}

        def drops_of(piece_type):
            return {m for m in pseudo_legal_moves if m.drop_piece_type == piece_type}

        excluded_moves = {"kings": moves_of(shogi.KING)}
        for piece_type, name in enumerate(piece_names, shogi.PAWN):
            excluded_moves[name] = moves_of(piece_type)
            excluded_moves[name + "_drop"] = drops_of(piece_type)
        for piece_type, name in enumerate(prom_names, shogi.PROM_PAWN):
            excluded_moves[name] = moves_of(piece_type)

        for name, excluded in excluded_moves.items():
            with self.subTest(name):
                self.assertTrue(excluded)
                self.assertEqual(set(board.generate_legal_moves(**{name: False})), pseudo_legal_moves - excluded)

    def test_generate_legal_moves_deprecated_king(self):
        board = shogi.Board()
        with self.assertWarns(DeprecationWarning):
            moves = set(board.generate_legal_moves(king=False))
        self.assertEqual(moves, set(board.generate_legal_moves(kings=False)))
        self.assertEqual(len(moves), 27)

        with self.assertWarns(DeprecationWarning):
            self.assertEqual(len(set(board.generate_legal_moves(king=True))), 30)

    def test_sfen_piece_in_hand_order(self):
        # ref: https://web.archive.org/web/20080131070731/http://www.glaurungchess.com/shogi/usi.html
        # Invalid sfen, but acceptable in python-shogi
        board = shogi.Board("4k4/9/9/9/9/9/9/9/4K4 b 9p2l2n2s2gbr9P2L2N2S2GBR 1")
        self.assertEqual(board.sfen(), "4k4/9/9/9/9/9/9/9/4K4 b RB2G2S2N2L9Prb2g2s2n2l9p 1")

    def test_issue_6(self):
        # double pawn should be checked for their own pawn
        board = shogi.Board("lr7/3skgg1+B/2n2s1pp/p1p1ppP2/3p1np2/1PPPP4/PS1G1P2P/2GS3R1/LNK4NL w L2pb 58")
        self.assertEqual(len(board.legal_moves), 92)

    def test_issue_7(self):
        # SQUARES_R45 was wrong
        board = shogi.Board("lnsg1g1nl/3k3r1/pppp1s1pp/b3p1p2/2PP1p2B/P3P3P/1P3PPP1/1S3K1R1/LN1G1GSNL w - 1")
        self.assertEqual(len(board.legal_moves), 39)

    def test_issue_9(self):
        self.assertEqual(bool(shogi.Move.null()), False)
        board = shogi.Board()
        board.push(shogi.Move.null())
        self.assertEqual(board.captured_piece_stack[0], 0)

    def test_issue_15(self):
        # Issue: All moves from "9a" are not pseudo legal.
        board = shogi.Board()
        # pass turn to white
        board.push(shogi.Move.from_usi("9h9g"))
        move = shogi.Move.from_usi("9a9b")
        self.assertEqual(board.is_pseudo_legal(move), True)

    def test_issue_17(self):
        board = shogi.Board("ln1g3+Rl/1ks4s1/pp1gppbpp/2p3N2/9/5P1P1/PPPP1S1bP/2K1R1G2/LNSG3NL w 4p 42")
        move = shogi.Move.from_usi("2g5d+")
        self.assertTrue(move in board.legal_moves)

    def test_usi_command(self):
        board = shogi.Board()

        board.push_usi_position_cmd("position startpos moves 7g7f")
        self.assertEqual(board.sfen(), "lnsgkgsnl/1r5b1/ppppppppp/9/9/2P6/PP1PPPPPP/1B5R1/LNSGKGSNL w - 2")
        board.push_usi_position_cmd(
            "position sfen ln1g3+Rl/1ks4s1/pp1gppbpp/2p3N2/9/5P1P1/PPPP1S1bP/2K1R1G2/LNSG3NL w 4p 42"
        )
        move = shogi.Move.from_usi("2g5d+")
        self.assertTrue(move in board.legal_moves)
        board.push_usi_position_cmd(
            "position sfen ln1g3+Rl/1ks4s1/pp1gppbpp/2p3N2/9/5P1P1/PPPP1S1bP/2K1R1G2/LNSG3NL w 4p 42 moves 2g5d+"
        )
        self.assertEqual(board.sfen(), "ln1g3+Rl/1ks4s1/pp1gppbpp/2p1+b1N2/9/5P1P1/PPPP1S2P/2K1R1G2/LNSG3NL b 4p 43")

        with self.assertRaises(ValueError):
            board.push_usi_position_cmd("position moves")

    def test_drop_on_occupied_square(self):
        # Black has a bishop in hand after 7g7f 3c3d 8h2b+ 3a2b.
        board = shogi.Board("lnsgkg1nl/1r5s1/pppppp1pp/6p2/9/2P6/PP1PPPPPP/7R1/LNSGKGSNL b Bb 5")
        # The white king, a white silver and a black pawn.
        for usi in ("B*5a", "B*2b", "B*7f"):
            move = shogi.Move.from_usi(usi)
            self.assertFalse(board.is_pseudo_legal(move), usi)
            self.assertFalse(board.is_legal(move), usi)
            self.assertFalse(move in board.pseudo_legal_moves, usi)
            self.assertFalse(move in board.legal_moves, usi)
        self.assertTrue(shogi.Move.from_usi("B*5e") in board.legal_moves)


if __name__ == "__main__":
    unittest.main()
