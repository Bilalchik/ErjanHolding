from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect

from .models import Category, Estate, Favorite, Feedback, FeedbackResponse, Basket
from .filters import EstateFilter

import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import certifi
print(certifi.where())

def index_view(request):
    parent_categories = Category.objects.filter(parent_category__isnull=True)
    estates = Estate.objects.filter(is_active=True)[:8]
    liked_estates = []  # -> [1, 2, 3, 4, 5]

    basket = Basket.objects.all()

    for i in basket:
        print(i.user)
        print(i.products.all())

    if request.user.is_authenticated:
        liked_estates = Favorite.objects.filter(user=request.user).values_list('estate_id', flat=True)

    return render(
        request=request,
        template_name='main/index.html',
        context={
            "parent_categories": parent_categories,
            "estates": estates,
            "liked_estates": liked_estates
        }
    )


def estate_detail_view(request, estate_pk):
    estate = get_object_or_404(Estate, id=estate_pk)

    recommended_estates = Estate.objects.filter(category=estate.category, city=estate.city).exclude(id=estate.id)

    return render(
        request=request,
        template_name='main/estate_detail.html',
        context={
            "estate": estate,
            "recommended_estates": recommended_estates,
        }
    )


def user_estate_like_view(request, estate_id):
    if not request.user.is_authenticated:
        messages.error(request, 'Войдите в систему')
        return redirect('index')

    estate = get_object_or_404(Estate, id=estate_id)

    like_exist = Favorite.objects.filter(user=request.user, estate=estate).first()

    if not like_exist:
        like = Favorite(
            user=request.user,
            estate=estate
        )
        like.save()
    else:
        like_exist.delete()

    return redirect('index')


def favorite_list_view(request):
    if not request.user.is_authenticated:
        messages.error(request, 'Войдите в систему')
        return redirect('index')

    favorite_estates = Favorite.objects.filter(user=request.user).order_by('-id')


    return render(
        request=request,
        template_name='main/favorite_list.html',
        context={
            'favorite_estates': favorite_estates
        }
    )


def user_estate_feedback_view(request, estate_pk):
    estate = get_object_or_404(Estate, id=estate_pk)

    if request.method == 'POST':
        comment = request.POST['comment']

        Feedback.objects.create(
            user=request.user,
            estate=estate,
            comment=comment
        )

        messages.success(request, 'Комментарий добавлен')
        return redirect('detail', estate.id)


def user_feedback_response_view(request, feedback_id):
    feedback = get_object_or_404(Feedback, id=feedback_id)

    if request.method == 'POST':
        comment = request.POST['comment']

        FeedbackResponse.objects.create(
            user=request.user,
            feedback=feedback,
            comment=comment
        )

        messages.success(request, 'Комментарий добавлен')
        return redirect('detail', feedback.estate.id)


def estate_list_view(request):
    estates = EstateFilter(request.GET, queryset=Estate.objects.filter(is_active=True))

    paginator = Paginator(estates.qs, 2)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request=request,
        template_name='main/estate_list.html',
        context={
            'estates': estates,
            'page_obj': page_obj
        }
    )


@login_required(login_url='user_login')
def add_product_basket_view(request, estate_pk):
    estate = get_object_or_404(Estate, id=estate_pk)
    basket, created = Basket.objects.get_or_create(user=request.user, is_paid=False, defaults={"total_payment": estate.price})
    basket.products.add(estate)

    if not created:
        basket.total_payment += estate.price
        basket.save()

    messages.success(request, 'Товар добавлен в корзину')

    return redirect('detail', estate.id)


def basket_product_list_view(request):
    basket = Basket.objects.filter(user=request.user, is_paid=False).first()

    return render(
        request=request,
        template_name='main/basket_product_list.html',
        context={
            "basket": basket
        }
    )
