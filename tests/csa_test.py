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

import os
import socket
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import shogi
from shogi import CSA

TEST_CSA = """'----------棋譜ファイルの例"example.csa"-----------------
'バージョン
V2.2
'対局者名
N+NAKAHARA
N-YONENAGA
'棋譜情報
'棋戦名
$EVENT:13th World Computer Shogi Championship
'対局場所
$SITE:KAZUSA ARC
'開始日時
$START_TIME:2003/05/03 10:30:00
'終了日時
$END_TIME:2003/05/03 11:11:05
'持ち時間:25分、切れ負け
$TIME_LIMIT:00:25+00
'戦型:矢倉
$OPENING:YAGURA
'平手の局面
P1-KY-KE-GI-KI-OU-KI-GI-KE-KY
P2 * -HI *  *  *  *  * -KA * 
P3-FU-FU-FU-FU-FU-FU-FU-FU-FU
P4 *  *  *  *  *  *  *  *  * 
P5 *  *  *  *  *  *  *  *  * 
P6 *  *  *  *  *  *  *  *  * 
P7+FU+FU+FU+FU+FU+FU+FU+FU+FU
P8 * +KA *  *  *  *  * +HI * 
P9+KY+KE+GI+KI+OU+KI+GI+KE+KY
'先手番
+
'指し手と消費時間(optional)
+2726FU
'** 22 -8384FU
T12
-3334FU
T6
'** 0 +2625FU -8384FU +6978KI -8485FU +3938GI -7172GI +9796FU
+7776FU
'using csa format is a kind of torment!
%TORYO
'---------------------------------------------------------
"""

TEST_CSA_SUMMARY = {
    "moves": ["2g2f", "3c3d", "7g7f"],
    "sfen": "lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1",
    "names": ["NAKAHARA", "YONENAGA"],
    "win": "b",
    "values": [[22], [0], []],
    "pvs": [[["8c8d"]], [["2f2e", "8c8d", "6i7h", "8d8e", "3i3h", "7a7b", "9g9f"]], []],
    "nodes": [[None], [None], []],
    "comments": [[], [], ["'using csa format is a kind of torment!"]],
}

TEST_CSA_V3 = """'CSA encoding=UTF-8
V3.0
N+先手
N-後手
$TIME:900+0+5
$MAX_MOVES:320
PI
+
+2726FU,T0
'** 30 -8384FU +2625FU -8485FU +6978KI -4132KI +3938GI -7172GI #1234
-3334FU
T6.123
'*プログラムが読むコメント１行目
'*プログラムが読むコメント２行目
%CHUDAN
"""

TEST_CSA_V3_SUMMARY = {
    "moves": ["2g2f", "3c3d"],
    "sfen": "lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1",
    "names": ["先手", "後手"],
    "win": "-",
    "values": [[30], []],
    "pvs": [[["8c8d", "2f2e", "8d8e", "6i7h", "4a3b", "3i3h", "7a7b"]], []],
    "nodes": [[1234], []],
    "comments": [[], ["'*プログラムが読むコメント１行目", "'*プログラムが読むコメント２行目"]],
}

TEST_CSA_WITH_PI = """
V2.2
N+先手
N-後手
$START_TIME:2020/05/04 12:40:52
PI82HI22KA
+
+7776FU
T1
-8384FU
T11
%TORYO
T0
"""

TEST_CSA_SUMMARY_WITH_PI = {
    "moves": ["7g7f", "8c8d"],
    "sfen": "lnsgkgsnl/9/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1",
    "names": ["先手", "後手"],
    "win": "w",
    "values": [[], []],
    "pvs": [[], []],
    "nodes": [[], []],
    "comments": [[], []],
}


class ParserTest(unittest.TestCase):
    def test_parse_str(self):
        result = CSA.Parser.parse_str(TEST_CSA)
        self.assertEqual(result[0], TEST_CSA_SUMMARY)

    def test_parse_str_with_PI(self):
        result = CSA.Parser.parse_str(TEST_CSA_WITH_PI)
        self.assertEqual(result[0], TEST_CSA_SUMMARY_WITH_PI)

    def test_parse_str_v3(self):
        result = CSA.Parser.parse_str(TEST_CSA_V3)
        self.assertEqual(result[0], TEST_CSA_V3_SUMMARY)

    def test_parse_str_comments_without_end_of_game(self):
        result = CSA.Parser.parse_str(TEST_CSA.split("%TORYO")[0])
        self.assertEqual(result[0], {**TEST_CSA_SUMMARY, "win": "-"})

    def test_parse_str_win(self):
        # White is to move at the end of the game.
        for end_of_game, win in [
            ("%TORYO", "b"),
            ("%TORYO,T5", "b"),
            ("%TIME_UP", "b"),
            ("%KACHI", "w"),
            ("%SENNICHITE", "-"),
            ("%CHUDAN", "-"),
            # The results of floodgate
            ("%TORYO\n'summary:toryo:foo win:bar lose", "b"),
            ("%TORYO\n'summary:abnormal:foo lose:bar win", "w"),
            ("%KACHI\nT0\n'P1-KY\n'summary:kachi:foo lose:bar win\n'$END_TIME:2025/10/29 01:38:10", "w"),
            ("%KACHI\n'summary:illegal kachi:foo win:bar lose", "b"),
            ("%SENNICHITE\n'summary:sennichite:foo draw:bar draw", "-"),
            ("'summary:uchifuzume:foo lose:bar win", "w"),
            ("'summary:oute_sennichite:foo win:bar lose", "b"),
            ("'summary:max_moves:foo draw:bar draw", "-"),
            # Ignore the next game
            ("%TORYO\n/\n'summary:toryo:foo lose:bar win", "b"),
            # Not a result
            ("'summary:foo\n%TORYO", "b"),
        ]:
            with self.subTest(end_of_game):
                result = CSA.Parser.parse_str("PI\n+\n+7776FU\n" + end_of_game)
                self.assertEqual(result[0]["win"], win)

    def test_parse_str_floodgate_result_is_not_comment(self):
        result = CSA.Parser.parse_str("PI\n+\n+7776FU\n'foo\n'summary:uchifuzume:foo lose:bar win")
        self.assertEqual(result[0]["comments"], [["'foo"]])

    def test_parse_comment(self):
        board = shogi.Board()
        board.push_usi("2g2f")
        before = (board.sfen(), board.zobrist_hash(), len(board.move_stack))
        for comment, expected in [
            ("'** -150", (-150, [], None)),
            ("'** -150 #42", (-150, [], 42)),
            ("'** 30 -3334FU +7776FU -2288UM", (30, ["3c3d", "7g7f", "2b8h+"], None)),
            ("'** 30 -PASS +2625FU #42", (30, ["0000", "2f2e"], 42)),
            ("'** 30 %PASS +2625FU", (30, ["0000", "2f2e"], None)),
            # Special moves
            ("'** 30000 -3334FU %TORYO #42", (30000, ["3c3d"], 42)),
            # Invalid moves: wrong piece, no piece in hand, promoted piece in hand, wrong turn and garbage
            ("'** 30 -3334FU +5555KA", (30, ["3c3d"], None)),
            ("'** 30 -3334FU +0055KA", (30, ["3c3d"], None)),
            ("'** 30 -3334FU +0055RY", (30, ["3c3d"], None)),
            ("'** 30 -3334FU -8384FU", (30, ["3c3d"], None)),
            ("'** 30 -3334FU + foo", (30, ["3c3d"], None)),
            # Other comments
            ("'* 30 -3334FU", None),
            ("'** 30.5 -3334FU", None),
            ("'** comment", None),
            ("'comment", None),
        ]:
            with self.subTest(comment):
                self.assertEqual(CSA.Parser.parse_comment(comment, board), expected)
                self.assertEqual((board.sfen(), board.zobrist_hash(), len(board.move_stack)), before)

    def test_parse_file(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = os.path.join(tempdir, "test.csa")
            for encoding in ["utf-8", "utf-8-sig", "cp932"]:
                with self.subTest(encoding):
                    with open(path, "w", encoding=encoding) as f:
                        f.write(TEST_CSA_WITH_PI)
                    result = CSA.Parser.parse_file(path)
                    self.assertEqual(result[0], TEST_CSA_SUMMARY_WITH_PI)

    def test_parse_file_with_unknown_encoding(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = os.path.join(tempdir, "test.csa")
            with open(path, "wb") as f:
                f.write(b"N+\x81\x00\n")
            with self.assertRaises(UnicodeDecodeError):
                CSA.Parser.parse_file(path)

    def test_parse_str_illegal_action(self):
        for end_of_game, win in [("%+ILLEGAL_ACTION", "w"), ("%-ILLEGAL_ACTION", "b")]:
            with self.subTest(end_of_game):
                result = CSA.Parser.parse_str("PI\n+\n+7776FU\n" + end_of_game)
                self.assertEqual(result[0]["win"], win)

    def test_parse_str_positions(self):
        for name, csa, sfen in [
            ("handicap", "PI82HI22KA\n-\n", "lnsgkgsnl/9/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL w - 1"),
            ("pieces", "P+59OU00FU00FU\nP-51OU00KI\n+\n", "4k4/9/9/9/9/9/9/9/4K4 b 2Pg 1"),
        ]:
            with self.subTest(name):
                self.assertEqual(CSA.Parser.parse_str(csa)[0]["sfen"], sfen)

    def test_parse_str_invalid(self):
        for name, csa in [
            ("move before the position", "+7776FU\n"),
            ("special move before the position", "%TORYO\n"),
            ("multiple matches", "PI\n+\n+7776FU\n/\n"),
            ("unknown line", "foo\n"),
            ("unknown position line", "PX\n+\n"),
            ("remove a wrong piece", "PI82KA\n+\n"),
            ("remove from a vacant square", "PI55FU\n+\n"),
        ]:
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    CSA.Parser.parse_str(csa)


class ExporterTest(unittest.TestCase):
    def test_sfen_pieces_in_hand(self):
        position = CSA.Parser.parse_position(["PI", "P+00FU00FU00KA", "P-00KI00KI00KI"])
        sfen = CSA.Exporter.sfen(position["pieces"], position["pieces_in_hand"], "+", 1)
        self.assertEqual(sfen, "lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b 2PB3g 1")


TEST_SUMMARY = {
    "names": ["kiki_no_onaka_black", "kiki_no_omata_white"],
    "sfen": "lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1",
    "moves": [],
    "consumed_times": [],
    "time": {"Time_Unit": "1sec", "Total_Time": "900", "Byoyomi": "0", "Least_Time_Per_Move": "1"},
}

TEST_SUMMARY_STR = """BEGIN Game_Summary
Protocol_Version:1.1
Protocol_Mode:Server
Format:Shogi 1.0
Declaration:Jishogi 1.1
Game_ID:20150505-CSA25-3-5-7
Name+:kiki_no_onaka_black
Name-:kiki_no_omata_white
Your_Turn:-
Rematch_On_Draw:NO
To_Move:+
Max_Moves:123
BEGIN Time
Time_Unit:1sec
Total_Time:900
Byoyomi:0
Least_Time_Per_Move:1
END Time
BEGIN Position
P1-KY-KE-GI-KI-OU-KI-GI-KE-KY
P2 * -HI *  *  *  *  * -KA * 
P3-FU-FU-FU-FU-FU-FU-FU-FU-FU
P4 *  *  *  *  *  *  *  *  * 
P5 *  *  *  *  *  *  *  *  * 
P6 *  *  *  *  *  *  *  *  * 
P7+FU+FU+FU+FU+FU+FU+FU+FU+FU
P8 * +KA *  *  *  *  * +HI * 
P9+KY+KE+GI+KI+OU+KI+GI+KE+KY
+
END Position
END Game_Summary
"""


class TCPProtocolTest(unittest.TestCase):
    def setUp(self):
        patchers = []
        patchers.append(patch.object(CSA.TCPProtocol, "connect", return_value=None))
        patchers.append(patch.object(CSA.TCPProtocol, "write"))
        patchers.append(patch.object(CSA.TCPProtocol, "read", return_value=0))
        for patcher in patchers:
            self.addCleanup(patcher.stop)
            patcher.start()

        self.maxDiff = None

    def add_response(self, csa_protocol, response):
        csa_protocol.recv_buf += response

    def test_login(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        self.add_response(tcp, "LOGIN:python-syogi OK\n")
        login_result = tcp.login("python-syogi", "password")
        self.assertTrue(login_result)

    def test_fail_login(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        self.add_response(tcp, "LOGIN:incorrect\n")
        with self.assertRaises(ValueError):
            tcp.login("python-syogi", "password")

    def test_wait_match(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        self.add_response(tcp, TEST_SUMMARY_STR)
        game_summary = tcp.wait_match()
        self.assertEqual(game_summary, {"summary": TEST_SUMMARY, "my_color": shogi.WHITE})

    def test_wait_match_with_moves(self):
        white_first_sfen = "lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL w - 1"
        for name, to_move, position, sfen, moves, times, final_sfen in [
            (
                "example in the protocol",
                "+",
                "+\n+2726FU,T12\n-3334FU,T6\n",
                TEST_SUMMARY["sfen"],
                ["2g2f", "3c3d"],
                [12.0, 6.0],
                "lnsgkgsnl/1r5b1/pppppp1pp/6p2/9/7P1/PPPPPPP1P/1B5R1/LNSGKGSNL b - 3",
            ),
            (
                # To_Move is the turn after the moves, not that of the first move.
                "promotion and odd number of moves",
                "-",
                "+\n+7776FU,T1\n-3334FU,T2\n+8822UM,T3\n",
                TEST_SUMMARY["sfen"],
                ["7g7f", "3c3d", "8h2b+"],
                [1.0, 2.0, 3.0],
                "lnsgkgsnl/1r5+B1/pppppp1pp/6p2/9/2P6/PP1PPPPPP/7R1/LNSGKGSNL w B 4",
            ),
            (
                "white moves first, without consumed time",
                "+",
                "-\n-3334FU\n",
                white_first_sfen,
                ["3c3d"],
                [None],
                "lnsgkgsnl/1r5b1/pppppp1pp/6p2/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 2",
            ),
        ]:
            with self.subTest(name):
                tcp = CSA.TCPProtocol()
                tcp.recv_buf = TEST_SUMMARY_STR.replace("To_Move:+", "To_Move:" + to_move).replace(
                    "+\nEND Position", position + "END Position"
                )
                summary = tcp.wait_match()["summary"]
                self.assertEqual(summary, {**TEST_SUMMARY, "sfen": sfen, "moves": moves, "consumed_times": times})

                board = shogi.Board(summary["sfen"])
                for usi in summary["moves"]:
                    self.assertIn(shogi.Move.from_usi(usi), board.legal_moves)
                    board.push_usi(usi)
                self.assertEqual(board.sfen(), final_sfen)

    def test_match(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        self.add_response(tcp, "LOGIN:username OK\n")
        tcp.login("username", "password")
        self.add_response(tcp, TEST_SUMMARY_STR)
        game_summary = tcp.wait_match()

        board = shogi.Board(game_summary["summary"]["sfen"])
        self.add_response(tcp, "START:20150505-CSA25-3-5-7\n")
        tcp.agree()

        self.add_response(tcp, "+5756FU,T1\n")
        (turn, usi, spend_time, message) = tcp.wait_server_message(board)
        board.push(shogi.Move.from_usi(usi))
        self.assertEqual(turn, shogi.BLACK)
        self.assertEqual(spend_time, 1.0)

        self.assertEqual(board.sfen(), "lnsgkgsnl/1r5b1/ppppppppp/9/9/4P4/PPPP1PPPP/1B5R1/LNSGKGSNL w - 2")

        next_move = shogi.Move.from_usi("8c8d")
        board.push(next_move)
        self.add_response(tcp, "-8384FU,T2\n")
        response_line = tcp.move(board.pieces[next_move.to_square], shogi.WHITE, next_move)
        (turn, usi, spend_time, message) = tcp.parse_server_message(response_line, board)
        self.assertEqual(turn, shogi.WHITE)
        self.assertEqual(spend_time, 2.0)

        # without spent time ex.) Shogidokoro
        self.add_response(tcp, "+5655FU\n")
        (turn, usi, spend_time, message) = tcp.wait_server_message(board)
        board.push(shogi.Move.from_usi(usi))
        self.assertEqual(turn, shogi.BLACK)
        self.assertEqual(spend_time, None)

    def test_parse_server_message_special_move_with_time(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        board = shogi.Board()
        self.assertEqual(tcp.parse_server_message("%TORYO,T5", board), (None, None, None, CSA.TORYO))
        self.assertEqual(tcp.parse_server_message("%KACHI,T3", board), (None, None, None, CSA.KACHI))
        self.assertEqual(tcp.parse_server_message("#WIN", board), (None, None, None, CSA.WIN))
        self.assertEqual(tcp.parse_server_message("#ILLEGAL_ACTION", board), (None, None, None, CSA.ILLEGAL_ACTION))
        self.assertEqual(CSA.SERVER_MESSAGE_SYMBOLS[CSA.ILLEGAL_ACTION], "ILLEGAL_ACTION")

    def test_command_format(self):
        tcp = CSA.TCPProtocol()
        with patch.object(tcp, "command") as command:
            tcp.move(shogi.PAWN, shogi.BLACK, shogi.Move.from_usi("7g7f"))
            command.assert_called_with("+7776FU")
            # The piece after promotion is sent.
            tcp.move(shogi.PROM_BISHOP, shogi.WHITE, shogi.Move.from_usi("2b8h+"))
            command.assert_called_with("-2288UM")
            tcp.move(shogi.GOLD, shogi.BLACK, shogi.Move.from_usi("G*5b"))
            command.assert_called_with("+0052KI")
            tcp.reject()
            command.assert_called_with("REJECT")

    def test_login_ex(self):
        tcp = CSA.TCPProtocol()
        with patch.object(tcp, "command", return_value="LOGIN:username OK") as command:
            self.assertTrue(tcp.login_ex("username", "password"))
            command.assert_called_once_with("LOGIN username password x1")

    def test_resign(self):
        for name, response in [
            ("resign", "%TORYO,T4\n#RESIGN\n#LOSE\n"),
            ("response to ping", "\n%TORYO,T4\n#RESIGN\n\n#LOSE\n"),
            # The game ended before the server received the resignation.
            ("time up", "#TIME_UP\n#LOSE\n"),
            ("max moves", "#MAX_MOVES\n#CENSORED\n"),
            ("suspended", "#CHUDAN\n"),
        ]:
            with self.subTest(name):
                tcp = CSA.TCPProtocol()
                # The next game starts in the same connection.
                tcp.recv_buf = response + TEST_SUMMARY_STR
                tcp.resign()
                self.assertEqual(tcp.recv_buf, TEST_SUMMARY_STR)
                self.assertEqual(tcp.wait_match()["summary"], TEST_SUMMARY)

    def test_logout(self):
        tcp = CSA.TCPProtocol()
        with patch.object(tcp, "command", return_value="LOGOUT:completed") as command:
            tcp.logout()
            command.assert_called_once_with("LOGOUT")
        with patch.object(tcp, "command", return_value="foo"):
            with self.assertRaises(ValueError):
                tcp.logout()

    def test_login_errors(self):
        for method_name in ["login", "login_ex"]:
            for name, username, password, response in [
                ("invalid username", "user name", "password", None),
                ("invalid password", "username", "pass word", None),
                ("incorrect", "username", "password", "LOGIN:incorrect"),
                ("other user", "username", "password", "LOGIN:other OK"),
                ("garbage", "username", "password", "foo"),
            ]:
                with self.subTest(name, method=method_name):
                    tcp = CSA.TCPProtocol()
                    with patch.object(tcp, "command", return_value=response) as command:
                        with self.assertRaises(ValueError):
                            getattr(tcp, method_name)(username, password)
                        # Invalid parameters must not be sent.
                        self.assertEqual(command.called, response is not None)

    def test_parse_invalid_messages(self):
        tcp = CSA.TCPProtocol()
        for message in ["foo", "+7776FU,5", "%FOO"]:
            with self.subTest(message):
                with self.assertRaises(ValueError):
                    tcp.parse_server_message(message, shogi.Board())
        with self.assertRaises(ValueError):
            tcp.parse_game_summary("BEGIN Game_Summary\nfoo\n")

    def test_ping(self):
        tcp = CSA.TCPProtocol()
        tcp.recv_buf = "+7776FU,T1\n"
        with patch.object(tcp, "write") as write:
            tcp.ping()
            write.assert_called_once_with("\n")
        # Messages for the main thread must not be consumed.
        self.assertEqual(tcp.recv_buf, "+7776FU,T1\n")

    def test_read_line_skips_responses_to_ping(self):
        tcp = CSA.TCPProtocol()
        tcp.recv_buf = "\n\n+7776FU,T1\n\n"
        self.assertEqual(tcp.wait_server_message(shogi.Board()), (shogi.BLACK, "7g7f", 1.0, None))
        tcp.recv_buf += "#WIN\n"
        self.assertEqual(tcp.read_line(), "#WIN")

    def test_logout_stops_heartbeat(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        self.assertTrue(tcp.heartbeat_thread.is_alive())
        self.add_response(tcp, "LOGOUT:completed\n")
        tcp.logout()
        tcp.heartbeat_thread.join(5)
        self.assertFalse(tcp.heartbeat_thread.is_alive())

    def test_reopen_stops_previous_heartbeat(self):
        tcp = CSA.TCPProtocol("127.0.0.1")
        previous = tcp.heartbeat_thread
        tcp.open("127.0.0.1")
        self.addCleanup(tcp.heartbeat_thread.stop)
        previous.join(5)
        self.assertFalse(previous.is_alive())
        self.assertTrue(tcp.heartbeat_thread.is_alive())


class CSAHeartbeatTest(unittest.TestCase):
    def test_ping_repeatedly(self):
        pinged = threading.Semaphore(0)
        target = Mock()
        target.ping_if_idle.side_effect = lambda duration: pinged.release()
        heartbeat = CSA.CSAHeartbeat(target, 0.001, 60)
        # It must not prevent the process from exiting.
        self.assertTrue(heartbeat.daemon)
        heartbeat.start()
        self.addCleanup(heartbeat.stop)
        for _ in range(3):
            self.assertTrue(pinged.acquire(timeout=5))

        heartbeat.stop()
        heartbeat.join(5)
        self.assertFalse(heartbeat.is_alive())

    def test_stop_on_socket_error(self):
        target = Mock()
        target.ping_if_idle.side_effect = BrokenPipeError()
        heartbeat = CSA.CSAHeartbeat(target, 0.001, 60)
        heartbeat.start()
        self.addCleanup(heartbeat.stop)
        heartbeat.join(5)
        self.assertFalse(heartbeat.is_alive())
        target.ping_if_idle.assert_called_once_with(60)


class TCPProtocolSocketTest(unittest.TestCase):
    def test_ping_if_idle(self):
        # The server may regard an empty line within 30 seconds after any message as a foul.
        self.assertGreater(CSA.PING_DURATION, 30)

        tcp = CSA.TCPProtocol()
        tcp.socket = Mock()
        with patch.object(CSA.time, "monotonic") as monotonic:
            monotonic.return_value = 1000
            tcp.write("+7776FU\n")
            for now, pinged in [(1001, False), (1059, False), (1060, True), (1061, False), (1120, True)]:
                with self.subTest(now):
                    tcp.socket.reset_mock()
                    monotonic.return_value = now
                    self.assertEqual(tcp.ping_if_idle(60), pinged)
                    self.assertEqual(tcp.socket.sendall.called, pinged)

            # A move postpones the next ping.
            monotonic.return_value = 1179
            tcp.write("+2726FU\n")
            monotonic.return_value = 1180
            self.assertFalse(tcp.ping_if_idle(60))

    def test_command(self):
        client, server = socket.socketpair()
        self.addCleanup(client.close)
        self.addCleanup(server.close)
        server.settimeout(5)
        client.settimeout(5)
        tcp = CSA.TCPProtocol()
        tcp.socket = client
        tcp.recv_buf = ""

        # Two lines at once. The second one is kept in the buffer.
        server.sendall(b"first\nsecond\n")
        self.assertEqual(tcp.command("FOO"), "first")
        self.assertEqual(server.recv(16), b"FOO\n")
        self.assertEqual(tcp.read_line(), "second")

    def test_closed_by_server(self):
        for name, method_name, sent, received in [
            ("no message", "read_line", b"", None),
            ("incomplete message", "read_line", b"+7776FU", None),
            ("after a message", "read_line", b"#CHUDAN\n", "#CHUDAN"),
            ("game summary", "wait_match", b"BEGIN Game_Summary\n", None),
            ("resignation", "resign", b"", None),
        ]:
            with self.subTest(name):
                client, server = socket.socketpair()
                self.addCleanup(client.close)
                self.addCleanup(server.close)
                client.settimeout(5)
                tcp = CSA.TCPProtocol()
                tcp.socket = client
                tcp.recv_buf = ""
                server.sendall(sent)
                # Close only the sending side, so that the client can still write.
                server.shutdown(socket.SHUT_WR)

                if received is not None:
                    self.assertEqual(tcp.read_line(), received)
                # Fail instead of waiting forever.
                with patch.object(CSA.time, "sleep", side_effect=AssertionError("Waiting for a closed connection")):
                    with self.assertRaises(ConnectionError):
                        getattr(tcp, method_name)()
                    with self.assertRaises(ConnectionError):
                        tcp.wait_match(block=False)

    def test_non_blocking(self):
        client, server = socket.socketpair()
        self.addCleanup(client.close)
        self.addCleanup(server.close)
        # Fail by the timeout instead of waiting forever.
        client.settimeout(1)
        tcp = CSA.TCPProtocol()
        tcp.socket = client
        tcp.recv_buf = ""
        board = shogi.Board()

        with self.subTest("nothing has arrived"):
            self.assertIsNone(tcp.read_line(block=False))
            self.assertIsNone(tcp.wait_match(block=False))
            self.assertIsNone(tcp.wait_server_message(board, block=False))

        with self.subTest("a message arrives in parts"):
            server.sendall(b"+7776")
            self.assertIsNone(tcp.wait_server_message(board, block=False))
            server.sendall(b"FU,T1\n")
            self.assertEqual(tcp.wait_server_message(board, block=False), (shogi.BLACK, "7g7f", 1.0, None))

        with self.subTest("only a response to ping has arrived"):
            server.sendall(b"\n")
            self.assertIsNone(tcp.read_line(block=False))

        with self.subTest("game summary"):
            server.sendall(TEST_SUMMARY_STR.encode("utf-8"))
            self.assertEqual(tcp.wait_match(block=False)["summary"], TEST_SUMMARY)
            self.assertIsNone(tcp.wait_match(block=False))

    def test_connect(self):
        addresses = [
            (socket.AF_INET6, socket.SOCK_STREAM, 0, "", ("::1", 4081, 0, 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", 4081)),
        ]
        with patch.object(CSA.socket, "getaddrinfo", return_value=addresses):
            with self.subTest("fall back to the next address"):
                refused, connected = Mock(), Mock()
                refused.connect.side_effect = ConnectionRefusedError()
                tcp = CSA.TCPProtocol()
                with patch.object(CSA.socket, "socket", side_effect=[refused, connected]):
                    tcp.connect("localhost", 4081)
                self.assertIs(tcp.socket, connected)
                refused.close.assert_called_once_with()
                connected.connect.assert_called_once_with(("127.0.0.1", 4081))

            with self.subTest("all addresses fail"):
                refused = Mock()
                refused.connect.side_effect = ConnectionRefusedError()
                with patch.object(CSA.socket, "socket", return_value=refused):
                    with self.assertRaises(OSError):
                        CSA.TCPProtocol().connect("localhost", 4081)


if __name__ == "__main__":
    unittest.main()
