import copy, json, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_governance import validate
class GovernanceTests(unittest.TestCase):
 def setUp(self):
  self.catalog=json.loads((ROOT/'config/projects.json').read_text())
  self.policy=json.loads((ROOT/'config/agent-policy.json').read_text())
 def test_valid_manifest(self):self.assertEqual(validate(self.catalog,self.policy),[])
 def test_no_shared_runner_queue(self):
  x=copy.deepcopy(self.catalog);x['projects'][1]['runner']['queue']=x['projects'][0]['runner']['queue'];self.assertTrue(validate(x,self.policy))
 def test_no_duplicate_project(self):
  x=copy.deepcopy(self.catalog);x['projects'][1]['slug']=x['projects'][0]['slug'];self.assertTrue(validate(x,self.policy))
 def test_hongkong_required(self):
  x=copy.deepcopy(self.catalog);x['default_region']['tencent']='ap-singapore';self.assertTrue(validate(x,self.policy))
 def test_legacy_singapore_preserved(self):
  x=copy.deepcopy(self.catalog);x['existing_region_policy']='relocate-now';self.assertTrue(validate(x,self.policy))
 def test_reject_automatic_deployment(self):
  x=copy.deepcopy(self.policy);x['release']['auto_deploy']=True;self.assertTrue(validate(self.catalog,x))
 def test_reject_auto_merge_without_checks(self):
  x=copy.deepcopy(self.policy);x['release']['auto_merge_unreviewed']=True;self.assertTrue(validate(self.catalog,x))
 def test_reject_unapproved_paid_fallback(self):
  x=copy.deepcopy(self.policy);x['models']['paid_fallback_enabled']=True;self.assertTrue(validate(self.catalog,x))
 def test_reject_new_paid_cluster(self):
  x=copy.deepcopy(self.policy);x['infrastructure']['allow_paid_kubernetes_provisioning']=True;self.assertTrue(validate(self.catalog,x))
 def test_reject_live_runner_from_planning_only(self):
  x=copy.deepcopy(self.catalog);x['projects'][0]['runner']['enabled']=True;self.assertTrue(validate(x,self.policy))
 def test_credential_field_forbidden(self):
  x=copy.deepcopy(self.catalog);x['projects'][0]['api_key']='fake';self.assertTrue(validate(x,self.policy))
 def test_hk_resource_names(self):
  x=copy.deepcopy(self.catalog);x['projects'][0]['logical_name']='OPEN_BOX_hk_prod';self.assertTrue(validate(x,self.policy))
if __name__=='__main__':unittest.main()
