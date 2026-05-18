from django.urls import path
from . import views

urlpatterns = [
    # 127.0.0.1:8000/lotto/ 주소로 들어오면 lotto_main 함수를 실행해라!
    path('', views.lotto_main, name='lotto_main'),
    
    # 로또 구매 버튼을 누르면 buy_ticket 함수를 실행해라!
    path('buy/', views.buy_ticket, name='buy_ticket'),
]