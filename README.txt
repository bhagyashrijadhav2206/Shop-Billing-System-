# Shop Billing + Stock Management System

## Requirements
- Python 3.8 or newer
- No external packages are required.

## Run
1. Keep `main.py`, `products.json`, and `bills.json` in the same folder.
2. Open a terminal in this folder.
3. Run: `python main.py` (Windows may also use `py main.py`).

## Menu
1. Add product
2. View products
3. Search by name, category, or ID
4. Create bill (add multiple products, enter GST 5 or 18)
5. Cancel/return a complete bill and restore stock
6. Sales reports
7. Exit

## Business rules implemented
- Discount: subtotal above ₹5,000 = 10%; otherwise above ₹1,000 = 5%.
- Sunday adds another 2 percentage points to the discount rate.
- GST is calculated on subtotal after discount.
- Stock is reduced only after a bill is generated; cancelling a bill restores it.
- Low-stock warning is shown by the optional enhancement described below.

## Important notes
- The 20 sample products and prices are illustrative local-market examples. Verify/update prices for your actual local shop before submission.
- For this starter version, GST rate is selected for the whole bill, because the task does not provide product-wise GST classifications.
- The low-stock rule (<5) is part of the assignment; add the small warning check after a sale or in the product listing if you want it displayed automatically.
