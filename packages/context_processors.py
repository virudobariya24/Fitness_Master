from django.db.models import Sum
from .models import MyCart


def cart_context(request):
    """
    Provides live MyCart item counts across all user-panel templates.
    """
    cart_count = 0
    cart_distinct_count = 0
    try:
        if request.session.get('is_user_authenticated') and request.session.get('user_id'):
            user_id = request.session.get('user_id')
            qs = MyCart.objects.filter(user_id=user_id)
            cart_distinct_count = qs.count()
            cart_count = qs.aggregate(total=Sum('quantity'))['total'] or 0
    except Exception:
        cart_count = 0
        cart_distinct_count = 0

    return {
        'cart_count': cart_count,
        'cart_distinct_count': cart_distinct_count,
    }
