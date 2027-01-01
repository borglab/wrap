"""
GTSAM Copyright 2010-2027, Georgia Tech Research Corporation,
Atlanta, Georgia 30332-0415
All Rights Reserved

See LICENSE for the license information

Tests for the docstrings in Python. `docstrings_xml` contains what Doxygen
1.9.8 writes for `docstrings.h`, without the parts that the wrapper ignores.
"""

# pylint: disable=import-error, wrong-import-position

import os.path as osp
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.append(osp.dirname(osp.dirname(osp.abspath(__file__))))

from compile_module import compile_module


def overloads(function):
    """Returns the text of each overload, without its signature."""
    signature = rf'(?m)^(?:\d+\. )?{function.__name__}\(.*\) -> .*$'
    return [
        text.strip() for text in re.split(signature, function.__doc__)[1:]
    ]


class TestDocstrings(unittest.TestCase):
    """Compiles a module with docstrings, and reads them in Python."""

    @classmethod
    def setUpClass(cls):
        # pylint: disable=consider-using-with
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        xml_source = Path(__file__).parent / 'fixtures' / 'docstrings_xml'
        cls.module = compile_module('docstrings.i',
                                    folder.name,
                                    xml_source=str(xml_source)).shapes

    def test_overloads(self):
        """The types of the arguments select the text."""
        self.assertEqual(overloads(self.module.IntBox.set),
                         ['Set the size.', 'Set the size to the largest one.'])
        self.assertEqual(overloads(self.module.IntBox.equals),
                         ['Compare the sizes.'])

    def test_parameters(self):
        """The text only has the parameters, and the names, of Python."""
        self.assertEqual(overloads(self.module.IntBox.scaled), [
            'Multiply the size by a fraction.\n\n'
            'Args:\nratio: Any fraction.\n\n'
            'Returns: the new size'
        ])

    def test_base(self):
        """The base class can be a template parameter."""
        self.assertEqual(overloads(self.module.IntBox.scaledWeight),
                         ['Multiply the weight.'])

    def test_specialization(self):
        """The template itself is only declared."""
        self.assertEqual(overloads(self.module.StackVectorint.count),
                         ['Count the boxes.'])


if __name__ == '__main__':
    unittest.main()
