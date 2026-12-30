"""Regression checks for the exact REMEDIATE-014 exception set."""

from pathlib import Path
import re
import unittest
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
EXPIRY = '2027-01-28Z'


class SuppressionScopeTest(unittest.TestCase):
    def rules(self, name, selector):
        root = ElementTree.parse(HERE / name).getroot()
        result = {}
        for rule in root:
            self.assertEqual({'until': EXPIRY}, rule.attrib)
            self.assertEqual(['notes', selector, 'cve'],
                             [tag.tag.split('}')[-1] for tag in rule])
            self.assertIn('AWM-014', rule[0].text)
            self.assertNotIn(rule[1].text, result)
            result[rule[1].text] = rule[2].text
        return result

    def test_exact_product_mismatches(self):
        self.assertEqual({
            '8631c327dc160d55a8051a45fd318011be48b3c8': 'CVE-2022-31691',
            '7fdfe4b4de70b7e6d81c054572e862121aa1603a': 'CVE-2026-53914',
            '3dde5b4075cd7963afd0b0b2835627f40abc1149': 'CVE-2026-53914',
            'd2b2336d493d2d3a8047c826cb27606f67029da8': 'CVE-2026-53914',
        }, self.rules('product-mismatches.xml', 'sha1'))

    def test_embedded_rules_match_only_verified_parent_jar_and_pom(self):
        rules = self.rules('detekt-mismatches.xml', 'filePath')
        self.assertCountEqual(['CVE-2024-7254', 'CVE-2023-26464'], rules.values())
        cases = [
            ('implementation', '133fab3c167445f9a7d7fe89f9bd88c8d941c10c',
             'com.google.protobuf/protobuf-java', 'CVE-2024-7254'),
            ('intellij-implementation-components', 'be084b092494ee6a2034c544b64ab0191546c37f',
             'log4j/log4j', 'CVE-2023-26464'),
        ]
        for suffix, digest, library, cve in cases:
            artifact = 'kotlin-analysis-api-' + suffix
            path = (f'/cache/org.jetbrains.kotlin/{artifact}/2.5.0/{digest}/'
                    f'{artifact}-2.5.0.jar/META-INF/maven/{library}/pom.xml')
            self.assertEqual([cve], [v for k, v in rules.items() if re.fullmatch(k, path)])
            for other in (path.replace(digest, '0' * 40), path.replace('2.5.0', '2.5.1'),
                          path.replace(library, 'other/component'), path + '.old'):
                self.assertFalse(any(re.fullmatch(k, other) for k in rules))


if __name__ == '__main__':
    unittest.main()
