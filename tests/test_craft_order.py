import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from import_craft_order import ingredient_order, supplemental_orders
import json

class OrderTests(unittest.TestCase):
    def test_supplemental_variant_validation(self):
        root=Path(__file__).resolve().parents[1]
        recipes=json.loads((root/'data/cooking.json').read_text(encoding='utf-8'))['recipes']
        refs=json.loads((root/'data/craft_order_extra.json').read_text(encoding='utf-8'))
        self.assertEqual(supplemental_orders(recipes,refs),{'3d6b8e4e83d5':[3,1,4,2,5,6]})
        refs[0]['ingredients'][0]='San d\'Orian Flour'
        with self.assertRaises(ValueError):supplemental_orders(recipes,refs)
    def test_explicit_alias_and_duplicate_allocation(self):
        self.assertEqual(ingredient_order(["San d'Orian Flour",'Salt'],['Salt',"San d'Or. Flour"]),[2,1])
        self.assertEqual(ingredient_order(
            ['Black Bread','Apple Vinegar','La Theine Cabbage'],
            ['Apple Vinegar','Black Bread','La Theine Cbg.']),[2,1,3])
        self.assertEqual(ingredient_order(
            ['La Theine Cabbage','Salt','La Theine Cabbage'],
            ['La Theine Cbg.','La Theine Cbg.','Salt']),[1,3,2])

    def test_different_items_or_quantities_still_rejected(self):
        self.assertIsNone(ingredient_order(['La Theine Cabbage'],['La Theine Millet']))
        self.assertIsNone(ingredient_order(['La Theine Cabbage'],['La Theine Cbg.']*2))
        self.assertIsNone(ingredient_order(['La Theine Cabbage'],['La Theine Cbg']))
