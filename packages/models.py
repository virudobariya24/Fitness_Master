from django.db import models


class Packages(models.Model):
    """
    Task (4): Model named Packages with fields:
    - title: Package title (e.g. Basic Starter, Gold Pro, VIP Elite)
    - price: Price in currency (e.g. 49.99)
    - duration: Duration of package (e.g. 1 Month, 3 Months, 1 Year)
    - access_hours: Access hours allowed (e.g. 24/7 Access, 6:00 AM - 10:00 PM)
    - instruments: Equipment / Instruments available
    - classes_per_week: Group / specialized classes per week
    - membership_duration: Monthly / Quarterly / Semi-Annual / Annual
    - drinking_package: Free water / Energy drinks / Protein shakes included
    - personal_instructor: Dedicated personal trainer / coach included
    """
    title = models.CharField(
        max_length=150,
        verbose_name="Package Title",
        help_text="Title or name of the package"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price",
        help_text="Package price"
    )
    duration = models.CharField(
        max_length=80,
        verbose_name="Duration",
        help_text="Duration (e.g. 1 Month, 3 Months, 6 Months, 1 Year)"
    )
    access_hours = models.CharField(
        max_length=120,
        verbose_name="Access Hours",
        help_text="Gym access hours (e.g. 24/7 Access, 6 AM - 10 PM)"
    )
    instruments = models.TextField(
        verbose_name="Instruments / Equipment",
        help_text="Equipment and instruments included with this package"
    )
    classes_per_week = models.CharField(
        max_length=80,
        verbose_name="Classes Per Week",
        help_text="Number of classes per week (e.g. 3 Classes/week, Unlimited)"
    )
    membership_duration = models.CharField(
        max_length=80,
        verbose_name="Membership Duration",
        help_text="Billing / commitment duration (e.g. Monthly, Quarterly, Annual)"
    )
    drinking_package = models.CharField(
        max_length=150,
        verbose_name="Drinking Package",
        help_text="Beverage benefits (e.g. Unlimited Mineral Water, Protein Shakes Included, None)"
    )
    personal_instructor = models.CharField(
        max_length=150,
        verbose_name="Personal Instructor",
        help_text="Trainer allocation (e.g. 1-on-1 Dedicated Trainer, 2 Free Sessions/Month, None)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Package"
        verbose_name_plural = "Packages"
        ordering = ['price']

    def __str__(self):
        return f"{self.title} (₹{self.price}) - {self.duration}"


class Order(models.Model):
    """
    Task (1): Order model representing a member's package booking.
    Fields:
    - user: Foreign key to custom User model
    - package: The booked fitness package
    - order_number: Unique tracking reference (e.g. ORD-20261125-1234)
    - package_title: Snapshot of package title at booking time
    - package_price: Snapshot of package price at booking time (in Indian Rupees ₹)
    - package_duration: Snapshot of package duration
    - booking_date: Timestamp of order placement
    - status: Current order status ('Confirmed', 'Active', 'Completed', 'Cancelled')
    - payment_status: Payment state ('Paid', 'Pending', 'Refunded')
    - payment_method: Payment mode (e.g. 'UPI / Online Payment', 'Credit/Debit Card')
    - notes: Optional member or admin remarks
    """
    STATUS_CHOICES = [
        ('Confirmed', 'Confirmed'),
        ('Active', 'Active'),
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
        ('Refunded', 'Refunded'),
    ]

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="Gym Member"
    )
    package = models.ForeignKey(
        Packages,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="Fitness Package"
    )
    order_number = models.CharField(
        max_length=64,
        unique=True,
        verbose_name="Order Reference Number"
    )
    package_title = models.CharField(
        max_length=150,
        verbose_name="Package Title"
    )
    package_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price Paid (₹)"
    )
    package_duration = models.CharField(
        max_length=80,
        verbose_name="Package Duration"
    )
    booking_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Booking Timestamp"
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Confirmed',
        verbose_name="Booking Status"
    )
    payment_status = models.CharField(
        max_length=30,
        choices=PAYMENT_STATUS_CHOICES,
        default='Paid',
        verbose_name="Payment Status"
    )
    payment_method = models.CharField(
        max_length=80,
        default='UPI / Online Payment',
        verbose_name="Payment Method"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Additional Notes"
    )
    razorpay_order_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Razorpay Order ID"
    )
    razorpay_payment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Razorpay Payment ID"
    )
    razorpay_signature = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Razorpay Signature"
    )

    class Meta:
        verbose_name = "Package Booking Order"
        verbose_name_plural = "Package Booking Orders"
        ordering = ['-booking_date']

    def __str__(self):
        return f"Order #{self.order_number} - {self.user.username} ({self.package_title})"


class Product_details(models.Model):
    """
    Task (1): Product_details model with:
    - product: Product title/name (e.g. Optimum Whey Protein, Adjustable Dumbbells)
    - detail: Detailed specifications, description, and features
    - price: Product price in Indian Rupees (₹)
    """
    product = models.CharField(
        max_length=200,
        verbose_name="Product Name",
        help_text="Name of the fitness gear, supplement, or merchandise"
    )
    detail = models.TextField(
        verbose_name="Product Details",
        help_text="Detailed description and specifications of the product"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price (₹)",
        help_text="Product price in Indian Rupees"
    )
    stock = models.PositiveIntegerField(
        default=25,
        verbose_name="Available Stock",
        help_text="Current available units in inventory"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Added Date")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Last Updated")

    class Meta:
        verbose_name = "Product Detail"
        verbose_name_plural = "Product Details"
        ordering = ['-id']

    def __str__(self):
        return f"{self.product} (₹{self.price})"

    @property
    def sku(self):
        return f"FM-PRD-{self.id:04d}"

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def category(self):
        p_lower = self.product.lower()
        if any(w in p_lower for w in ['protein', 'powder', 'nutrition', 'whey', 'nitro', 'isolate']):
            return 'Sports Nutrition'
        elif any(w in p_lower for w in ['dumbbell', 'barbell', 'weight', 'olympic', 'lifting']):
            return 'Gym Equipment'
        elif any(w in p_lower for w in ['tracker', 'band', 'watch', 'mat', 'shaker', 'bottle']):
            return 'Fitness Accessories'
        return 'Fitness Gear'


class MyCart(models.Model):
    """
    Shopping Cart model storing product and fitness package entries tied to a logged-in User.
    Fields:
    - user: ForeignKey to accounts.User
    - product: Nullable ForeignKey to Product_details
    - package: Nullable ForeignKey to Packages
    - item_type: 'product' or 'package'
    - quantity: Number of units / plans
    - price: Unit price in Indian Rupees (₹)
    - added_at / updated_at: Timestamps
    """
    ITEM_TYPE_CHOICES = [
        ('product', 'Product'),
        ('package', 'Package'),
    ]

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name="Member / User"
    )
    product = models.ForeignKey(
        Product_details,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart_items',
        verbose_name="Product"
    )
    package = models.ForeignKey(
        Packages,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart_items',
        verbose_name="Fitness Package"
    )
    item_type = models.CharField(
        max_length=20,
        choices=ITEM_TYPE_CHOICES,
        default='product',
        verbose_name="Item Type"
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="Quantity"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Unit Price (₹)"
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Added At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")

    class Meta:
        verbose_name = "My Cart Item"
        verbose_name_plural = "My Cart Items"
        ordering = ['-added_at']

    def save(self, *args, **kwargs):
        if self.product is not None:
            self.item_type = 'product'
            if self.price is None:
                self.price = self.product.price
        elif self.package is not None:
            self.item_type = 'package'
            if self.price is None:
                self.price = self.package.price
        elif self.price is None:
            self.price = 0
        super().save(*args, **kwargs)

    @property
    def item_title(self):
        if self.product:
            return self.product.product
        if self.package:
            return self.package.title
        return "Fitness Item"

    @property
    def item_subtitle(self):
        if self.product:
            return f"{self.product.category} • SKU: {self.product.sku}"
        if self.package:
            return f"{self.package.duration} • {self.package.membership_duration}"
        return ""

    @property
    def subtotal(self):
        unit_price = self.price if self.price is not None else 0
        return unit_price * self.quantity

    def __str__(self):
        return f"{self.user.username} - {self.item_title} (x{self.quantity})"



