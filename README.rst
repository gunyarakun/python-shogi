python-shogi: a pure Python shogi library
=========================================

.. image:: https://coveralls.io/repos/gunyarakun/python-shogi/badge.svg
    :target: https://coveralls.io/r/gunyarakun/python-shogi

.. image:: https://badge.fury.io/py/python-shogi.svg
    :target: https://pypi.python.org/pypi/python-shogi

.. image:: https://github.com/gunyarakun/python-shogi/actions/workflows/pythonpackage.yml/badge.svg
    :target: https://github.com/gunyarakun/python-shogi/actions/workflows/pythonpackage.yml
    
.. image:: https://github.com/gunyarakun/python-shogi/actions/workflows/codeql-analysis.yml/badge.svg
    :target: https://github.com/gunyarakun/python-shogi/actions/workflows/codeql-analysis.yml    

Introduction
------------

This is the module for shogi written in Pure Python. It's based on python-chess `commit <https://github.com/niklasf/python-chess/commit/6203406259504cddf6f271e6a7b1e04ba0c96165>`__


This is the scholars mate in python-shogi:

.. code:: python

    >>> import shogi

    >>> board = shogi.Board()

    >>> board.push(shogi.Move.from_usi('7g7f'))

    >>> board.push_usi('3c3d')
    Move.from_usi('3c3d')
    >>> board.push_usi('8h2b+')
    Move.from_usi('8h2b+')
    >>> board.push_usi('4a5b')
    Move.from_usi('4a5b')
    >>> board.push_usi('B*4b')
    Move.from_usi('B*4b')
    >>> board.push_usi('5a4a')
    Move.from_usi('5a4a')
    >>> board.push_usi('2b3a')
    Move.from_usi('2b3a')
    >>> board.is_checkmate()
    True

Features
--------

* Supports Python 3.7+.

* Supports standard shogi (hon shogi)

* Legal move generator and move validation.

  .. code:: python

      >>> shogi.Move.from_usi("5i5a") in board.legal_moves
      False

* Make and unmake moves.

  .. code:: python

      >>> last_move = board.pop() # Unmake last move
      >>> last_move
      Move.from_usi('2b3a')

      >>> board.push(last_move) # Restore

* Show a simple ASCII board.

  .. code:: python

      >>> print(board)
       l  n  s  g  .  k +B  n  l
       .  r  .  .  g  B  .  .  .
       p  p  p  p  p  p  .  p  p
       .  .  .  .  .  .  p  .  .
       .  .  .  .  .  .  .  .  .
       .  .  P  .  .  .  .  .  .
       P  P  .  P  P  P  P  P  P
       .  .  .  .  .  .  .  R  .
       L  N  S  G  K  G  S  N  L
      <BLANKLINE>
       S*1

* Show a KIF style board.

  .. code:: python

      >>> print(board.kif_str())
      後手の持駒：
        ９ ８ ７ ６ ５ ４ ３ ２ １
      +---------------------------+
      |v香v桂v銀v金 ・v玉 馬v桂v香|一
      | ・v飛 ・ ・v金 角 ・ ・ ・|二
      |v歩v歩v歩v歩v歩v歩 ・v歩v歩|三
      | ・ ・ ・ ・ ・ ・v歩 ・ ・|四
      | ・ ・ ・ ・ ・ ・ ・ ・ ・|五
      | ・ ・ 歩 ・ ・ ・ ・ ・ ・|六
      | 歩 歩 ・ 歩 歩 歩 歩 歩 歩|七
      | ・ ・ ・ ・ ・ ・ ・ 飛 ・|八
      | 香 桂 銀 金 玉 金 銀 桂 香|九
      +---------------------------+
      先手の持駒：　銀

* Detects checkmates, stalemates.

  .. code:: python

      >>> board.is_stalemate()
      False
      >>> board.is_game_over()
      True

* Detects repetitions. Has a half move clock.

  .. code:: python

      >>> board.is_fourfold_repetition()
      False
      >>> board.move_number
      8

* Detects checks and attacks.

  .. code:: python

      >>> board.is_check()
      True
      >>> board.is_attacked_by(shogi.BLACK, shogi.A4)
      True
      >>> attackers = board.attackers(shogi.BLACK, shogi.H5)
      >>> attackers
      SquareSet(0b111000010000000000000000000000000000000000000000000000000000000000000000000000)
      >>> shogi.H2 in attackers
      True
      >>> print(attackers)
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . . .
      . . . . . . . 1 .
      . . . 1 1 1 . . .

* Parses and creates USI representation of moves.

  .. code:: python

      >>> board = shogi.Board()
      >>> shogi.Move(shogi.E2, shogi.E4).usi()
      '2e4e'

* Parses and creates SFENs

  .. code:: python

      >>> board.sfen()
      'lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1'
      >>> board.piece_at(shogi.I5)
      Piece.from_symbol('K')

* Read KIFs.

  .. code:: python

      >>> import shogi.KIF

      >>> kif = shogi.KIF.Parser.parse_file('data/games/habu-fujii-2006.kif')[0]

      >>> kif['names'][shogi.BLACK]
      '羽生善治'
      >>> kif['names'][shogi.WHITE]
      '藤井猛'
      >>> kif['moves'] # doctest: +ELLIPSIS, +NORMALIZE_WHITESPACE
      ['7g7f',
       '3c3d',
       ...,
       '9a9b',
       '7a7b+']
      >>> kif['win']
      'b'
      >>> kif['headers']['棋戦'] # headers are in Japanese as they are written in the file
      '順位戦'
      >>> kif['headers'].get('場所')
      '東京「将棋会館」'

* Export to KIFs.

  .. code:: python

      >>> import shogi
      >>> import shogi.KIF

      >>> board = shogi.Board()
      >>> shogi.KIF.Exporter.kif_move_from('7g7f', board)
      '７六歩(77)'

      >>> sfen_summary = {'moves': ['7g7f', '3c3d'], 'sfen': 'lnsgkgsnl/1r5b1/ppppppppp/9/9/9/PPPPPPPPP/1B5R1/LNSGKGSNL b - 1', 'names': ['羽生善治', '藤井猛'], 'win': 'w'}
      >>> print(shogi.KIF.Exporter.kif(sfen_summary)) # doctest: +NORMALIZE_WHITESPACE
      開始日時：
      終了日時：
      手合割：平手
      先手：羽生善治
      後手：藤井猛
      手数----指手---------消費時間--
      1 ７六歩(77)
      2 ３四歩(33)
      3 投了
      まで2手で後手の勝ち

* Read CSAs with evaluation values, principal variations, the number of nodes and comments for each move. They are
  written by floodgate, and defined in `CSA V3.0 <http://www2.computer-shogi.org/protocol/record_v3.html>`_.

  .. code:: python

      >>> import shogi.CSA

      >>> csa = shogi.CSA.Parser.parse_str("""PI
      ... +
      ... +2726FU
      ... '** 30 -8384FU +2625FU #1234
      ... -8384FU
      ... '*comment
      ... %TORYO""")[0]

      >>> csa['moves']
      ['2g2f', '8c8d']
      >>> csa['values'] # positive if black is better
      [[30], []]
      >>> csa['pvs']
      [[['8c8d', '2f2e']], []]
      >>> csa['nodes']
      [[1234], []]
      >>> csa['comments']
      [[], ["'*comment"]]

* Communicate with a CSA protocol.

  Please see `random_csa_tcp_match <https://github.com/gunyarakun/python-shogi/blob/master/scripts/random_csa_tcp_match>`_.

* Parse professional shogi players' name

      >>> import shogi.Person

      >>> shogi.Person.Name.is_professional('羽生　善治 名人・棋聖・王位・王座')
      True

Performance
-----------
python-shogi is not intended to be used by serious shogi engines where
performance is critical. The goal is rather to create a simple and relatively
highlevel library.

You can install the `gmpy2 <https://pypi.org/project/gmpy2>`__ or `gmpy <https://pypi.org/project/gmpy>`__ modules
in order to get a slight performance boost on basic operations like bit scans
and population counts.

python-shogi will only ever import very basic general (non-shogi-related)
operations from native libraries. All logic is pure Python. There will always
be pure Python fallbacks.

Installing
----------

* With pip:

  ::

      pip install python-shogi

Developing
----------

This project uses `uv <https://docs.astral.sh/uv/>`__ to manage the development environment.
The library supports Python 3.7+, but the development tools require Python 3.11+.
uv downloads a suitable version of Python if you don't have one.

Set up the environment and the Git hooks:

::

  make install

Run the tests:

::

  make test

  # Print lines from the standard output
  uv run pytest -s

  # Run a single test file
  uv run pytest tests/board_test.py

  # Use a specific version of Python
  uv run --isolated --python 3.12 pytest

Format and lint the code with `Ruff <https://docs.astral.sh/ruff/>`__:

::

  make format
  make lint

Run a sample script:

::

  uv run scripts/random_self_match

How to release
--------------

Update the version in ``pyproject.toml`` and ``uv.lock``:

::

  uv version --bump patch  # or minor, major

Commit the change, tag it and push them:

::

  git commit -m "v$(uv version --short)" pyproject.toml uv.lock
  git tag -a "v$(uv version --short)" -m "v$(uv version --short)"
  git push origin master "v$(uv version --short)"

Build and upload the package. The API tokens are passed to ``uv publish``:

::

  UV_PUBLISH_TOKEN="Test PyPI API Token" make test-upload
  UV_PUBLISH_TOKEN="PyPI API Token" make upload

ToDo
----

- Support board.generate_attacks() and use it in board.is_attacked_by() and board.attacker_mask().

- Remove rotated bitboards and support `Shatranj-style direct lookup
  <http://arxiv.org/pdf/0704.3773.pdf>`_ like recent python-chess.

- Support %MATTA etc. in CSA TCP Protocol.

- Support board.is_pinned() and board.pin().
