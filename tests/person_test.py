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

from shogi import Person


class NameTestCase(unittest.TestCase):
    def test_is_professional(self):
        result = Person.Name.is_professional("羽生　善治 名人・棋聖・王位・王座")
        self.assertTrue(result)
        self.assertFalse(Person.Name.is_professional("清水市代"))

    def test_is_ladies_professional(self):
        self.assertTrue(Person.Name.is_ladies_professional("清水　市代 女流名人"))
        self.assertFalse(Person.Name.is_ladies_professional("羽生善治"))

    def test_normalize_ladies_professional_rank(self):
        for rank in ["女流六段", "女流初段", "女流二段", "女流1級", "女流２級"]:
            with self.subTest(rank):
                self.assertEqual(Person.Name.normalize("清水　市代 " + rank), "清水市代")
                self.assertTrue(Person.Name.is_ladies_professional("清水市代" + rank))

    def test_normalize_none(self):
        self.assertIsNone(Person.Name.normalize(None))
