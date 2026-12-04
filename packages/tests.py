from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from accounts.models import User
from packages.models import Packages, Product, Order, Product_details, MyCart

AdminModel = get_user_model()


class UserModelAndOrderModelTests(TestCase):
    """
    Task (1): Tests for:
    - User model with name, email, password fields (PBKDF2 hashed)
    - Order model with necessary fields (user, package, order_number, package_title, package_price, etc.)
    """
    def setUp(self):
        self.user = User.objects.create(
            name="Viraj Dobariya",
            username="virajdobariya",
            email="viraj@example.com",
            password=make_password("Secret123")
        )
        self.package = Packages.objects.create(
            title="VIP Platinum Elite",
            price=1999.00,
            duration="12 Months",
            access_hours="24/7 Unlimited Access",
            instruments="Olympic Barbells, Cable Machines, Cardio Suite",
            classes_per_week="Unlimited Daily Classes",
            membership_duration="Annual",
            drinking_package="Unlimited Protein & Smoothies",
            personal_instructor="Dedicated 1-on-1 Master Trainer"
        )

    def test_user_model_fields(self):
        """User model contains name, email, password fields, with hashed password"""
        u = User.objects.get(username="virajdobariya")
        self.assertEqual(u.name, "Viraj Dobariya")
        self.assertEqual(u.email, "viraj@example.com")
        self.assertTrue(check_password("Secret123", u.password))
        self.assertNotEqual(u.password, "Secret123")
        self.assertEqual(str(u), f"{u.name} ({u.username}) - {u.email}")

    def test_order_model_creation_and_fields(self):
        """Order model records member package bookings with all required fields"""
        order = Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261125-9999",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status="Confirmed",
            payment_status="Paid",
            payment_method="UPI / Online Payment",
            notes="VIP Enrollment"
        )
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.package, self.package)
        self.assertEqual(order.order_number, "ORD-20261125-9999")
        self.assertEqual(order.package_title, "VIP Platinum Elite")
        self.assertEqual(float(order.package_price), 1999.00)
        self.assertEqual(order.package_duration, "12 Months")
        self.assertEqual(order.status, "Confirmed")
        self.assertEqual(order.payment_status, "Paid")
        self.assertIn("ORD-20261125-9999", str(order))
        self.assertIn("VIP Platinum Elite", str(order))


class PackageDetailViewAllFieldsTests(TestCase):
    """
    Task (2): Detailed view for each fitness package with all 9 fields shown:
    1. title
    2. price (in ₹)
    3. duration
    4. access_hours
    5. instruments
    6. classes_per_week
    7. membership_duration
    8. drinking_package
    9. personal_instructor
    """
    def setUp(self):
        self.client = Client()
        self.package = Packages.objects.create(
            title="Premium Pro Fitness",
            price=1499.50,
            duration="3 Months",
            access_hours="5:00 AM - 11:00 PM Daily",
            instruments="Free Weights, Smith Machine, Treadmills, Rowers",
            classes_per_week="5 Classes/week (HIIT & Yoga)",
            membership_duration="Quarterly",
            drinking_package="Daily Fresh Electrolyte Water",
            personal_instructor="2 Dedicated Sessions / Month"
        )

    def test_package_detail_view_renders_all_9_fields(self):
        """Detailed view for package contains all 9 required fields and Indian Rupee ₹ pricing"""
        url = reverse('package_detail', kwargs={'pk': self.package.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        # 1. Title
        self.assertContains(resp, "Premium Pro Fitness")
        # 2. Price in ₹
        self.assertContains(resp, "₹1499.50")
        # 3. Duration
        self.assertContains(resp, "3 Months")
        # 4. Access hours
        self.assertContains(resp, "5:00 AM - 11:00 PM Daily")
        # 5. Instruments
        self.assertContains(resp, "Free Weights, Smith Machine, Treadmills, Rowers")
        # 6. Classes per week
        self.assertContains(resp, "5 Classes/week (HIIT &amp; Yoga)")
        # 7. Membership duration
        self.assertContains(resp, "Quarterly")
        # 8. Drinking package
        self.assertContains(resp, "Daily Fresh Electrolyte Water")
        # 9. Personal instructor
        self.assertContains(resp, "2 Dedicated Sessions / Month")


class BookNowButtonVisibilityAndOrderFlowTests(TestCase):
    """
    Task (3):
    - 'Book Now' button visible ONLY if user is logged in
    - When unauthenticated: 'Book Now' button is not visible, 'Sign In to Book' prompt is shown
    - When authenticated: 'Book Now' button is visible with confirmation modal
    - Booking action creates Order and redirects to receipt
    """
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create(
            name="Viraj Dobariya",
            username="viraj",
            email="viraj@fitnessmaster.com",
            password=make_password("Viraj123")
        )
        self.package = Packages.objects.create(
            title="CrossFit Champion",
            price=899.00,
            duration="1 Month",
            access_hours="6:00 AM - 10:00 PM",
            instruments="Kettlebells, Battle Ropes, Plyo Boxes",
            classes_per_week="4 Classes/week",
            membership_duration="Monthly",
            drinking_package="Filtered Mineral Water",
            personal_instructor="Group Coach Included"
        )

    def test_book_now_button_hidden_when_user_unauthenticated(self):
        """Unauthenticated visitor does NOT see 'Book Now' button; sees 'Sign In to Book' instead"""
        url = reverse('package_detail', kwargs={'pk': self.package.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        # 'Book Now' button must NOT be visible
        self.assertNotContains(resp, '<button type="button" class="btn btn-success fw-bold px-4 py-2.5 shadow-sm rounded-3 d-flex align-items-center gap-2" data-bs-toggle="modal" data-bs-target="#bookPackageModal"')
        # Prompt to sign in must be present
        self.assertContains(resp, "Sign In to Book")
        self.assertContains(resp, reverse('user_login'))

    def test_book_now_button_visible_when_user_authenticated(self):
        """Session-authenticated member DOES see 'Book Now' button and booking modal"""
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('package_detail', kwargs={'pk': self.package.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        # 'Book Now' button must be visible
        self.assertContains(resp, "Book Now")
        self.assertContains(resp, "data-bs-target=\"#bookPackageModal\"")
        # 'Sign In to Book' button must NOT be present
        self.assertNotContains(resp, "Sign In to Book")

    def test_package_book_view_requires_authentication(self):
        """Unauthenticated user booking request redirects to login"""
        url = reverse('package_book', kwargs={'pk': self.package.pk})
        resp = self.client.post(url, {'payment_method': 'UPI / Online Payment'})
        self.assertEqual(resp.status_code, 302)
        self.assertRedirects(resp, reverse('user_login'))

    def test_package_book_view_creates_order_and_redirects_to_receipt(self):
        """Authenticated member booking request creates Order in database and redirects to receipt"""
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('package_book', kwargs={'pk': self.package.pk})
        resp = self.client.post(url, {
            'payment_method': 'UPI / Online Payment',
            'notes': 'Joining morning session'
        })
        self.assertEqual(resp.status_code, 302)

        # Order must exist in DB
        order = Order.objects.filter(user=self.user, package=self.package).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.package_title, "CrossFit Champion")
        self.assertEqual(float(order.package_price), 899.00)
        self.assertEqual(order.status, "Confirmed")
        self.assertEqual(order.payment_status, "Paid")
        self.assertEqual(order.payment_method, "UPI / Online Payment")
        self.assertTrue(order.order_number.startswith("ORD-"))

        # Redirects to order receipt
        self.assertRedirects(resp, reverse('user_order_detail', kwargs={'order_id': order.id}))

    def test_user_orders_view_lists_member_bookings(self):
        """Member can view all placed bookings on My Bookings page"""
        Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261125-1111",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status="Confirmed",
            payment_status="Paid"
        )
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('user_orders')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "ORD-20261125-1111")
        self.assertContains(resp, "CrossFit Champion")
        self.assertContains(resp, "₹899.00")

    def test_user_order_detail_view_shows_receipt(self):
        """Member can view detailed printable receipt for an order"""
        order = Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261125-2222",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status="Confirmed",
            payment_status="Paid"
        )
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('user_order_detail', kwargs={'order_id': order.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "ORD-20261125-2222")
        self.assertContains(resp, "Booking Confirmation &amp; Receipt")
        self.assertContains(resp, "Print Receipt")

    def test_admin_orders_list_view_accessible_by_admin(self):
        """Admin portal displays all member bookings with search and revenue"""
        admin = AdminModel.objects.create_superuser(
            username="AdminOrderTest",
            email="adminorder@test.com",
            password="AdminPassword123"
        )
        Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261125-3333",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status="Confirmed",
            payment_status="Paid"
        )

        self.client.login(username="AdminOrderTest", password="AdminPassword123")
        url = reverse('admin_orders')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "ORD-20261125-3333")
        self.assertContains(resp, "CrossFit Champion")
        self.assertContains(resp, "₹899.0")

    def test_package_book_get_renders_booking_form_with_payment_modes(self):
        """GET /packages/<pk>/book/ renders dedicated booking form with Online & Cash payment options"""
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('package_book', kwargs={'pk': self.package.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Confirm Package Booking")
        self.assertContains(resp, "CrossFit Champion")
        self.assertContains(resp, "Online Payment (Razorpay Payment Gateway)")
        self.assertContains(resp, "Cash on Arrival (Pay at Gym Reception Desk)")
        self.assertContains(resp, "rzp_test_RRohlnOxODtIQJ")

    def test_package_book_cash_payment_mode(self):
        """Booking with Cash on Arrival payment mode creates Confirmed order with Pending payment"""
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('package_book', kwargs={'pk': self.package.pk})
        resp = self.client.post(url, {
            'payment_mode': 'cash',
            'notes': 'Will pay cash at reception tomorrow'
        })
        self.assertEqual(resp.status_code, 302)

        order = Order.objects.filter(user=self.user, package=self.package, payment_method='Cash (Pay at Gym Desk)').first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, 'Confirmed')
        self.assertEqual(order.payment_status, 'Pending')
        self.assertRedirects(resp, reverse('user_order_detail', kwargs={'order_id': order.id}))

    def test_package_book_razorpay_create_order_ajax(self):
        """AJAX request to create Razorpay order returns JSON with razorpay_order_id and creates pending order"""
        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('package_book', kwargs={'pk': self.package.pk})
        resp = self.client.post(url, {
            'action': 'create_razorpay_order',
            'notes': 'Online payment test'
        }, HTTP_X_REQUESTED_WITH='XMLHttpRequest')

        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['status'], 'success')
        self.assertIn('razorpay_order_id', data)
        self.assertEqual(data['amount'], 89900)
        self.assertEqual(data['key'], 'rzp_test_RRohlnOxODtIQJ')

        # Pending order exists in DB
        order = Order.objects.filter(pk=data['order_id']).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, 'Pending')
        self.assertEqual(order.payment_status, 'Pending')
        self.assertEqual(order.payment_method, 'Online (Razorpay)')

    def test_razorpay_verify_payment_view_updates_order_to_paid(self):
        """Payment verification endpoint confirms order and marks payment as Paid"""
        order = Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261126-RP999",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status='Pending',
            payment_status='Pending',
            payment_method='Online (Razorpay)',
            razorpay_order_id='order_test_999'
        )

        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('razorpay_verify_payment')
        resp = self.client.post(url, {
            'order_id': order.id,
            'razorpay_order_id': 'order_test_999',
            'razorpay_payment_id': 'pay_test_999888',
            'razorpay_signature': 'mock_signature_abc'
        })
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['status'], 'success')

        order.refresh_from_db()
        self.assertEqual(order.status, 'Confirmed')
        self.assertEqual(order.payment_status, 'Paid')
        self.assertEqual(order.razorpay_payment_id, 'pay_test_999888')

    def test_booking_confirmation_page_displays_summary(self):
        """Booking confirmation page displays complete order summary and details"""
        order = Order.objects.create(
            user=self.user,
            package=self.package,
            order_number="ORD-20261126-CONFIRM",
            package_title=self.package.title,
            package_price=self.package.price,
            package_duration=self.package.duration,
            status='Confirmed',
            payment_status='Paid',
            payment_method='Online (Razorpay)',
            razorpay_payment_id='pay_live_confirm_123'
        )

        session = self.client.session
        session['is_user_authenticated'] = True
        session['user_id'] = self.user.id
        session['user_username'] = self.user.username
        session.save()

        url = reverse('booking_confirmation', kwargs={'order_id': order.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "ORD-20261126-CONFIRM")
        self.assertContains(resp, "CrossFit Champion")
        self.assertContains(resp, "Online (Razorpay)")
        self.assertContains(resp, "pay_live_confirm_123")


class ProductDetailsModelAndListViewTests(TestCase):
    """
    Task (1), (2), (3) Tests:
    (1) Create the Product_details model with product, detail, price fields.
    (2) Fetch and display all products from the Product_details model using cards.
    (3) Style the product list using Bootstrap grid layout.
    """
    def setUp(self):
        self.client = Client()
        self.p1 = Product_details.objects.create(
            product="Optimum Nutrition Gold Standard Whey 2kg",
            detail="Ultra-filtered whey isolate with 24g protein and 5.5g BCAAs.",
            price=4299.00
        )
        self.p2 = Product_details.objects.create(
            product="IronPro Adjustable Dumbbells Pair",
            detail="Quick-dial resistance mechanism from 2.5kg to 24kg per dumbbell.",
            price=8999.00
        )

    def test_product_details_model_fields(self):
        """Task (1): Product_details model contains product, detail, and price fields"""
        prod = Product_details.objects.get(product="Optimum Nutrition Gold Standard Whey 2kg")
        self.assertEqual(prod.product, "Optimum Nutrition Gold Standard Whey 2kg")
        self.assertIn("24g protein", prod.detail)
        self.assertEqual(float(prod.price), 4299.00)
        self.assertEqual(str(prod), "Optimum Nutrition Gold Standard Whey 2kg (₹4299.00)")

    def test_product_list_view_renders_cards_in_bootstrap_grid(self):
        """Task (2) & (3): View fetches and displays all products using cards in a Bootstrap grid layout"""
        url = reverse('product_list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        # Verify product names, details, and price in rendered HTML
        self.assertContains(resp, "Optimum Nutrition Gold Standard Whey 2kg")
        self.assertContains(resp, "Ultra-filtered whey isolate with 24g protein")
        self.assertContains(resp, "4299")
        self.assertContains(resp, "IronPro Adjustable Dumbbells Pair")
        self.assertContains(resp, "8999")

        # Verify Bootstrap grid layout classes
        self.assertContains(resp, "row g-4")
        self.assertContains(resp, "col-12 col-sm-6 col-lg-4 col-xl-3")

        # Verify Tailwind CSS script and cards
        self.assertContains(resp, "cdn.tailwindcss.com")
        self.assertContains(resp, "product-card")

    def test_product_list_search_and_sorting(self):
        """Search query filters products by title and description, and sorting works"""
        url = reverse('product_list')
        resp_search = self.client.get(url, {'q': 'Dumbbell'})
        self.assertEqual(resp_search.status_code, 200)
        self.assertContains(resp_search, "IronPro Adjustable Dumbbells Pair")
        self.assertNotContains(resp_search, "Optimum Nutrition Gold Standard Whey 2kg")

        resp_sort = self.client.get(url, {'sort': 'price_high'})
        self.assertEqual(resp_sort.status_code, 200)
        self.assertContains(resp_sort, "8999")

    def test_product_list_links_each_product_to_detail_view(self):
        """Task (1): Link each product to a detail view page"""
        url = reverse('product_list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        p1_detail_url = reverse('product_detail', args=[self.p1.id])
        p2_detail_url = reverse('product_detail', args=[self.p2.id])
        self.assertContains(resp, p1_detail_url)
        self.assertContains(resp, p2_detail_url)


class ProductDetailViewTests(TestCase):
    """
    Task (1), (2), (3) Tests for Product Detail View:
    (1) Displays full info: title, description, price, stock, SKU, etc.
    (2) Created the product details view and template.
    (3) Added a 'Back to Products' link in the detail page.
    """
    def setUp(self):
        self.client = Client()
        self.product = Product_details.objects.create(
            product="ProElite BCAA Recovery Matrix 500g",
            detail="Advanced branched chain amino acids 2:1:1 ratio with coconut water electrolytes.",
            price=2199.00,
            stock=35
        )

    def test_product_detail_view_renders_successfully(self):
        """Task (2): View and template render with status 200"""
        url = reverse('product_detail', args=[self.product.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'packages/product_detail.html')

    def test_product_detail_displays_full_info(self):
        """Task (1): Displays title, description, price, stock, SKU, etc."""
        url = reverse('product_detail', args=[self.product.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        # Title
        self.assertContains(resp, "ProElite BCAA Recovery Matrix 500g")
        # Description
        self.assertContains(resp, "Advanced branched chain amino acids")
        # Price
        self.assertContains(resp, "2199")
        # Stock
        self.assertContains(resp, "35 units available in inventory")
        # SKU
        self.assertContains(resp, self.product.sku)
        # In stock badge
        self.assertContains(resp, "In Stock &amp; Ready to Ship")

    def test_product_detail_contains_back_to_products_link(self):
        """Task (3): Contains prominent 'Back to Products' links pointing to product_list"""
        url = reverse('product_detail', args=[self.product.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        products_url = reverse('product_list')
        self.assertContains(resp, f'href="{products_url}"')
        self.assertContains(resp, "Back to Products")

    def test_product_detail_404_for_nonexistent_product(self):
        """404 returned when product does not exist"""
        url = reverse('product_detail', args=[999999])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)


class MyCartAndViewCartTests(TestCase):
    """
    Tests for:
    (1) User model and MyCart model with relevant fields.
    (2) 'Add to Cart' buttons on both product and package views.
    (3) Creating MyCart entry tied to logged-in user when clicked.
    (4) 'View Cart' page showing all current items with quantity, unit price, and total price.
    (5) Updating item quantity, removing items, clearing cart, and Bootstrap responsive layout.
    """
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create(
            name="Aarav Mehta",
            username="aaravmehta",
            email="aarav@example.com",
            password=make_password("Pass1234")
        )
        self.other_user = User.objects.create(
            name="Neha Patel",
            username="nehapatel",
            email="neha@example.com",
            password=make_password("Pass1234")
        )
        self.product = Product_details.objects.create(
            product="Gold Standard Whey 2kg",
            detail="24g pure whey protein isolate per scoop with digestive enzymes.",
            price=4500.00,
            stock=10
        )
        self.package = Packages.objects.create(
            title="Titanium Elite Plan",
            price=2999.00,
            duration="3 Months",
            access_hours="24/7 Access",
            instruments="Olympic Racks, Turf Zone, Recovery Lounge",
            classes_per_week="Unlimited Classes",
            membership_duration="Quarterly",
            drinking_package="Hydration + Protein Bar",
            personal_instructor="Dedicated Coach"
        )

    def _login_member(self, user=None):
        u = user or self.user
        session = self.client.session
        session['user_id'] = u.id
        session['user_username'] = u.username
        session['user_name'] = u.name
        session['user_email'] = u.email
        session['is_user_authenticated'] = True
        session.save()

    def test_mycart_model_fields_and_auto_defaults(self):
        """MyCart model saves user, product/package, item_type, quantity, price and computes subtotal"""
        prod_item = MyCart.objects.create(user=self.user, product=self.product, quantity=2)
        self.assertEqual(prod_item.item_type, 'product')
        self.assertEqual(float(prod_item.price), 4500.00)
        self.assertEqual(float(prod_item.subtotal), 9000.00)
        self.assertEqual(prod_item.item_title, "Gold Standard Whey 2kg")

        pkg_item = MyCart.objects.create(user=self.user, package=self.package, quantity=1)
        self.assertEqual(pkg_item.item_type, 'package')
        self.assertEqual(float(pkg_item.price), 2999.00)
        self.assertEqual(float(pkg_item.subtotal), 2999.00)
        self.assertEqual(pkg_item.item_title, "Titanium Elite Plan")

    def test_add_to_cart_buttons_present_on_product_and_package_views(self):
        """Add to Cart buttons exist on product list, product detail, package cards, package detail, and user dashboard"""
        self._login_member()

        resp_plist = self.client.get(reverse('product_list'))
        self.assertContains(resp_plist, reverse('add_product_to_cart', args=[self.product.id]))
        self.assertContains(resp_plist, 'Add to Cart')

        resp_pdetail = self.client.get(reverse('product_detail', args=[self.product.id]))
        self.assertContains(resp_pdetail, reverse('add_product_to_cart', args=[self.product.id]))
        self.assertContains(resp_pdetail, 'Add to Cart')

        resp_cards = self.client.get(reverse('packages_cards'))
        self.assertContains(resp_cards, reverse('add_package_to_cart', args=[self.package.id]))
        self.assertContains(resp_cards, 'Add to Cart')

        resp_pkg_detail = self.client.get(reverse('package_detail', args=[self.package.id]))
        self.assertContains(resp_pkg_detail, reverse('add_package_to_cart', args=[self.package.id]))
        self.assertContains(resp_pkg_detail, 'Add to Cart')

        resp_dash = self.client.get(reverse('user_dashboard'))
        self.assertContains(resp_dash, reverse('add_package_to_cart', args=[self.package.id]))
        self.assertContains(resp_dash, 'Add to Cart')

    def test_unauthenticated_add_to_cart_redirects_to_login(self):
        """Anonymous user clicking Add to Cart is redirected to login and no MyCart row is created"""
        resp = self.client.post(reverse('add_product_to_cart', args=[self.product.id]), {'quantity': 1})
        self.assertRedirects(resp, reverse('user_login'))
        self.assertEqual(MyCart.objects.count(), 0)

        resp2 = self.client.post(reverse('add_package_to_cart', args=[self.package.id]), {'quantity': 1})
        self.assertRedirects(resp2, reverse('user_login'))
        self.assertEqual(MyCart.objects.count(), 0)

    def test_logged_in_user_can_add_product_and_package_to_mycart(self):
        """Clicking Add to Cart creates MyCart entry tied to logged-in user and increments duplicate adds"""
        self._login_member()

        # Add product qty=2
        resp1 = self.client.post(reverse('add_product_to_cart', args=[self.product.id]), {'quantity': 2})
        self.assertEqual(resp1.status_code, 302)
        item = MyCart.objects.get(user=self.user, product=self.product)
        self.assertEqual(item.quantity, 2)

        # Add same product qty=3 -> increments to 5
        self.client.post(reverse('add_product_to_cart', args=[self.product.id]), {'quantity': 3})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 5)

        # Add package
        resp2 = self.client.post(reverse('add_package_to_cart', args=[self.package.id]), {'quantity': 1})
        self.assertEqual(resp2.status_code, 302)
        pkg_item = MyCart.objects.get(user=self.user, package=self.package)
        self.assertEqual(pkg_item.quantity, 1)
        self.assertEqual(MyCart.objects.filter(user=self.user).count(), 2)

    def test_view_cart_displays_items_quantities_and_total_price(self):
        """View Cart page renders Bootstrap responsive layout with item quantities and total price"""
        self._login_member()
        MyCart.objects.create(user=self.user, product=self.product, quantity=2)   # 9000.00
        MyCart.objects.create(user=self.user, package=self.package, quantity=1)   # 2999.00

        resp = self.client.get(reverse('my_cart'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'packages/my_cart.html')
        self.assertContains(resp, 'View Cart')
        self.assertContains(resp, 'Gold Standard Whey 2kg')
        self.assertContains(resp, 'Titanium Elite Plan')
        self.assertContains(resp, '11999.00')
        self.assertContains(resp, 'bootstrap.min.css')

    def test_update_quantity_and_remove_cart_item(self):
        """Users can increment, decrement, set exact quantity, remove item, and clear cart; other users are isolated"""
        self._login_member()
        item = MyCart.objects.create(user=self.user, product=self.product, quantity=2)
        other_item = MyCart.objects.create(user=self.other_user, product=self.product, quantity=1)

        # Increment -> 3
        self.client.post(reverse('update_cart_item', args=[item.id]), {'action': 'increment'})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 3)

        # Decrement -> 2
        self.client.post(reverse('update_cart_item', args=[item.id]), {'action': 'decrement'})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)

        # Explicit set -> 6
        self.client.post(reverse('update_cart_item', args=[item.id]), {'action': 'set', 'quantity': 6})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 6)

        # Cannot update another user's cart item
        resp_forbidden = self.client.post(reverse('update_cart_item', args=[other_item.id]), {'action': 'increment'})
        self.assertEqual(resp_forbidden.status_code, 404)

        # Remove item
        self.client.post(reverse('remove_cart_item', args=[item.id]))
        self.assertFalse(MyCart.objects.filter(pk=item.id).exists())

        # Clear cart leaves other user's cart untouched
        MyCart.objects.create(user=self.user, package=self.package, quantity=1)
        self.client.post(reverse('clear_cart'))
        self.assertEqual(MyCart.objects.filter(user=self.user).count(), 0)
        self.assertEqual(MyCart.objects.filter(user=self.other_user).count(), 1)


class ProductAndLoggedInUserOrdersTests(TestCase):
    """
    Tests for:
    (1) User model (name, email, password), Product model (name, price, date, payment_type),
        and Order model with product/package relations.
    (2) Creating at least 3 sample orders via Django Admin (/django-admin/).
    (3) View to retrieve and list all orders for the logged-in user with search, filters, and receipt.
    """
    def setUp(self):
        self.client = Client()
        self.admin = AdminModel.objects.create_superuser(
            username='admin_orders_tester',
            email='admintester@fitnessmaster.com',
            password='AdminPass123'
        )
        self.user = User.objects.create(
            name="Rohan Verma",
            username="rohanverma",
            email="rohan@example.com",
            password=make_password("Pass1234")
        )
        self.other_user = User.objects.create(
            name="Simran Kaur",
            username="simrankaur",
            email="simran@example.com",
            password=make_password("Pass1234")
        )
        self.prod1 = Product.objects.create(
            name="Nitro Whey Isolate 2kg",
            price=4299.00,
            date="2026-12-01",
            payment_type="UPI"
        )
        self.prod2 = Product.objects.create(
            name="Adjustable Dumbbell 24kg",
            price=6499.00,
            date="2026-12-02",
            payment_type="Card"
        )
        self.prod3 = Product.objects.create(
            name="Smart Bio-Band Tracker",
            price=1999.00,
            date="2026-12-03",
            payment_type="Cash on Arrival"
        )

    def _login_member(self, user=None):
        u = user or self.user
        session = self.client.session
        session['user_id'] = u.id
        session['user_username'] = u.username
        session['user_name'] = u.name
        session['user_email'] = u.email
        session['is_user_authenticated'] = True
        session.save()

    def test_product_model_and_order_autofill(self):
        """Product stores name, price, date, payment_type and Order auto-populates fields on save"""
        order = Order.objects.create(user=self.user, product=self.prod1, quantity=2)
        self.assertTrue(order.order_number.startswith('ORD-'))
        self.assertEqual(order.package_title, "Nitro Whey Isolate 2kg")
        self.assertEqual(float(order.package_price), 8598.00)
        self.assertEqual(order.payment_method, "UPI")
        self.assertEqual(order.order_type, "Product Order")

    def test_create_three_orders_via_django_admin_and_list_for_logged_in_user(self):
        """Admin can add 3 sample orders via /django-admin/ and logged-in user sees only their orders"""
        self.client.force_login(self.admin)

        for idx, prod in enumerate([self.prod1, self.prod2, self.prod3], start=1):
            resp = self.client.post('/django-admin/packages/order/add/', {
                'user': str(self.user.id),
                'product': str(prod.id),
                'package': '',
                'quantity': '1',
                'order_number': f'ORD-TEST-00{idx}',
                'package_title': '',
                'package_price': '',
                'package_duration': 'Standard Order',
                'status': 'Confirmed' if idx < 3 else 'Pending',
                'payment_status': 'Paid' if idx < 3 else 'Pending',
                'payment_method': prod.payment_type,
                'notes': f'Sample admin order #{idx}',
            })
            self.assertEqual(resp.status_code, 302)

        # Other user's order must NOT show up for self.user
        Order.objects.create(user=self.other_user, product=self.prod1, quantity=1, order_number='ORD-OTHER-999')

        # Log in as member self.user
        self.client.logout()
        self._login_member(self.user)

        # Test both /user/orders/ and /orders/
        for url in [reverse('user_orders'), reverse('orders_list')]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertTemplateUsed(resp, 'accounts/user_orders.html')
            self.assertContains(resp, 'Nitro Whey Isolate 2kg')
            self.assertContains(resp, 'Adjustable Dumbbell 24kg')
            self.assertContains(resp, 'Smart Bio-Band Tracker')
            self.assertContains(resp, 'ORD-TEST-001')
            self.assertContains(resp, 'ORD-TEST-002')
            self.assertContains(resp, 'ORD-TEST-003')
            self.assertNotContains(resp, 'ORD-OTHER-999')

        # Test status filtering
        resp_pending = self.client.get(reverse('user_orders') + '?status=Pending')
        self.assertContains(resp_pending, 'ORD-TEST-003')
        self.assertNotContains(resp_pending, 'ORD-TEST-001')

        # Test printable receipt renders cleanly for Product Order (package is None)
        prod_order = Order.objects.get(order_number='ORD-TEST-001')
        resp_receipt = self.client.get(reverse('user_order_detail', args=[prod_order.id]))
        self.assertEqual(resp_receipt.status_code, 200)
        self.assertContains(resp_receipt, 'Nitro Whey Isolate 2kg')
        self.assertContains(resp_receipt, 'Product Order Summary')

    def test_order_history_bootstrap_table_and_search_by_order_id_or_date(self):
        """
        Verify:
        (1) Product/package name, price, date, and payment type displayed per order.
        (2) Organized Bootstrap responsive table layout is rendered.
        (3) Search filter works by Order ID, keyword, and Date.
        """
        pkg = Packages.objects.create(
            title="Gold Elite Plan",
            price=2999.00,
            duration="3 Months",
            access_hours="24/7",
            instruments="All Machines",
            classes_per_week="7 Classes",
            membership_duration="Quarterly",
            drinking_package="Hydration Bar",
            personal_instructor="Included",
        )
        Order.objects.create(
            user=self.user,
            product=self.prod1,
            quantity=1,
            order_number='ORD-SEARCH-101',
            payment_method='UPI',
            status='Confirmed',
        )
        Order.objects.create(
            user=self.user,
            product=self.prod2,
            quantity=1,
            order_number='ORD-SEARCH-202',
            payment_method='Card',
            status='Active',
        )
        Order.objects.create(
            user=self.user,
            package=pkg,
            quantity=1,
            order_number='ORD-PKG-303',
            payment_method='Online (Razorpay)',
            status='Confirmed',
        )

        self._login_member(self.user)

        # Full table view renders product/package name, price, date, payment type & Bootstrap table
        resp_all = self.client.get(reverse('user_orders'))
        self.assertEqual(resp_all.status_code, 200)
        self.assertContains(resp_all, 'id="ordersHistoryTable"')
        self.assertContains(resp_all, 'table-responsive')
        self.assertContains(resp_all, 'Product / Package Name')
        self.assertContains(resp_all, 'Payment Type')
        self.assertContains(resp_all, 'Nitro Whey Isolate 2kg')
        self.assertContains(resp_all, 'Gold Elite Plan')
        self.assertContains(resp_all, '4299.00')
        self.assertContains(resp_all, '2999.00')
        self.assertContains(resp_all, 'UPI')
        self.assertContains(resp_all, 'Online (Razorpay)')
        self.assertContains(resp_all, 'Dec 01, 2026')

        # Filter by Order ID using q
        resp_id = self.client.get(reverse('user_orders') + '?q=ORD-SEARCH-202')
        self.assertContains(resp_id, 'ORD-SEARCH-202')
        self.assertContains(resp_id, 'Adjustable Dumbbell 24kg')
        self.assertNotContains(resp_id, 'ORD-SEARCH-101')
        self.assertNotContains(resp_id, 'ORD-PKG-303')

        # Filter by explicit order_id query parameter
        resp_order_param = self.client.get(reverse('user_orders') + '?order_id=ORD-PKG-303')
        self.assertContains(resp_order_param, 'ORD-PKG-303')
        self.assertNotContains(resp_order_param, 'ORD-SEARCH-101')

        # Filter by Date (matches linked Product.date = 2026-12-01)
        resp_date = self.client.get(reverse('user_orders') + '?date=2026-12-01')
        self.assertContains(resp_date, 'ORD-SEARCH-101')
        self.assertNotContains(resp_date, 'ORD-SEARCH-202')

        # Filter by Date string typed into search bar (?q=2026-12-02)
        resp_q_date = self.client.get(reverse('user_orders') + '?q=2026-12-02')
        self.assertContains(resp_q_date, 'ORD-SEARCH-202')
        self.assertNotContains(resp_q_date, 'ORD-SEARCH-101')

        # Non-matching date shows empty filtered state cleanly
        resp_empty = self.client.get(reverse('user_orders') + '?date=2020-01-01')
        self.assertContains(resp_empty, 'No Matching Orders Found')

        # Admin Orders page (/admin-orders/) must handle both Product orders (package=None) and Package orders without NoReverseMatch
        self.client.force_login(self.admin)
        resp_admin_orders = self.client.get(reverse('admin_orders'))
        self.assertEqual(resp_admin_orders.status_code, 200)
        self.assertContains(resp_admin_orders, 'ORD-SEARCH-101')
        self.assertContains(resp_admin_orders, 'ORD-PKG-303')
        self.assertContains(resp_admin_orders, 'Nitro Whey Isolate 2kg')
        self.assertContains(resp_admin_orders, 'Gold Elite Plan')






