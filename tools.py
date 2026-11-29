# tools.py
# Author: Eilene Rios

import database


class StrandStudioTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_order,
            self.find_products,
            self.request_product_swap,
            self.check_request,
        ]

    def look_up_order(self, order_id):
        """Look up the status and product of one order.

        Args:
            order_id: The order ID, like S100.
        """
        for word in order_id.upper().split():
            order = database.find_order(self.db_file, word.strip("?.!,"))
            if order is not None:
                return (
                    f"Order {order['order_id']} is {order['status']}. "
                    f"It holds the {order['product']}."
                )
        return "No order with that ID was found. Order IDs look like S100."

    def find_products(self, hair_type):
        """List the products for one hair type, with price and stock.

        Args:
            hair_type: The hair type: straight, wavy, curly, or coily.
        """
        for word in hair_type.lower().split():
            word = word.strip("?.!,")
            if word in ["straight", "wavy", "curly", "coily"]:
                found = []
                for product in database.products_for_type(self.db_file, word):
                    if product["stock"] == 0:
                        stock = "out of stock"
                    else:
                        stock = f"{product['stock']} in stock"
                    found.append(
                        f"{product['name']} (${product['price']:.2f}, {stock})"
                    )
                return f"For {word} hair we have: " + ", ".join(found) + "."
        return "Hair types are straight, wavy, curly, or coily."

    def request_product_swap(self, order_id, new_product):
        """Ask staff to swap the product on one order. Staff must approve it.

        Args:
            order_id: The order ID, like S100.
            new_product: The product the customer wants instead, like coil butter.
        """
        order_id = order_id.upper()
        order = database.find_order(self.db_file, order_id)
        if order is None:
            return "No order with that ID was found. Order IDs look like S100."
        if order["status"] != "processing":
            return (
                f"Order {order_id} is {order['status']}, "
                "so its product can no longer be swapped."
            )
        for name in database.product_names(self.db_file):
            if name in new_product.lower():
                number = database.add_change_request(self.db_file, order_id, name)
                return (
                    f"Request {number} was sent to staff. "
                    "The product has not changed yet."
                )
        return "That product was not found."

    def check_request(self, number):
        """Check what staff decided about one product swap request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        order_id = request["order_id"]
        if request["status"] == "waiting":
            return f"Request {number} for order {order_id} is waiting for staff."
        return f"Request {number} for order {order_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_order":
            order_id = self.clean(arguments, "order_id")
            if order_id == "":
                return "The order ID is missing. Ask the customer for it."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            return self.look_up_order(order_id)
        if name == "find_products":
            hair_type = self.clean(arguments, "hair_type")
            if hair_type == "":
                return "The hair type is missing. Ask how their hair air-dries."
            return self.find_products(hair_type)
        if name == "request_product_swap":
            order_id = self.clean(arguments, "order_id")
            new_product = self.clean(arguments, "new_product")
            if order_id == "" or new_product == "":
                return "The order ID and the new product are both needed."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            if not self.customer_said(history, new_product):
                return "The customer has not named that product. Ask them for it."
            return self.request_product_swap(order_id, new_product)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
