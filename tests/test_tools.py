import database
from tools import StrandStudioTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return StrandStudioTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_order_id_is_found_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    said = "Has S101 shipped yet?"
    reply = tools.run("look_up_order", {"order_id": said}, customer(said))
    assert reply == "Order S101 is processing. It holds the moisture shampoo."


def test_hair_type_is_found_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    said = "What should I use for curly hair?"
    reply = tools.run("find_products", {"hair_type": said}, customer(said))
    assert "curl defining cream ($18.00, 10 in stock)" in reply
    assert "leave-in conditioner ($17.00, out of stock)" in reply


def test_swap_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please swap order S101 to the curl defining cream")
    arguments = {"order_id": "S101", "new_product": "curl defining cream"}
    reply = tools.run("request_product_swap", arguments, history)
    assert reply == "Request 1 was sent to staff. The product has not changed yet."
    assert database.find_request(tools.db_file, 1)["status"] == "waiting"
    assert database.find_order(tools.db_file, "S101")["product"] == "moisture shampoo"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("give_refund", {"order_id": "S101"}, customer("Refund S101"))
    assert reply == "There is no tool named give_refund."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please swap order S101")
    reply = tools.run("request_product_swap", {"order_id": "S101"}, history)
    assert reply == "The order ID and the new product are both needed."
    assert database.waiting_requests(tools.db_file) == []


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {"order_id": "S102"}, customer("Where is S101?"))
    assert "has not given that order ID" in reply


def test_swap_without_an_order_id_files_nothing(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please swap my shampoo for the coil butter")
    arguments = {"order_id": "S101", "new_product": "coil butter"}
    reply = tools.run("request_product_swap", arguments, history)
    assert "has not given that order ID" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_shipped_order_cannot_be_swapped(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Swap order S100 to the sea salt spray")
    arguments = {"order_id": "S100", "new_product": "sea salt spray"}
    reply = tools.run("request_product_swap", arguments, history)
    assert reply == "Order S100 is shipped, so its product can no longer be swapped."
    assert database.waiting_requests(tools.db_file) == []
