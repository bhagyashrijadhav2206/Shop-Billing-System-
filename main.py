import json
from datetime import datetime
from pathlib import Path

PRODUCT_FILE = Path("products.json")
BILL_FILE = Path("bills.json")


class Product:
    def __init__(self, product_id, name, price, stock, category):
        self.id, self.name = product_id, name
        self.price, self.stock, self.category = price, stock, category

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price,
                "stock": self.stock, "category": self.category}


class Bill:
    def __init__(self, bill_no, customer, date, items, subtotal,
                 discount, gst_rate, gst_amount, total):
        self.bill_no, self.customer, self.date = bill_no, customer, date
        self.items, self.subtotal = items, subtotal
        self.discount, self.gst_rate = discount, gst_rate
        self.gst_amount, self.total = gst_amount, total

    def to_dict(self):
        return self.__dict__


class Shop:
    def __init__(self):
        self.products, self.bills = [], []
        self.load_data()

    def load_data(self):
        try:
            if PRODUCT_FILE.exists():
                data = json.loads(PRODUCT_FILE.read_text(encoding="utf-8"))
                self.products = [Product(item["id"], item["name"], item["price"], item["stock"], item["category"]) for item in data]
            if BILL_FILE.exists():
                self.bills = json.loads(BILL_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, TypeError) as error:
            print("Could not load saved data:", error)

    def save_data(self):
        try:
            PRODUCT_FILE.write_text(
                json.dumps([p.to_dict() for p in self.products], indent=4),
                encoding="utf-8")
            BILL_FILE.write_text(json.dumps(self.bills, indent=4), encoding="utf-8")
        except OSError as error:
            print("Could not save data:", error)

    def show_products(self, products=None):
        items = self.products if products is None else products
        if not items:
            print("No products found.")
            return
        print("\n{:<7} {:<25} {:>9} {:>8}  {}".format(
            "ID", "PRODUCT", "PRICE", "STOCK", "CATEGORY"))
        print("-" * 72)
        for p in items:
            warning = "  LOW STOCK!" if p.stock < 5 else ""
            print("{:<7} {:<25} {:>9.2f} {:>8}  {}{}".format(
                p.id, p.name[:24], p.price, p.stock, p.category, warning))

    def add_product(self):
        try:
            name = input("Product name: ").strip()
            category = input("Category: ").strip()
            price = float(input("Price (₹): "))
            stock = int(input("Opening stock: "))
            if not name or not category or price <= 0 or stock < 0:
                raise ValueError("Enter valid name, category, price and stock.")
            product_id = "P{:03d}".format(
                max([int(p.id[1:]) for p in self.products
                     if p.id.startswith("P") and p.id[1:].isdigit()] + [0]) + 1)
            self.products.append(Product(product_id, name, price, stock, category))
            self.save_data()
            print("Product added. Product ID:", product_id)
        except ValueError as error:
            print("Invalid product details:", error)

    def find_product(self, key):
        key = key.strip().lower()
        return [p for p in self.products
                if key in p.name.lower() or key in p.category.lower()
                or key == p.id.lower()]

    def discount_rate(self, subtotal, date_text):
        rate = 0.10 if subtotal > 5000 else 0.05 if subtotal > 1000 else 0
        if datetime.strptime(date_text, "%Y-%m-%d").weekday() == 6:
            rate += 0.02
        return rate

    def generate_bill(self, customer, cart, gst_rate):
        subtotal = sum(row["price"] * row["quantity"] for row in cart)
        date_text = datetime.now().strftime("%Y-%m-%d")
        rate = self.discount_rate(subtotal, date_text)
        discount = round(subtotal * rate, 2)
        taxable = subtotal - discount
        gst_amount = round(taxable * gst_rate / 100, 2)
        total = round(taxable + gst_amount, 2)
        bill_no = "B" + datetime.now().strftime("%Y%m%d%H%M%S%f")
        bill = Bill(bill_no, customer, date_text, cart, round(subtotal, 2),
                    discount, gst_rate, gst_amount, total)
        for row in cart:
            product = next(p for p in self.products if p.id == row["product_id"])
            product.stock -= row["quantity"]
        self.bills.append(bill.to_dict())
        self.save_data()
        print("\n========== SHOP BILL ==========")
        print("Bill No:", bill_no, "| Date:", date_text)
        print("Customer:", customer)
        for row in cart:
            print("{} x {} @ ₹{:.2f} = ₹{:.2f}".format(
                row["name"], row["quantity"], row["price"],
                row["quantity"] * row["price"]))
        print("--------------------------------")
        print("Subtotal:       ₹{:.2f}".format(subtotal))
        print("Discount:      -₹{:.2f}".format(discount))
        print("GST ({}%):       ₹{:.2f}".format(gst_rate, gst_amount))
        print("GRAND TOTAL:    ₹{:.2f}".format(total))
        print("===============================")

    def collect_cart(self):
        cart, quantities = [], {}
        self.show_products()
        while True:
            key = input("\\nEnter product ID (or DONE): ").strip()
            if key.upper() == "DONE":
                break
            product = next((p for p in self.products
                            if p.id.lower() == key.lower()), None)
            if not product:
                print("Product ID not found.")
                continue
            try:
                quantity = int(input("Quantity: "))
                already = quantities.get(product.id, 0)
                if quantity <= 0 or already + quantity > product.stock:
                    print("Invalid quantity or insufficient stock.")
                    continue
                quantities[product.id] = already + quantity
                row = next((r for r in cart
                            if r["product_id"] == product.id), None)
                if row:
                    row["quantity"] += quantity
                else:
                    cart.append({"product_id": product.id, "name": product.name,
                                 "price": product.price, "quantity": quantity})
                print("Added to cart.")
            except ValueError:
                print("Enter quantity as a whole number.")
        return cart

    def sell(self):
        if not self.products:
            print("No products available.")
            return
        customer = input("Customer name: ").strip()
        if not customer:
            print("Customer name cannot be empty.")
            return
        cart = self.collect_cart()
        if not cart:
            print("Cart is empty. No bill created.")
            return
        try:
            gst_rate = float(input("Enter GST rate (5 or 18): "))
            if gst_rate not in (5, 18):
                raise ValueError("GST must be 5 or 18.")
            self.generate_bill(customer, cart, gst_rate)
        except ValueError as error:
            print("Billing cancelled:", error)

    def cancel_bill(self):
        bill_no = input("Enter bill number to cancel: ").strip()
        bill = next((b for b in self.bills
                     if b["bill_no"] == bill_no and not b.get("cancelled")), None)
        if not bill:
            print("Active bill not found.")
            return
        for row in bill["items"]:
            product = next((p for p in self.products
                            if p.id == row["product_id"]), None)
            if product:
                product.stock += row["quantity"]
        bill["cancelled"] = True
        self.save_data()
        print("Bill cancelled. Stock has been restored.")

    def reports(self):
        active = [b for b in self.bills if not b.get("cancelled")]
        revenue = sum(b["total"] for b in active)
        print("\nTotal bills:", len(active))
        print("Total revenue: ₹{:.2f}".format(revenue))
        daily = {}
        for bill in active:
            daily[bill["date"]] = daily.get(bill["date"], 0) + bill["total"]
        print("\nDAY-WISE SALES")
        for day, amount in sorted(daily.items()):
            print(day, " : ₹{:.2f}".format(amount))

    def run(self):
        actions = {"1": self.add_product, "2": self.show_products,
                   "4": self.sell, "5": self.cancel_bill, "6": self.reports}
        while True:
            print("\n===== SHOP BILLING & STOCK MANAGEMENT =====")
            print("1. Add Product\n2. View All Products\n3. Search Product")
            print("4. Create Customer Bill\n5. Cancel / Return Bill")
            print("6. Sales Reports\n7. Exit")
            choice = input("Enter choice: ").strip()
            if choice == "3":
                self.show_products(self.find_product(input("Name/category/ID: ")))
            elif choice == "7":
                self.save_data()
                print("Data saved. Thank you!")
                break
            elif choice in actions:
                actions[choice]()
            else:
                print("Invalid choice. Please select 1 to 7.")


if __name__ == "__main__":
    Shop().run()
