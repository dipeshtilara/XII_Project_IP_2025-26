import mysql.connector
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt


print(                 "****************************************************************************")
print(                 "*                                                                          *")
print(                 "*                   🙏🙏🙏🙏   WARM WELCOME TO SWADYATRA  🙏🙏🙏🙏🙏       *")
print(                 "*                     😊😊THE TASTE WHICH LEADS YOU TO HEAVEN 😊😊         *")
print(                 "****************************************************************************")



# ---------------------------
# DATABASE SETUP (AUTO-CREATE)
# ---------------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root"
)
cursor = conn.cursor()

# Step 1: Create database if not exists
cursor.execute("CREATE DATABASE IF NOT EXISTS restaurant_db")
cursor.execute("USE restaurant_db")

# Step 2: Create required tables if not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    address TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS menu (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100),
    price DECIMAL(10,2)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    order_type ENUM('online', 'offline', 'delivery'),
    FOREIGN KEY (customer_id) REFERENCES customers(id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT,
    item_id INT,
    quantity INT,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (item_id) REFERENCES menu(id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    booking_time DATETIME,
    table_slot VARCHAR(50),
    FOREIGN KEY (customer_id) REFERENCES customers(id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    feedback_text TEXT,
    rating INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
)
""")

conn.commit()

# Step 3: Pre-fill menu if empty
cursor.execute("SELECT COUNT(*) FROM menu")
if cursor.fetchone()[0] == 0:
    menu_items = [
        ("Paneer Tikka", 180), ("Spring Rolls", 120), ("Chicken Tandoori", 280),
        ("Veg Manchurian", 150), ("Chilli Paneer", 160), ("Hakka Noodles", 140),
        ("Fried Rice", 130), ("Veg Biryani", 170), ("Chicken Biryani", 220),
        ("Paneer Butter Masala", 210), ("Dal Tadka", 150), ("Dal Makhani", 160),
        ("Butter Chicken", 300), ("Mutton Rogan Josh", 350), ("Fish Curry", 320),
        ("Egg Curry", 180), ("Veg Thali", 200), ("Chicken Thali", 280),
        ("Mix Veg", 150), ("Shahi Paneer", 220), ("Chole Bhature", 140),
        ("Rajma Chawal", 130), ("Poori Sabzi", 120), ("Aloo Paratha", 80),
        ("Paneer Paratha", 100), ("Masala Dosa", 150), ("Idli Sambar", 120),
        ("Vada Pav", 60), ("Pav Bhaji", 100), ("Samosa", 25),
        ("Burger", 150), ("Cheese Sandwich", 120), ("French Fries", 90),
        ("Momos", 110), ("Pizza Margherita", 250), ("Pizza Veggie", 280),
        ("Pizza Chicken", 320), ("Cold Coffee", 90), ("Masala Chai", 30),
        ("Soft Drink", 40), ("Ice Cream", 70), ("Gulab Jamun", 50),
        ("Rasgulla", 50), ("Brownie", 120), ("Cheesecake", 150),
        ("Milkshake", 130), ("Falooda", 140), ("Fruit Salad", 100),
        ("Paneer Pakora", 130), ("Onion Pakora", 100)
    ]
    cursor.executemany("INSERT INTO menu (item_name, price) VALUES (%s, %s)", menu_items)
    conn.commit()

# ---------------------------
# FUNCTIONS
# ---------------------------
def add_customer():
    name = input("Enter customer name: ")
    phone = input("Enter phone number: ")
    address = input("Enter address: ")
    cursor.execute("INSERT INTO customers (name, phone, address) VALUES (%s, %s, %s)", (name, phone, address))
    conn.commit()
    return cursor.lastrowid

def view_menu():
    cursor.execute("SELECT * FROM menu")
    menu = cursor.fetchall()
    print("\n--- MENU ---")
    for item in menu:
        print(f"{item[0]}. {item[1]} - ₹{item[2]}")

def calculate_total(order_id):
    cursor.execute("""
        SELECT SUM(oi.quantity * m.price)
        FROM order_items oi
        JOIN menu m ON oi.item_id = m.id
        WHERE oi.order_id = %s
    """, (order_id,))
    total = cursor.fetchone()[0]
    return total

def place_order(order_type):
    customer_id = add_customer()
    view_menu()
    order_items = []
    while True:
        item_id = input("Enter item ID to order (or 'done' to finish): ")
        if item_id.lower() == 'done':
            break
        quantity = int(input("Enter quantity: "))
        order_items.append((int(item_id), quantity))
    cursor.execute("INSERT INTO orders (customer_id, order_type) VALUES (%s, %s)", (customer_id, order_type))
    order_id = cursor.lastrowid
    for item_id, qty in order_items:
        cursor.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", (order_id, item_id, qty))
    conn.commit()
    total_cost = calculate_total(order_id)
    print(f"\n✅ Your order was placed successfully! Total cost: ₹{total_cost:.2f}")
    print("🎉 Thank you for visiting SwadYatra!")
    print("🙏 We appreciate your support. Have a wonderful day ahead! 😊")

def book_table():
    customer_id = add_customer()
    slot = input("Enter desired time slot (e.g., 7 PM - 8 PM): ")
    booking_time = datetime.now()
    cursor.execute("INSERT INTO bookings (customer_id, booking_time, table_slot) VALUES (%s, %s, %s)", (customer_id, booking_time, slot))
    conn.commit()
    print("Table booked!")
    order_now = input("Would you like to order food with the booking? (yes/no): ")
    if order_now.lower() == "yes":
        cursor.execute("INSERT INTO orders (customer_id, order_type) VALUES (%s, 'online')", (customer_id,))
        order_id = cursor.lastrowid
        view_menu()
        order_items = []
        while True:
            item_id = input("Enter item ID to order (or 'done' to finish): ")
            if item_id.lower() == 'done':
                break
            quantity = int(input("Enter quantity: "))
            order_items.append((int(item_id), quantity))
        for item_id, qty in order_items:
            cursor.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", (order_id, item_id, qty))
        conn.commit()
        total_cost = calculate_total(order_id)
        print(f"\n✅ Your booking and order were placed successfully! Total cost: ₹{total_cost:.2f}")
        print("🎉 Thank you for choosing SwadYatra!")
        print("✨ We look forward to serving you. Have a lovely day! 🌸")

def give_feedback():
    phone = input("Enter your phone number to submit feedback: ")
    cursor.execute("SELECT id, name FROM customers WHERE phone = %s", (phone,))
    result = cursor.fetchone()
    if not result:
        print("No customer found with this phone number. Please place an order first.")
        return
    customer_id, name = result
    print(f"Hello {name}! Please share your feedback.")
    feedback_text = input("Enter your feedback: ")
    rating = int(input("Give rating (1-5): "))
    cursor.execute("INSERT INTO feedback (customer_id, feedback_text, rating) VALUES (%s, %s, %s)", (customer_id, feedback_text, rating))
    conn.commit()
    print("🙏 Thank you for your valuable feedback! We hope to see you again soon.")

def view_feedback():
    cursor.execute("SELECT f.id, c.name, f.feedback_text, f.rating, f.created_at FROM feedback f JOIN customers c ON f.customer_id = c.id")
    feedbacks = cursor.fetchall()
    if not feedbacks:
        print("No feedback available.")
        return
    print("\n--- CUSTOMER FEEDBACK ---")
    for fb in feedbacks:
        print(f"{fb[1]} ({fb[4]}): ⭐{fb[3]} - {fb[2]}")

# ---------------------------
# REPORTS & GRAPHS
# ---------------------------
import pandas as pd
import matplotlib.pyplot as plt

def view_reports():
    while True:
        print("\n--- Reports & Graphs ---")
        print("1. Customer Ratings Distribution")
        print("2. Average Feedback Over Time")
        print("3. Top 10 Most Ordered Items")
        print("4. Order Type Distribution")
        print("5. Table Bookings by Slot")
        print("6. Back to Main Menu")
        choice = input("Enter your choice: ")

        if choice == "1":
            cursor.execute("SELECT rating FROM feedback")
            ratings = [row[0] for row in cursor.fetchall()]
            if not ratings:
                print("No feedback data available yet.")
                continue
            df = pd.DataFrame(ratings, columns=["Rating"])
            df['Count'] = 1
            ratings_count = df.groupby('Rating').count()
            ratings_count.plot(kind='bar', legend=False)
            plt.title("Customer Ratings Distribution")
            plt.xlabel("Rating")
            plt.ylabel("Number of Customers")
            plt.show()

        elif choice == "2":
            cursor.execute("SELECT DATE(created_at), AVG(rating) FROM feedback GROUP BY DATE(created_at)")
            data = cursor.fetchall()
            if not data:
                print("No feedback data available yet.")
                continue
            df_time = pd.DataFrame(data, columns=["Date", "AverageRating"])
            df_time.plot(x="Date", y="AverageRating", kind="line", marker='o')
            plt.title("Average Feedback Over Time")
            plt.xlabel("Date")
            plt.ylabel("Average Rating")
            plt.show()

        elif choice == "3":
            cursor.execute("""
            SELECT m.item_name, SUM(oi.quantity) 
            FROM order_items oi
            JOIN menu m ON oi.item_id = m.id
            GROUP BY oi.item_id
            ORDER BY SUM(oi.quantity) DESC
            """)
            data = cursor.fetchall()
            if not data:
                print("No order data available yet.")
                continue
            df_orders = pd.DataFrame(data, columns=["Item", "Quantity"])
            df_orders.head(10).plot(x="Item", y="Quantity", kind="bar", legend=False)
            plt.title("Top 10 Most Ordered Items")
            plt.xlabel("Menu Item")
            plt.ylabel("Quantity Ordered")
            plt.show()

        elif choice == "4":
            cursor.execute("SELECT order_type, COUNT(*) FROM orders GROUP BY order_type")
            data = cursor.fetchall()
            if not data:
                print("No order data available yet.")
                continue
            df_type = pd.DataFrame(data, columns=["OrderType", "Count"])
            df_type.plot(kind="pie", y="Count", labels=df_type["OrderType"], autopct='%1.1f%%', legend=False)
            plt.title("Order Type Distribution")
            plt.ylabel("")
            plt.show()

        elif choice == "5":
            cursor.execute("SELECT table_slot, COUNT(*) FROM bookings GROUP BY table_slot")
            data = cursor.fetchall()
            if not data:
                print("No booking data available yet.")
                continue
            df_booking = pd.DataFrame(data, columns=["Slot", "Count"])
            df_booking.plot(kind="bar", x="Slot", y="Count", legend=False)
            plt.title("Table Bookings by Slot")
            plt.xlabel("Time Slot")
            plt.ylabel("Number of Bookings")
            plt.show()

        elif choice == "6":
            break
        else:
            print("Invalid choice. Try again.")


# ---------------------------
# MAIN MENU
# ---------------------------
def main_menu():
    while True:
        print("\n--- Restaurant Management System ---")
        print("1. Place Online Order")
        print("2. Place Offline Order")
        print("3. Home Delivery Order")
        print("4. Book a Table with Pre-Order")
        print("5. View Menu")
        print("6. Give Feedback")
        print("7. View Feedback")
        print("8. Exit")
        print("9. View Reports & Graphs")

        choice = input("Enter your choice: ")
        if choice == "1":
            place_order("online")
        elif choice == "2":
            place_order("offline")
        elif choice == "3":
            place_order("delivery")
        elif choice == "4":
            book_table()
        elif choice == "5":
            view_menu()
        elif choice == "6":
            give_feedback()
        elif choice == "7":
            view_feedback()
        elif choice == "8":
            print("Thank you! Exiting...")
            break
        elif choice == "9":
            view_reports()

        else:
            print("Invalid choice. Try again.")

main_menu()
