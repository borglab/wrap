"""Private, per-extension Boost registrations from a single interface."""
from pathlib import Path
import unittest

from gtwrap.pybind_wrapper import PybindWrapper


class TestBoostExports(unittest.TestCase):
    template = Path(__file__).with_name('pybind_wrapper.tpl').read_text()
    interface = """
namespace example {
namespace model {
class A { void serialize() const; };
class B { void serializable() const; };
class Ignored { void serializable() const; };
class Plain {};
namespace nested {
template<T, U> class Pair {};
@serializable typedef example::model::nested::Pair<int, double> IntDouble;
}
}
namespace models {
class Other { void serializable() const; };
}
}
"""

    def generate(self, namespace):
        wrapper = PybindWrapper('example', [''], use_boost_serialization=True,
                                ignore_classes=['example::model::Ignored'],
                                module_template=self.template,
                                boost_export_namespace=namespace)
        code = wrapper.wrap_file(self.interface, 'model', source_name='model.i')
        return code, wrapper.boost_headers

    def test_split(self):
        code, headers = self.generate('example::model')
        keys = headers['model_boost_keys.h']
        impl = headers['model_boost_implement.h']
        self.assertIn('#include "model_boost_implement.h"', code)
        self.assertIn('#include "model_boost_keys.h"', impl)
        self.assertIn('BOOST_CLASS_EXPORT(example::models::Other)', code)
        self.assertNotIn('BOOST_CLASS_EXPORT(example::model::', code)
        self.assertEqual(keys.count('BOOST_CLASS_EXPORT_KEY('), 3)
        self.assertEqual(impl.count('BOOST_CLASS_EXPORT_IMPLEMENT('), 3)
        legacy, no_headers = self.generate(None)
        self.assertFalse(no_headers)
        for name in ('example::model::A', 'example::model::B',
                     'examplemodelnestedPairintdouble'):
            self.assertIn(f'BOOST_CLASS_EXPORT({name})', legacy)
            self.assertIn(f'BOOST_CLASS_EXPORT_KEY({name})', keys)
            self.assertIn(f'BOOST_CLASS_EXPORT_IMPLEMENT({name})', impl)
        alias = next(line for line in legacy.splitlines()
                     if line.startswith('typedef ') and 'Pairintdouble' in line)
        self.assertIn(alias, keys)

    def test_selection_errors(self):
        with self.assertRaisesRegex(ValueError, 'No serializable classes'):
            self.generate('example::missing')
        with self.assertRaisesRegex(ValueError, 'namespace'):
            self.generate('example::')
        with self.assertRaisesRegex(ValueError, 'serialization enabled'):
            PybindWrapper('example', boost_export_namespace='example')
