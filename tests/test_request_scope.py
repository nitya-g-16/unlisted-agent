from unittest.mock import patch

from agents.router import create_research_plan
from agents.pipeline import run_pipeline


def response(scope, address=None, areas=None, news=False):
    return dict(scope=scope, address=address, apartment=None,
                research_areas=areas or [], concerns=[], include_news=news,
                clarification_needed=False, clarification_question=None)


def test_unsupported_stops_before_research():
    for question in ('Is 72 W 108th St available to rent?',
                     'Find apartments under $2000', 'What is the current rent?',
                     'Write me a poem'):
        with patch('agents.router.call_llm', return_value=response('unsupported', areas=['housing'], news=True)), \
             patch('agents.orchestrator.resolve_property') as resolve, \
             patch('agents.pipeline.generate_report') as generate:
            result = run_pipeline(question)
            assert result['status'] == 'unsupported'
            assert result['plan']['research_areas'] == []
            assert not result['plan']['include_news']
            resolve.assert_not_called()
            generate.assert_not_called()


def test_mixed_keeps_supported_research():
    with patch('agents.router.call_llm', return_value=response('mixed', '72 W 108th St', ['housing'])):
        plan = create_research_plan('Is 72 W 108th St available and does it have pests?')
        assert plan.scope == 'mixed'
        assert plan.research_areas == ['housing']
        assert not plan.clarification_needed


def test_missing_address_still_requests_clarification():
    with patch('agents.router.call_llm', return_value=response('research', areas=['housing'])):
        assert create_research_plan('Does my apartment have pests?').clarification_needed


def test_bare_address_still_comprehensive():
    with patch('agents.router.call_llm', return_value=response('research', '72 W 108th St', ['housing', 'neighborhood', 'ownership'], True)):
        plan = create_research_plan('72 W 108th St')
        assert len(plan.research_areas) == 3
        assert plan.include_news


def test_explicit_outside_nyc_addresses_stop_early():
    for question in ('525 Oxford Cir, Davis, CA 95616',
                     '45 Park Ln S, Jersey City, NJ 07310'):
        with patch('agents.router.call_llm') as llm, \
             patch('agents.orchestrator.resolve_property') as resolve, \
             patch('agents.pipeline.generate_report') as generate:
            result = run_pipeline(question)
            assert result['status'] == 'outside_nyc'
            assert 'outside New York City' in result['question']
            llm.assert_not_called()
            resolve.assert_not_called()
            generate.assert_not_called()


def test_router_classified_outside_nyc():
    with patch('agents.router.call_llm', return_value=response('outside_nyc', '10 Main St, Albany', ['housing'], True)), \
         patch('agents.orchestrator.resolve_property') as resolve:
        result = run_pipeline('10 Main St, Albany')
        assert result['status'] == 'outside_nyc'
        assert not result['plan']['research_areas']
        resolve.assert_not_called()
