import unittest
from release import group_builds, name, table


class ReleaseTests(unittest.TestCase):
    def test_single_shared_file(self):
        mapping = group_builds({'fr170m': b'A', 'fr170': b'A', 'fr970': b'A'})
        self.assertEqual(set(mapping.values()), {name + '.prg'})

    def test_multiple_groups(self):
        devices = {'fr170m': 'Music', 'fr170': 'Base', 'epix2': 'Epix', 'fr965': '965'}
        builds = dict(zip(devices, (b'A', b'A', b'B', b'B')))
        mapping = group_builds(builds)
        self.assertEqual(mapping['fr170m'], mapping['fr170'])
        self.assertEqual(mapping['epix2'], mapping['fr965'])
        self.assertNotEqual(mapping['fr170'], mapping['epix2'])
        self.assertEqual(mapping, group_builds(dict(reversed(list(builds.items())))))
        for code, label in devices.items():
            self.assertIn(f'| {label} | `{code}` | `{mapping[code]}` |', table(devices, mapping))

    def test_empty_binary(self):
        with self.assertRaises(ValueError):
            group_builds({'fr170': b''})


if __name__ == '__main__':
    unittest.main()
