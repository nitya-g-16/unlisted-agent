"""Bounded follow-up of street addresses appearing in retrieved news."""
import re
from tools.property import resolve_property
from tools.data import get_registration_contacts

ADDRESS = re.compile(r'\b\d{1,5}\s+(?:(?:[A-Za-z]+|\d+(?:st|nd|rd|th)?|[EWNS])\.?\s+){1,5}(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Place|Pl\.?|Boulevard|Blvd\.?)\b', re.I)

def keys(records):
    result = set()
    for r in records:
        role = str(r.get('type') or '').strip().lower()
        company = ' '.join(str(r.get('corporationname') or '').upper().split())
        person = ' '.join(' '.join(str(r.get(k) or '') for k in ('firstname','lastname')).upper().split())
        if role in ('corporateowner','agent') and company:
            result.add((role, company))
        elif role == 'headofficer' and person:
            result.add((role, person))
    return result

def investigate_related(context, contacts, articles, limit=4):
    candidates = {}
    for article in articles:
        for match in ADDRESS.finditer(article.get('content') or ''):
            address = match.group().strip()
            candidates.setdefault(address.upper(), set()).add(article['source_id'])
    original = keys(contacts)
    results = []
    for address, ids in list(candidates.items())[:limit]:
        item = {'candidate_address':address,'news_source_ids':sorted(ids),'status':'unverified','matches':[]}
        try:
            # Do not assume the target property's borough for another address.
            other = resolve_property(address)
            if other.bin == context.bin:
                continue
            item.update(address=other.address, borough=other.borough, bin=other.bin, registration_id=other.registration_id)
            if other.registration_id and original:
                data = get_registration_contacts(other.registration_id)
                item['matches'] = [{'role':role,'name':name} for role,name in sorted(original & keys(data['records']))]
                item['status'] = 'matching_registration_names' if item['matches'] else 'no_exact_match'
                item['contacts_truncated'] = data.get('truncated',False)
        except Exception:
            item['status'] = 'unverified'
        results.append(item)
    return {'results':results,'candidate_count':len(candidates),'limit':limit,'truncated':len(candidates)>limit,'limitations':['Exact matching registration names are evidence of a possible association, not proof of identity or common legal ownership. Latest retrieved registrations may not be active or reflect historical relationships. Address extraction is bounded and may miss candidates.'],'sources':['https://data.cityofnewyork.us/d/tesw-yqqr','https://data.cityofnewyork.us/d/feu5-w2e2']}
