"""
GTSAM Copyright 2010-2027, Georgia Tech Research Corporation,
Atlanta, Georgia 30332-0415
All Rights Reserved

See LICENSE for the license information

Tests for C++ containers that Python code uses like its own.
"""

# pylint: disable=import-error, wrong-import-position

import os.path as osp
import sys
import tempfile
import unittest

sys.path.append(osp.dirname(osp.dirname(osp.abspath(__file__))))

from compile_module import compile_module


class TestContainers(unittest.TestCase):
    """Compiles a module with containers, and uses them in Python."""

    @classmethod
    def setUpClass(cls):
        # pylint: disable=consider-using-with
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        cls.module = compile_module('containers.i', folder.name).containers

    def test_set(self):
        """`in` uses the fast search of the set, here with its own order."""
        names = self.module.Names()
        names.insert('Ann')
        self.assertEqual((len(names), list(names)), (1, ['Ann']))
        self.assertIn('ann', names)
        self.assertNotIn('Bob', names)

    def test_list(self):
        """Both also work for a container without size() and find()."""
        stack = self.module.Stack()
        for number in (1, 2, 3):
            stack.push_front(number)
        self.assertEqual((len(stack), list(stack)), (3, [3, 2, 1]))
        self.assertIn(1, stack)
        self.assertNotIn(4, stack)


if __name__ == '__main__':
    unittest.main()
