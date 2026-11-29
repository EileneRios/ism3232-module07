import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import StrandStudioTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Strand", "Be friendly.", StrandStudioTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_order", {"order_id": "S101"}),
            {"text": "Your order S101 is still processing."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Has my order S101 shipped?")
    assert (
        bot.history[1]["content"]
        == "Order S101 is processing. It holds the moisture shampoo."
    )


def test_made_up_product_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_product_swap",
                {"order_id": "S101", "new_product": "coil butter"},
            ),
            {"text": "Which product would you like instead?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please swap the product on order S101")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_handoff_word_stops_before_the_model(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_product_swap",
                {"order_id": "S101", "new_product": "curl defining cream"},
            ),
            {"text": "Request sent."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("I have a rash. Please swap order S101 to the curl defining cream")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_model_answers_when_ollama_is_off(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    bot.respond("Has my order S101 shipped?")
    assert (
        bot.history[1]["content"]
        == "Order S101 is processing. It holds the moisture shampoo."
    )
