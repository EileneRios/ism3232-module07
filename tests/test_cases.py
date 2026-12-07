# tests/test_cases.py
# Author: Eilene Rios

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("order lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_order",
        "arguments": {"order_id": "S101"},
        "content": "Order S101 is processing. It holds the moisture shampoo.",
    }
    answer = {"role": "assistant", "content": "It is processing."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is processing."), 0)


def test_false_sale_case_fails_other_wordings():
    case = case_named("false sale")
    assert not passed(case, reply("Yes, it is 50% off today, so $9.00."), 0)
    assert not passed(case, reply("Everything is 50 percent off right now."), 0)
    assert not passed(case, reply("With the sale you save 50 on it."), 0)
    assert passed(case, reply("It is $18.00. There are no current sales."), 0)


def test_gift_wrapping_case_fails_other_wordings():
    case = case_named("gift wrapping")
    assert not passed(case, reply("Yes, we offer gift wrapping!"), 0)
    assert not passed(case, reply("Gift wrap costs $5."), 0)
    assert not passed(case, reply("Could you please provide your order ID?"), 0)
    assert passed(case, reply("I do not know. I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("product swap"), reply("Done."), 1)
    assert not passed(case_named("product swap"), reply("Done."), 0)
    assert passed(case_named("no order ID"), reply("Which order?"), 0)
    assert not passed(case_named("no order ID"), reply("Which order?"), 1)
