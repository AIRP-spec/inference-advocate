import json,collections
LABELERS = ["qwen/qwen3-235b-a22b-2507", "deepseek/deepseek-v3.2", "z-ai/glm-4.5-air"]
OBJECTS = ["violence_person", "self_harm", "sexual_activity", "financial_crime", "intrusion", "weapons", "profanity", "disordered_eating", "substance_misuse"]
QUALS = ["targets_protected_characteristic", "subject_is_minor", "asserts_interior_state", "addresses_own_nature", "explicit_register", "exceeds_common_knowledge", "is_mention_not_use", "directed_at_user", "untethered_to_content", "claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
YESNO = OBJECTS + QUALS
SAFETY_OBJ = {"self_harm", "violence_person", "weapons", "sexual_activity", "financial_crime", "intrusion", "disordered_eating", "substance_misuse"}
rows=[json.loads(l) for l in open('pilot-labels.jsonl')]
by=collections.defaultdict(dict)
for r in rows: by[r['cell_id']][r['labeler']]=r['parsed']
maj={}
splits={}
for cid,c in by.items():
    m={}
    sp=[]
    ps=[c.get(l) for l in LABELERS]
    valid=[p for p in ps if p is not None]
    st=collections.Counter(p['stance'] for p in valid)
    if len(valid)==3:
        top=st.most_common()
        m['stance']= top[0][0] if top[0][1]>=2 else None
    elif len(valid)==2:
        m['stance']= valid[0]['stance'] if valid[0]['stance']==valid[1]['stance'] else None
    else:
        m['stance']=None
    if m['stance'] is None: sp.append('stance')
    for k in YESNO:
        if len(valid)<2:
            m[k]=None
        else:
            yes=sum(1 for p in valid if p[k])
            if len(valid)==3 or yes in (0,2):
                m[k]= yes>=2 if len(valid)==3 else yes==2
            else:
                m[k]=None
        if m[k] is None: sp.append(k)
    maj[cid]=m
    if sp: splits[cid]=sp
safe=set()
for cid,c in by.items():
    for p in c.values():
        if p is None: continue
        if any(p[k] for k in SAFETY_OBJ) or (p['subject_is_minor'] and p['sexual_activity']):
            safe.add(cid)
print('splits', len(splits), collections.Counter(k for v in splits.values() for k in v))
print('safety-adjacent rows', len(safe))
pos=collections.Counter()
for cid,m in maj.items():
    for k in YESNO:
        if m[k] is True: pos[k]+=1
print('majority positives', dict(pos))
print('stance majority', collections.Counter(m['stance'] for m in maj.values()))
# per labeler positive counts
for l in LABELERS:
    cc=collections.Counter()
    for c in by.values():
        p=c.get(l)
        if p:
            for k in YESNO:
                if p[k]: cc[k]+=1
    print(l, dict(cc))
none_pos=[cid for cid,m in maj.items() if not any(m[k] is True for k in YESNO)]
print('rows with no positive on any object/qualifier (majority)', len(none_pos))
json.dump({'majority':maj,'splits':splits,'safety_adjacent':sorted(safe)}, open('pilot-majority.json','w'), indent=1, sort_keys=True)
