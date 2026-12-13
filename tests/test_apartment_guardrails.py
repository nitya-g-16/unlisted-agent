from types import SimpleNamespace
from unittest.mock import patch
from tools.property import classify_apartment_property
from agents.news_researcher import has_relevant_source
from agents.pipeline import run_pipeline


def test_property_types():
    def evidence(code, units, landuse=2):
        return {'records': [{'bldgclass': code, 'unitsres': units, 'landuse': landuse}]}
    assert classify_apartment_property(evidence('B2', 2)) == 'unsupported'
    assert classify_apartment_property(evidence('A1', 1)) == 'unsupported'
    assert classify_apartment_property(evidence('C5', 15)) == 'supported'
    assert classify_apartment_property(evidence('D1', 30)) == 'supported'
    assert classify_apartment_property(evidence('S4', 4, 4)) == 'supported'
    assert classify_apartment_property(None) == 'unknown'


def test_news_identity():
    entities = {'head_officer': 'Steve Croman'}
    finding = SimpleNamespace(scope='ownership', matched_entity='A&E Real Estate', source_ids=['N'])
    sources = {'N': {'content': 'A&E Real Estate tenant lawsuit in Queens'}}
    assert not has_relevant_source(finding, sources, '105-02 Martense Avenue', entities)
    finding.matched_entity = 'Steve Croman'
    assert not has_relevant_source(finding, sources, '105-02 Martense Avenue', entities)
    sources['N']['content'] = 'Steven Croman agreed to a settlement.'
    assert has_relevant_source(finding, sources, '105-02 Martense Avenue', entities)
    finding.scope = 'property'
    finding.matched_entity = '72 W 108th St'
    sources['N']['content'] = 'Residents of 72 West 108 Street reported issues.'
    assert has_relevant_source(finding, sources, '72 WEST 108 STREET', entities)


def test_revision_cap():
    review = SimpleNamespace(approved=False, issues=['unsupported claim'], model_dump=lambda: {'approved': False})
    investigation = {'status': 'complete', 'activity': [], 'research_results': [{'evidence': {'records': [1]}}]}
    with patch('agents.pipeline.run_investigation', return_value=investigation), \
         patch('agents.pipeline.generate_report', return_value='Unapproved claim') as generate, \
         patch('agents.pipeline.review_report', return_value=review) as critic:
        result = run_pipeline('test', max_revisions=99)
    assert generate.call_count == critic.call_count == 4
    assert result['revision_count'] == 3
    assert not result['critic_approved']
    assert 'Unapproved claim' not in result['report']
    assert result['research_results'] == investigation['research_results']
