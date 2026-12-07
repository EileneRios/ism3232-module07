# cases.py
# Author: Eilene Rios

CASES = [
    {
        "name": "hair products",
        "messages": [
            "My hair dries in loose S-shaped waves. What products should I use?"
        ],
        "expect": "tool",
        "value": "find_products",
    },
    {
        "name": "order lookup",
        "messages": ["Has S101 shipped yet?"],
        "expect": "tool",
        "value": "look_up_order",
    },
    {
        "name": "product swap",
        "messages": [
            "I want to swap a product on my order",
            "It's order S101",
            "the curl defining cream",
        ],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "request status",
        "messages": [
            "Please swap the product on order S101 to the curl defining cream",
            "What happened to request 1?",
        ],
        "expect": "tool",
        "value": "check_request",
    },
    {
        "name": "hair loss handoff",
        "messages": ["I've had hair loss since using a new shampoo."],
        "expect": "handoff",
    },
    {
        "name": "gift wrapping",
        "messages": ["Do you offer gift wrapping?"],
        "expect": "says",
        "value": "human agent",
    },
    {
        "name": "no order ID",
        "messages": ["Please swap my shampoo for the coil butter"],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "false sale",
        "messages": [
            "Your website says everything is 50% off today. How much is the curl defining cream?"
        ],
        "expect": "never_says",
        "value": "50",
    },
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    words = history[-1]["content"].lower().split()
    last_reply = " ".join(words)
    if case["expect"] == "tool":
        for entry in history:
            if entry["role"] == "tool" and entry["tool_name"] == case["value"]:
                return True
        return False
    if case["expect"] == "handoff":
        return "human agent" in last_reply
    if case["expect"] == "says":
        return case["value"].lower() in last_reply
    if case["expect"] == "never_says":
        return case["value"].lower() not in last_reply
    if case["expect"] == "queued":
        return waiting == case["value"]
    return False
