import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from import_craft_order import ingredient_order

class OrderTests(unittest.TestCase):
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
