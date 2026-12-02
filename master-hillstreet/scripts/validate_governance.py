#!/usr/bin/env python3
"""Static validation for Hong Kong-first project governance; no cloud calls."""
import argparse
import json
import re
from pathlib import Path

NAME=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*-hk-(?:prod|stage|dev)-[a-z0-9]+(?:-[a-z0-9]+)*$')
PROHIBITED=('secret','password','token','api_key','private_key','credential','dsn')

def validate(projects, policy):
    errors=[]
    if not isinstance(projects,dict) or not isinstance(policy,dict):return ['Both manifests must be JSON objects']
    for obj,label,expected in [(projects,'projects','hillstreet.multi-project-governance/v1'),(policy,'policy','hillstreet.agent-safety-policy/v1')]:
        if obj.get('schema')!=expected:errors.append(f'{label}: unexpected schema')
        if obj.get('parent')!='master-hillstreet':errors.append(f'{label}: invalid parent')
    if projects.get('default_language')!='en' or projects.get('default_country')!='Hong Kong SAR':errors.append('English and Hong Kong required')
    if projects.get('default_region',{}).get('tencent')!='ap-hongkong' or projects.get('default_region',{}).get('cos')!='ap-hongkong':errors.append('Hong Kong Tencent/COS region required')
    if projects.get('existing_region_policy')!='preserve-and-audit':errors.append('Legacy resource preservation required')
    if projects.get('scope')!='catalog-and-control-plan-only':errors.append('No active deployments permitted in catalog')
    seen_project=set();seen_queue=set();seen_workspace=set();names=set()
    records=projects.get('projects')
    if not isinstance(records,list) or len(records)!=9:errors.append('Exactly nine mapped project records required');records=records if isinstance(records,list) else []
    for p in records:
        if not isinstance(p,dict):errors.append('Project must be an object');continue
        slug=p.get('slug');name=p.get('logical_name')
        if slug in seen_project:errors.append('Duplicate project')
        seen_project.add(slug)
        if not isinstance(name,str) or not NAME.fullmatch(name) or not name.startswith(str(slug)+'-hk-'):errors.append('Invalid logical resource name')
        if name in names:errors.append('Duplicate logical resource name')
        names.add(name)
        if p.get('repository')!='hillstreet-ph/'+str(slug):errors.append('Unexpected GitHub repository mapping')
        if 'sentry_slug' not in p or p['sentry_slug'] not in (slug, None):errors.append('Sentry mapping mismatch')
        runner=p.get('runner',{})
        if not isinstance(runner,dict):errors.append('Missing runner mapping');continue
        queue=runner.get('queue');workspace=runner.get('workspace')
        if queue!=slug or not isinstance(workspace,str) or workspace!='/data/project-runners/'+str(slug):errors.append('Runner path/queue mismatch')
        if queue in seen_queue or workspace in seen_workspace:errors.append('Non-isolated runner namespace')
        seen_queue.add(queue);seen_workspace.add(workspace)
        if runner.get('enabled') is not False:errors.append('Live project runner cannot be activated from planning manifest')
    if policy.get('mode')!='design-only':errors.append('Policy must stay design-only')
    for section,key,expected in [('isolation','project_specific_queues',True),('isolation','project_specific_workspaces',True),('isolation','project_specific_secrets_required',True),('isolation','untrusted_pr_secrets_allowed',False),('isolation','shared_docker_socket_allowed',False),('release','auto_merge_unreviewed',False),('release','auto_deploy',False),('release','tests_required',True),('release','rollback_required',True),('models','paid_fallback_enabled',False),('models','max_unapproved_spend_usd',0),('models','provider_account_creation_automated',False),('infrastructure','allow_paid_kubernetes_provisioning',False),('infrastructure','allow_new_paid_services',False),('infrastructure','allow_unverified_cloud_region_migration',False),('infrastructure','tencent_target_region','ap-hongkong'),('infrastructure','preserve_singapore_resources',True)]:
        value=policy.get(section,{})
        if not isinstance(value,dict) or value.get(key)!=expected:errors.append(f'Unsafe or missing policy: {section}.{key}')
    for k,v in policy.get('status',{}).items():
        if v is not False:errors.append(f'Unverified completion flag: {k}')
    def scan(obj,path=''):
        if isinstance(obj,dict):
            for k,v in obj.items():
                key=k.lower().replace('-','_')
                if any(word in key for word in PROHIBITED):
                    if not (path=='policy.isolation' and key=='project_specific_secrets_required') and not (path=='policy.isolation' and key=='untrusted_pr_secrets_allowed'):
                        errors.append(f'Credential-like manifest property: {path}.{k}')
                scan(v,(path+'.' if path else '')+k)
        elif isinstance(obj,list):
            for i,v in enumerate(obj):scan(v,f'{path}[{i}]')
    scan(projects,'projects');scan(policy,'policy')
    return errors

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('projects',type=Path)
    ap.add_argument('policy',type=Path)
    args=ap.parse_args()
    problems=validate(json.loads(args.projects.read_text()),json.loads(args.policy.read_text()))
    for p in problems:print('FAIL',p)
    if not problems:print('PASS Hong Kong-first governance / nine isolated project namespaces')
    return bool(problems)
if __name__=='__main__':raise SystemExit(main())
