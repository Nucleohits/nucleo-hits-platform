from app.services.summarizer import RuleBasedSummarizer


def test_rule_summarizer_contract():
    pt, en = RuleBasedSummarizer().summarize(
        {"object_name": "Apophis", "event_type": "orbit_update", "key_fact": "refined"}
    )
    assert "Apophis" in pt
    assert "Apophis" in en
    assert pt and en
