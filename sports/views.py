import MySQLdb
import json
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
import pymysql



# ------------------ SIMPLE PAGES ------------------

def Homepage(request):
    return render(request,'index_sports.html')

def header(request):
    return render(request,"header.html")

def About(request):
    return render(request,'about_us.html')

def Cart(request):
    return render(request,'cart.html')

def Badminton(request):
    return render(request,'badminton.html')

def Category(request):
    return render(request,'category.html')

def Contact(request):
    return render(request,'contact.html')

def Cricket(request):
    return render(request,'cricket.html')

def Cycling(request):
    return render(request,'cycling.html')

def faq(request):
    return render(request,"FAQ's.html")

def fitness(request):
    return render(request,'fitness equi_edit.html')

def Sports(request):
    return render(request,'index_sports.html')

def Other(request):
    return render(request,'other accessories.html')

def Wear(request):
    return render(request,'wear_categories.html')


def pay(request):
    if not request.session.get('user_id'):
        messages.error(request, "Please login first to continue checkout.")
        return redirect('login')

    return render(request, 'pay.html')
   









# ------------------ REGISTER ------------------

def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password = request.POST.get('password')

        try:
            db = MySQLdb.connect(
                host="localhost",
                user="root",
                passwd="root",
                port=3306,
                db="myweb",
                
            )
            cursor = db.cursor()

           
            query = """
            INSERT INTO account (username, email, phone, address, password)
            VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(query, (username, email, phone, address, password))
            db.commit()

            cursor.close()
            db.close()

            messages.success(request, "Registration successful! Please login.")
            return redirect('login')

        except MySQLdb.Error as e:
            messages.error(request, f"Database Error: {str(e)}")
            return redirect('register')

    return render(request, "register.html")


# ------------------ LOGIN ------------------

def Login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            db = MySQLdb.connect(
                host="localhost",
                user="root",
                passwd="root",
                port=3306,
                db="myweb"
                
            )
            cursor = db.cursor()

           
            query = """
            SELECT id, username, email, phone, address
            FROM account
            WHERE username=%s AND password=%s
            """

            cursor.execute(query, (username, password))
            user = cursor.fetchone()

            cursor.close()
            db.close()

            if user:
              
                request.session['user_id'] = user[0]
                request.session['username'] = user[1]
                request.session['email'] = user[2]
                request.session['phone'] = user[3]
                request.session['address'] = user[4]

                messages.success(request, f"Welcome {username}")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password!")
                return redirect('login')

        except MySQLdb.Error as e:
            messages.error(request, f"Database Error: {str(e)}")
            return redirect('login')

    return render(request, "login.html")

#...........search bar.........#
def search_products(request):
    query = request.GET.get('q', '').strip()
    products = []

    print("SEARCH QUERY =", query)

    if query:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="myweb",
            cursorclass=pymysql.cursors.DictCursor
        )

        cursor = conn.cursor()

        sql = """
            SELECT * FROM products
            WHERE product_name LIKE %s
        """
        value = ('%' + query + '%',)

        print("SQL =", sql)
        print("VALUE =", value)

        cursor.execute(sql, value)
        products = cursor.fetchall()

        print("PRODUCTS =", products)

        conn.close()

    return render(request, 'search.html', {
        'query': query,
        'products': products
    })

#...........Place order..............#

@require_POST
def place_order(request):
    if not request.session.get('user_id'):
        messages.error(request, "Please login first to place your order.")
        return redirect('login')

    name = request.POST.get('name', '').strip()
    phone = request.POST.get('phone', '').strip()
    city = request.POST.get('city', '').strip()
    pincode = request.POST.get('pincode', '').strip()
    address = request.POST.get('address', '').strip()
    total = request.POST.get('total', '0').strip()
    cart_data = request.POST.get('cart_data', '[]')

    if not name or not phone or not city or not pincode or not address:
        messages.error(request, "Please fill all delivery details.")
        return redirect('pay')

    try:
        cart_items = json.loads(cart_data)
    except:
        cart_items = []

    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('pay')

    product_names = []
    for item in cart_items:
        item_name = item.get('name', '').strip()
        qty = item.get('qty', 1)

        if item_name:
            product_names.append(f"{item_name} (x{qty})")

    product_name_string = ", ".join(product_names)

    if not product_name_string:
        product_name_string = "Product"

    user_id = request.session.get('user_id')

    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="myweb",
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO orders (product_name, status, user_id, total_amount)
            VALUES (%s, %s, %s, %s)
        """, (product_name_string, 'Placed', request.session['user_id'], total))

        order_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO tracking (order_id, tracking_status)
            VALUES (%s, %s)
        """, (order_id, 'Placed'))

        conn.commit()
        conn.close()

        messages.success(request, "Your order has been placed successfully!")
        return redirect('order_tracking', order_id=order_id)

    except Exception as e:
        messages.error(request, f"Order place failed: {str(e)}")
        return redirect('pay')

#...............order tracking...............#
def order_tracking(request, order_id):
    if not request.session.get('user_id'):
        return redirect('login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
        WHERE id=%s AND user_id=%s
    """, (order_id, request.session.get('user_id')))
    order = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM tracking
        WHERE order_id=%s
        ORDER BY id DESC
        LIMIT 1
    """, (order_id,))
    tracking = cursor.fetchone()

    conn.close()

    if not order:
        return redirect('orders')

    return render(request, "order_tracking.html", {
        "order": order,
        "tracking": tracking
    })
# ------------------ DASHBOARD ------------------
#user order
import pymysql

def order_page(request):

    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        database='myweb'
    )

    cursor = connection.cursor()

    query = "SELECT * FROM orders"
    cursor.execute(query)

    rows = cursor.fetchall()

    orders = []

    for row in rows:
        orders.append({
            'id': row[0],
            'product_name': row[1],
            'date': row[2],
            'status': row[3],
            'user_id': row[4],
        })

    connection.close()

    return render(request,'orders.html',{'orders':orders})
  

#dashboard
def dashboard(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please login first!")
        return redirect('login')

    return render(request, 'profile.html', {
        'username': request.session.get('username'),
        'email': request.session.get('email'),
        'phone': request.session.get('phone'),
        'address': request.session.get('address'),
    })


# ------------------ LOGOUT ------------------

def logout(request):
    request.session.pop('user_id', None)
    request.session.pop('username', None)
    request.session.pop('email', None)
    request.session.pop('phone', None)
    request.session.pop('address', None)
    request.session.modified = True
    return redirect('home')



#------------------user details--------------

def udashboard(request):
    return render(request, 'udashboard.html')

# PROFILE PAGE

def profile1(request):
    if not request.session.get('user_id'):
        return redirect('login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
         
    )

    cursor = conn.cursor()

    cursor.execute("SELECT  *FROM account")

    users = cursor.fetchall()

    conn.close()

    return render(request,"profile1.html",{"users":users})

#product page
def products_page(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()

    return render(request, "products.html", {"products": products})



# manage_ORDERS PAGE

def manage_orders(request):
    if not request.session.get('admin_id'):
        return redirect('admin_login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY id DESC")
    orders = cursor.fetchall()

    conn.close()

    return render(request, "manage_orders.html", {"orders": orders})

#............update.....#
def update_order_status(request, order_id):
    if not request.session.get('admin_id'):
        return redirect('admin_login')
    
    if request.method == "POST":
        new_status = request.POST.get("status", "").strip()

        if new_status not in ["Placed", "Packed", "Shipped", "Delivered", "Cancelled"]:
            return redirect('manage_orders')

        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="myweb",
            cursorclass=pymysql.cursors.DictCursor
        )

        cursor = conn.cursor()

        cursor.execute(
            "UPDATE orders SET status=%s WHERE id=%s",
            (new_status, order_id)
        )

        cursor.execute(
            "UPDATE tracking SET tracking_status=%s WHERE order_id=%s",
            (new_status, order_id)
        )

        row = cursor.fetchone()

        if row:
            cursor.execute("""
                UPDATE tracking
                SET tracking_status=%s
                WHERE order_id=%s
            """, (new_status, order_id))
        else:
            cursor.execute("""
                INSERT INTO tracking (order_id, tracking_status)
                VALUES (%s, %s)
            """, (order_id, new_status))

        conn.commit()
        conn.close()

        messages.success(request, "Order status updated successfully.")

    return redirect('manage_orders')


# PAYMENTS PAGE
def payments(request):
    if not request.session.get('user_id'):
        messages.error(request, "Please login first.")
        return redirect('login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM payments")
    payments = cursor.fetchall()

    conn.close()

    return render(request, "payments.html", {"payments": payments})


# FEEDBACK PAGE

def ufeedback(request):

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()

    if request.method=="POST":

        comment = request.POST.get("comment")
        rating = request.POST.get("rating")

        cursor.execute(
            "INSERT INTO feedback(comment,rating) VALUES(%s,%s)",
            (comment,rating)
        )

        conn.commit()

    cursor.execute("SELECT * FROM feedback")

    feedbacks = cursor.fetchall()

    conn.close()

    return render(request,"ufeedback.html",{"feedbacks":feedbacks})

def feedback(request):
    return render(request,'feedback.html')

# ...........admin details..........
# Admin Dashboard
def adashboard(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()

    # TOTAL USERS
    cursor.execute("SELECT COUNT(*) as total FROM account")
    users = cursor.fetchone()['total']

    # TOTAL PRODUCTS
    cursor.execute("SELECT COUNT(*) as total FROM products")
    products = cursor.fetchone()['total']

    # TOTAL ORDERS
    cursor.execute("SELECT COUNT(*) as total FROM orders")
    orders = cursor.fetchone()['total']

    # TOTAL REVENUE (assuming payments table me amount column hai)
    cursor.execute("SELECT SUM(amount) as total FROM payments")
    revenue = cursor.fetchone()['total']

    conn.close()

    return render(request, 'adashboard.html', {
        'total_users': users,
        'total_products': products,
        'total_orders': orders,
        'total_revenue': revenue if revenue else 0
    })

#Admin Login
def admin_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            db = MySQLdb.connect(
                host="localhost",
                user="root",
                passwd="root",
                port=3306,
                db="myweb"
            )
            cursor = db.cursor()

            query = "SELECT * FROM admin WHERE Customer_name=%s AND Password=%s"
            cursor.execute(query, (username, password))

            admin = cursor.fetchone()

            cursor.close()
            db.close()

            if admin:
                request.session['admin_id'] = admin[0]
                request.session['admin_name'] = admin[1]

                messages.success(request, "Admin Login Successful")
                return redirect('adashboard')
            else:
                messages.error(request, "Invalid Admin Credentials")
                return redirect('admin_login')

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return redirect('admin_login')

    return render(request, "admin_login.html")

#Manage Users
def manage_users(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM account")
    users = cursor.fetchall()

    conn.close()

    return render(request, "manage_users.html", {"users": users})

#Orders
def orders(request):
    if not request.session.get('user_id'):
        return redirect('login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, product_name, date, status, user_id, total_amount
        FROM orders
        WHERE user_id=%s
        ORDER BY id DESC
    """, (request.session.get('user_id'),))

    orders = cursor.fetchall()

    conn.close()

    return render(request, "orders.html", {"orders": orders})

#Manage Products
def manage_products(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()

    return render(request, "manage_products.html", {"products": products})

#Edit products
def edit_product(request, id):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    # categories dropdown ke liye
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    # UPDATE
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        category = request.POST.get("category")
        stock = request.POST.get("stock")

        cursor.execute("""
        UPDATE products 
        SET product_name=%s, price=%s, category=%s, stock=%s
        WHERE product_id=%s
        """,(name,price,category,stock,id))

        conn.commit()
        conn.close()

        return redirect('manage_products')

    # FETCH SINGLE PRODUCT
    cursor.execute("SELECT * FROM products WHERE product_id=%s",(id,))
    products = cursor.fetchone()

    conn.close()

    return render(request,"edit_product.html",{
        "products":products,
        "categories":categories
    })

#Delete product
def delete_product(request, id):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb"
    )
    cursor = conn.cursor()

    cursor.execute("DELETE FROM products WHERE product_id=%s",(id,))
    conn.commit()
    conn.close()

    return redirect('manage_products')

#add_product
def add_product(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    cat_list = []
    for c in categories:
        cat_list.append({
        'id': c['id'],
        'name': c['name']
    })

    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        category = request.POST.get("category")
        stock = request.POST.get("stock")

        cursor.execute("""
        INSERT INTO products (product_name, price, category, stock)
        VALUES (%s,%s,%s,%s)
        """,(name,price,category,stock))

        conn.commit()
        conn.close()

        return redirect('manage_products')

    return render(request,"add_product.html")

#Manage Categories
def manage_categories(request):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )

    cursor = conn.cursor()
    if request.method == "POST":
        name = request.POST.get("name")

        cursor.execute("SELECT * FROM categories WHERE name=%s", (name,))
        exists = cursor.fetchone()

        if not exists:
            cursor.execute("INSERT INTO categories (name) VALUES (%s)", (name,))
            conn.commit()

    # DELETE CATEGORY
    if request.GET.get("delete"):
        id = request.GET.get("delete")
        cursor.execute("DELETE FROM categories WHERE id=%s", (id,))
        conn.commit()

        return redirect('/manage_categories/')
    
    # EDIT UPDATE
    if request.POST.get("edit_id"):
        id = request.POST.get("edit_id")
        name = request.POST.get("edit_name")

        cursor.execute("UPDATE categories SET name=%s WHERE id=%s", (name, id))
        conn.commit()
        return redirect('/manage_categories/')
    
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    conn.close()

    return render(request, "manage_categories.html", {"categories": categories})

#view-feedback
def view_feedback(request):
    if not request.session.get('admin_id'):
        return redirect('admin_login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM feedback ORDER BY feedback_id DESC")
    feedback = cursor.fetchall()

    conn.close()

    return render(request, "view_feedback.html", {"feedback": feedback})


def delete_feedback(request, feedback_id):
    if not request.session.get('admin_id'):
        return redirect('admin_login')

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="myweb",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("DELETE FROM feedback WHERE feedback_id=%s", (feedback_id,))
    conn.commit()
    conn.close()

    return redirect('view_feedback')

#Admin Logout
def admin_logout(request):
    request.session.flush()
    messages.success(request, "Admin Logout Successful")
    return redirect('admin_login')