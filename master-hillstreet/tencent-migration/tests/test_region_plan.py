import copy, json, pathlib, sys, unittest
BASE=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
from validate_region_plan import validate

class RegionPlanTests(unittest.TestCase):
    def setUp(self):
        self.plan=json.loads((BASE/'config/region-migration.json').read_text())
    def test_valid(self): self.assertEqual(validate(self.plan),[])
    def test_requires_hongkong(self):
        p=copy.deepcopy(self.plan);p['destination_region']='ap-singapore';self.assertTrue(validate(p))
    def test_no_automatic_deletion(self):
        p=copy.deepcopy(self.plan);p['controls']['enable_automatic_deletion']=True;self.assertTrue(validate(p))
    def test_no_unapproved_egress(self):
        p=copy.deepcopy(self.plan);p['controls']['allow_unapproved_network_egress']=True;self.assertTrue(validate(p))
    def test_no_paid_resource(self):
        p=copy.deepcopy(self.plan);p['controls']['allow_new_paid_resources']=True;self.assertTrue(validate(p))
    def test_no_live_transfer(self):
        p=copy.deepcopy(self.plan);p['controls']['enable_transfer']=True;self.assertTrue(validate(p))
    def test_no_early_cutover(self):
        p=copy.deepcopy(self.plan);p['controls']['enable_region_cutover']=True;self.assertTrue(validate(p))
    def test_no_early_deletion_eligible(self):
        p=copy.deepcopy(self.plan);p['resources'][0]['deletion_eligible']=True;self.assertTrue(validate(p))
    def test_reject_duplicate_alias(self):
        p=copy.deepcopy(self.plan);p['resources'][0]['alias']=p['resources'][1]['alias'];self.assertTrue(validate(p))
    def test_reject_secret_field(self):
        p=copy.deepcopy(self.plan);p['secret_key']='fake';self.assertTrue(validate(p))
    def test_require_backups(self):
        p=copy.deepcopy(self.plan);p['controls']['retain_source_until_verified_restore']=False;self.assertTrue(validate(p))
    def test_destination_not_fake_verified(self):
        p=copy.deepcopy(self.plan);p['resources'][0]['destination_verified']=True;self.assertTrue(validate(p))
if __name__=='__main__':unittest.main()
