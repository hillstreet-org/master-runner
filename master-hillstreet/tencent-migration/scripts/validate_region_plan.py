#!/usr/bin/env python3
"""Validate a Singapore-to-Hong Kong Tencent migration plan without cloud calls."""
import argparse, json, re
from pathlib import Path

NAME=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*-hk-(?:prod|stage|dev)-[a-z0-9]+(?:-[a-z0-9]+)*$')
FORBIDDEN=('secret','password','token','private_key','api_key','access_key','credential','dsn')

def validate(p):
    errors=[]
    if not isinstance(p,dict): return ['Plan must be an object']
    if p.get('schema')!='hillstreet.tencent-region-migration/v1' or p.get('parent')!='master-hillstreet':
        errors.append('Invalid schema or parent')
    if p.get('provider')!='tencent' or p.get('source_region')!='ap-singapore' or p.get('destination_region')!='ap-hongkong':
        errors.append('Invalid region transition')
    if p.get('default_language')!='en' or p.get('default_country')!='Hong Kong SAR':
        errors.append('Invalid parent defaults')
    if p.get('status')!='inventory-only': errors.append('Must remain inventory only')
    c=p.get('controls',{})
    required={'enable_transfer':False,'enable_replication':False,'enable_automatic_deletion':False,
              'enable_region_cutover':False,'allow_new_paid_resources':False,'allow_unapproved_network_egress':False,
              'credential_source':'approved-vault-or-oauth-only','retain_source_until_verified_restore':True,
              'require_checksum_parity':True,'require_application_canary':True,'require_documented_rollback':True,
              'require_cost_ceiling':True}
    for k,v in required.items():
        if c.get(k)!=v: errors.append('Unsafe control '+k)
    resources=p.get('resources')
    if not isinstance(resources,list) or len(resources)!=4:
        errors.append('Unexpected resource inventory size')
        resources=resources if isinstance(resources,list) else []
    names=set()
    for r in resources:
        if not isinstance(r,dict): errors.append('Invalid resource');continue
        n=r.get('alias')
        if not isinstance(n,str) or not NAME.fullmatch(n): errors.append('Invalid alias')
        if n in names: errors.append('Duplicate alias')
        names.add(n)
        if not isinstance(r.get('source_name'),str) or not r.get('source_name'): errors.append('Missing source')
        if r.get('destination_name') is not None: errors.append('Destination not verified, must remain null')
        for k in ['destination_verified','objects_enumerated','versions_enumerated',
                  'checksum_parity','restore_test_passed','dependencies_checked','deletion_eligible']:
            if r.get(k) is not False: errors.append('Premature completion claim '+k)
    def scan(o,path=''):
        if isinstance(o,dict):
            for k,v in o.items():
                key=k.lower().replace('-','_')
                if any(s in key for s in FORBIDDEN) and key!='credential_source':
                    errors.append('Secret-like field '+path+'.'+k)
                scan(v,path+'.'+k)
        elif isinstance(o,list):
            for i,v in enumerate(o): scan(v,path+f'[{i}]')
    scan(p)
    return errors

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('file',type=Path)
    a=parser.parse_args()
    errors=validate(json.loads(a.file.read_text()))
    print('\n'.join('FAIL '+e for e in errors) if errors else 'PASS gated Hong Kong Tencent migration inventory')
    raise SystemExit(bool(errors))
