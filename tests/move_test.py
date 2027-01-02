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


class MoveTestCase(unittest.TestCase):
    def test_issue_8(self):
        move = shogi.Move.from_usi("9a9b")
        self.assertEqual(move.__hash__(), 9)

    def test_hash_null_move(self):
        null = shogi.Move.null()
        self.assertEqual(hash(null), hash(shogi.Move.from_usi("0000")))
        self.assertEqual(len({null, shogi.Move.null(), shogi.Move.from_usi("7g7f")}), 2)

    def test_usi_round_trip(self):
        for usi in ["7g7f", "8h2b+", "P*5e", "0000"]:
            with self.subTest(usi):
                move = shogi.Move.from_usi(usi)
                self.assertEqual(move.usi(), usi)
                self.assertEqual(str(move), usi)
                self.assertEqual(repr(move), f"Move.from_usi('{usi}')")

    def test_from_usi_invalid(self):
        for usi in ["", "7g7", "7g7f+5", "7g7f=", "0g7f", "7g7j", "X*5e"]:
            with self.subTest(usi):
                with self.assertRaises(ValueError):
                    shogi.Move.from_usi(usi)

    def test_invalid_arguments(self):
        for name, args in [
            ("drop without a piece type", (None, shogi.E5)),
            ("promoted drop", (None, shogi.E5, True, shogi.PAWN)),
            ("drop piece type for a move on the board", (shogi.G7, shogi.F7, False, shogi.PAWN)),
        ]:
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    shogi.Move(*args)

    def test_equality(self):
        usis = ["8h2b", "8h2b+", "8h3c", "7g7f", "B*2b", "R*2b"]
        moves = [shogi.Move.from_usi(usi) for usi in usis]
        # All of them are distinguished from each other, and equal to the same moves.
        self.assertEqual(len(set(moves)), len(usis))
        self.assertEqual(moves, [shogi.Move.from_usi(usi) for usi in usis])
        self.assertNotEqual(moves[0], moves[1])
        self.assertNotEqual(moves[0], "8h2b")


class PieceTestCase(unittest.TestCase):
    def test_symbol_round_trip(self):
        for symbol in ["P", "p", "+R", "+r", "K", "k"]:
            with self.subTest(symbol):
                piece = shogi.Piece.from_symbol(symbol)
                self.assertEqual(piece.symbol(), symbol)
                self.assertEqual(str(piece), symbol)
                self.assertEqual(piece.color, shogi.BLACK if symbol.isupper() else shogi.WHITE)
                self.assertEqual(piece.is_promoted(), symbol.startswith("+"))

    def test_from_symbol_invalid(self):
        for symbol in ["x", "+g", "+K"]:
            with self.subTest(symbol):
                with self.assertRaises(ValueError):
                    shogi.Piece.from_symbol(symbol)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            shogi.Piece(None, shogi.BLACK)
        with self.assertRaises(ValueError):
            shogi.Piece(shogi.PAWN, None)

    def test_equality(self):
        piece = shogi.Piece(shogi.PAWN, shogi.BLACK)
        self.assertEqual(piece, shogi.Piece.from_symbol("P"))
        self.assertEqual(hash(piece), hash(shogi.Piece.from_symbol("P")))
        self.assertNotEqual(piece, shogi.Piece.from_symbol("p"))
        self.assertNotEqual(piece, shogi.Piece.from_symbol("L"))
        self.assertNotEqual(piece, "P")


if __name__ == "__main__":
    unittest.main()
