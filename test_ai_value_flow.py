"""Tests for ai_value_flow.py — data invariants and Sankey shape.

Run: python test_ai_value_flow.py (pure tests, no network, no
Streamlit run).
"""

from ai_value_flow import (CAPACITY_GW, LAYERS, RENT_FLOWS,
                           rent_sankey, rent_totals, validate)


def test_validate():
    assert validate() is True


def test_layers_top_to_bottom():
    assert len(LAYERS) == 6
    assert LAYERS[0]["layer"].startswith("1.")
    assert LAYERS[-1]["layer"].startswith("6.")
    for layer in LAYERS:
        assert layer["who"] and layer["collects"]
        assert layer["bottleneck"]


def test_rent_flows_are_disclosed_rates_only():
    # Every Sankey flow must carry terms + confidence; unweighted
    # relationships live in RELATIONSHIPS, never here.
    for flow in RENT_FLOWS:
        assert flow["bn_per_month"] > 0
        assert flow["label"] and flow["confidence"]
    by_landlord, by_tenant = rent_totals()
    # Anthropic's superseded $1.25bn rate must not be double-counted
    # alongside the ~$3.1bn full-delivery rate.
    assert by_tenant["Anthropic"] == 3.1
    assert abs(by_landlord["SpaceXAI"]
               - sum(f["bn_per_month"] for f in RENT_FLOWS)) < 1e-9


def test_capacity_now_not_above_peak():
    for _company, now, peak, _role in CAPACITY_GW:
        assert 0 < now <= peak


def test_sankey_shape():
    fig = rent_sankey()
    sankey = fig.data[0]
    labels = list(sankey.node.label)
    assert "SpaceXAI" in labels
    assert len(sankey.link.value) == len(RENT_FLOWS)
    assert all(v > 0 for v in sankey.link.value)


if __name__ == "__main__":
    test_validate()
    test_layers_top_to_bottom()
    test_rent_flows_are_disclosed_rates_only()
    test_capacity_now_not_above_peak()
    test_sankey_shape()
    print("test_ai_value_flow: all tests passed")
