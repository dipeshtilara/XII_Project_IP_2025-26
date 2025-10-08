import pandas as pd
import os
from datetime import datetime

# Try to import tabulate for tabular display
try:
    from tabulate import tabulate
    use_tabulate = True
except ImportError:
    use_tabulate = False

# ---------- File Names ----------
MENU_FILE = "menu.csv"
ORDERS_FILE = "orders.csv"
ONLINE_FILE = "online_orders.csv"
OFFLINE_FILE = "offline_orders.csv"

# ---------- Load Data or Initialize ----------
menu = pd.read_csv(MENU_FILE) if os.path.exists(MENU_FILE) else pd.DataFrame({
    'ITEMS': [
        'Chocolate Eclair pastry','Butter Croissant','Nutella Puff roll',
        'Vanilla Custard pocket','Raspberry Pistachio Crossiant','Vanilla Dream Cake',
        'Chocolate Fudge Delight','Red velvet Royale','Black Forest Bliss',
        'Nutella Hazelnut Crunch Cake','Oreo Overload Cake','Pastry(Generic)',
        'Cake(Generic)','Cookie','Bread'
    ],
    'PRICE': [120,90,120,100,150,250,300,350,320,380,330,50,250,20,40]
})
if not os.path.exists(MENU_FILE):
    menu.to_csv(MENU_FILE, index=False)

# Historical data
orders = pd.read_csv(ORDERS_FILE) if os.path.exists(ORDERS_FILE) else pd.DataFrame(columns=['Name','ITEMS','Quantity','Total','Date'])
online_d = pd.read_csv(ONLINE_FILE) if os.path.exists(ONLINE_FILE) else pd.DataFrame(columns=['Name','Item','Quantity','Total','Date'])
offline_d = pd.read_csv(OFFLINE_FILE) if os.path.exists(OFFLINE_FILE) else pd.DataFrame(columns=['Name','Item','Quantity','Total','Date'])

# Current session data
current_orders = pd.DataFrame(columns=['Name','ITEMS','Quantity','Total','Date'])
current_online = pd.DataFrame(columns=['Name','Item','Quantity','Total','Date'])
current_offline = pd.DataFrame(columns=['Name','Item','Quantity','Total','Date'])

# ---------- Helper Functions ----------
def show_menu():
    print('\n' + 'Bakery Menu'.center(60, '='))
    for i, row in menu.iterrows():
        print(f"{i:2d}  {row['ITEMS']:<40} {row['PRICE']}")
    print('='*60)

def display_table(df):
    if df.empty:
        print("No records to display.")
        return
    if use_tabulate:
        print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))
    else:
        print(df)

def save_all():
    menu.to_csv(MENU_FILE, index=False)
    
    # Save user session orders to historical orders
    global orders, current_orders
    if not current_orders.empty:
        orders = pd.concat([orders, current_orders], ignore_index=True)
        current_orders.drop(current_orders.index, inplace=True)
        orders.to_csv(ORDERS_FILE, index=False)
    
    # Save current online session
    global online_d, current_online
    if not current_online.empty:
        online_d = pd.concat([online_d, current_online], ignore_index=True)
        current_online.drop(current_online.index, inplace=True)
        online_d.to_csv(ONLINE_FILE, index=False)
    
    # Save current offline session
    global offline_d, current_offline
    if not current_offline.empty:
        offline_d = pd.concat([offline_d, current_offline], ignore_index=True)
        current_offline.drop(current_offline.index, inplace=True)
        offline_d.to_csv(OFFLINE_FILE, index=False)

def pick_item(input_str):
    s = input_str.strip()
    if s.isdigit():
        idx = int(s)
        if 0 <= idx < len(menu):
            return menu.loc[idx, 'ITEMS']
        return None
    mask_exact = menu['ITEMS'].str.lower() == s.lower()
    if mask_exact.any():
        return menu[mask_exact].iloc[0]['ITEMS']
    mask_sub = menu['ITEMS'].str.lower().str.contains(s.lower())
    if mask_sub.sum() == 1:
        return menu[mask_sub].iloc[0]['ITEMS']
    elif mask_sub.sum() > 1:
        print("\nMultiple matches found:")
        for i, r in menu[mask_sub].iterrows():
            print(f"{i}: {r['ITEMS']}  -  {r['PRICE']}")
        choice = input("Choose the item number from above (or Enter to cancel): ").strip()
        if choice.isdigit() and int(choice) in menu[mask_sub].index:
            return menu.loc[int(choice), 'ITEMS']
    return None

# ---------- ADMIN PANEL ----------
def admin_person():
    global menu, current_online, current_offline

    # Admin password check
    pw = input("Enter admin password: ").strip()
    if pw != 'qwerty':
        print("❌ Wrong password! Access denied.")
        return

    while True:
        print("\n--- ADMIN MENU ---")
        print("1. See menu")
        print("2. Add items")
        print("3. Drop items")
        print("4. Add data of online customers")
        print("5. Add data of offline customers")
        print("6. Display entire historical data")
        print("7. Exit admin panel")

        q = input("Enter your choice: ").strip().lower()

        if q in ('1', 'see menu', 'menu'):
            show_menu()

        elif q in ('2', 'add', 'add items'):
            ite = input('Enter new item name: ').strip()
            try:
                pri = float(input('Enter price: ').strip())
                menu.loc[len(menu)] = [ite, pri]
                menu.to_csv(MENU_FILE, index=False)
                print('✅ Item added successfully and saved!')
            except ValueError:
                print("❌ Invalid price.")

        elif q in ('3', 'drop', 'remove'):
            de = input('Enter the exact item name to remove: ').strip()
            before = len(menu)
            menu.drop(menu[menu["ITEMS"].str.lower() == de.lower()].index, inplace=True)
            if len(menu) < before:
                menu.to_csv(MENU_FILE, index=False)
                print('✅ Item removed and menu updated!')
            else:
                print('❌ Item not found.')

        elif q in ('4', 'online'):
            w = int(input('How many customers to enter: '))
            for i in range(w):
                n = input('Name: ').strip()
                r = input('Item: ').strip()
                qn = int(input('Quantity: ').strip())
                t = float(input('Total: ').strip())
                date_now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                current_online.loc[len(current_online)] = [n, r, qn, t, date_now]
            print('✅ Online customer data added to session!')

        elif q in ('5', 'offline'):
            w = int(input('How many customers to enter: '))
            for i in range(w):
                N = input('Name: ').strip()
                R = input('Item: ').strip()
                E = int(input('Quantity: ').strip())
                Y = float(input('Total: ').strip())
                date_now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                current_offline.loc[len(current_offline)] = [N, R, E, Y, date_now]
            print('✅ Offline customer data added to session!')

        elif q in ('6', 'get', 'entire'):
            print("\n--- MENU ---")
            show_menu()
            print("\n--- ORDERS (Historical) ---")
            display_table(orders)
            print("\n--- ONLINE CUSTOMERS ---")
            display_table(pd.concat([online_d, current_online], ignore_index=True))
            print("\n--- OFFLINE CUSTOMERS ---")
            display_table(pd.concat([offline_d, current_offline], ignore_index=True))

        elif q in ('7', 'exit', 'quit'):
            save_all()
            print("👋 Exiting Admin Panel. Data saved.")
            break
        else:
            print("❌ Invalid choice! Try again.")

# ---------- USER PANEL ----------
def user_person():
    global current_orders, current_offline, current_online,orders

    # Ask for user name at the start
    user_name = input("Enter your name: ").strip()
    if not user_name:
        print("⚠️ Name cannot be empty. Exiting user panel.")
        return

    # Ask order type: online/offline
    while True:
        order_type = input("Order type? (1-Offline / 2-Online): ").strip()
        if order_type in ('1','2'):
            break
        print("❌ Invalid choice. Enter 1 or 2.")

    while True:
        print('\n--- USER MENU ---')
        print('1. Give order')
        print('2. Generate bill')
        print('3. Exit user panel')
        c = input('Please enter your choice: ').strip().lower()

        if c in ('1', 'give', 'order'):
            show_menu()
            item_input = input('Enter the item you want to buy (name or number): ').strip()
            item_name = pick_item(item_input)
            if not item_name:
                print("❌ Sorry, item not available or cancelled.")
                continue

            try:
                qty = int(input('Enter quantity: ').strip())
                if qty <= 0:
                    print("❌ Quantity must be positive.")
                    continue
            except ValueError:
                print("❌ Quantity must be an integer.")
                continue

            price = menu.loc[menu['ITEMS'] == item_name, 'PRICE'].iloc[0]
            total = price * qty
            date_now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Add to current_orders
            current_orders.loc[len(current_orders)] = [user_name, item_name, qty, total, date_now]

        elif c in ('2', 'bill', 'generate'):
            if current_orders.empty:
                print("⚠️ No orders yet!")
            else:
                print("\n--- CUSTOMER BILL ---")
                display_table(current_orders)
                subtotal = current_orders['Total'].sum()
                gst = round(subtotal * 0.05, 2)
                grand_total = subtotal + gst
                print('Subtotal:', subtotal)
                print('GST (5%):', gst)
                print('Grand Total:', grand_total)

        elif c in ('3', 'exit', 'quit'):
            # Save orders to historical orders
            if not current_orders.empty:
                orders = pd.concat([orders, current_orders], ignore_index=True)
                orders.to_csv(ORDERS_FILE, index=False)

                # Also store in online/offline table for admin view
                if order_type == '1':
                    current_offline = pd.concat([current_offline, current_orders.rename(columns={'ITEMS':'Item'})], ignore_index=True)
                else:
                    current_online = pd.concat([current_online, current_orders.rename(columns={'ITEMS':'Item'})], ignore_index=True)

                current_orders.drop(current_orders.index, inplace=True)

            print("👋 Exiting User Panel. Data saved.")
            break
        else:
            print('❌ Invalid choice! Try again.')

# ---------- MAIN MENU ----------
def main():
    while True:
        print("\n=== WELCOME TO LOVECATE ===")
        print("1. Admin")
        print("2. User")
        print("3. Exit Program")
        choice = input("Enter your choice (1/2/3): ").strip()

        if choice == '1':
            admin_person()
        elif choice == '2':
            user_person()
        elif choice == '3':
            save_all()
            print("👋 Exiting program. Goodbye!")
            break
        else:
            print("❌ Invalid choice! Please select 1, 2, or 3.")

# Run the program
main()
