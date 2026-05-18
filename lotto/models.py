from django.db import models
from django.contrib.auth.models import User
import random

# 1. 로또 회차 정보를 저장하는 모델 (예: 1회차, 2회차...)
class LottoRound(models.Model):
    round_number = models.IntegerField(unique=True, verbose_name="회차 번호")
    draw_date = models.DateTimeField(auto_now_add=True, verbose_name="추첨일")
    
    # 당첨 번호 6개 + 보너스 번호 (추첨 전에는 빈칸일 수 있으므로 null=True)
    num1 = models.IntegerField(null=True, blank=True)
    num2 = models.IntegerField(null=True, blank=True)
    num3 = models.IntegerField(null=True, blank=True)
    num4 = models.IntegerField(null=True, blank=True)
    num5 = models.IntegerField(null=True, blank=True)
    num6 = models.IntegerField(null=True, blank=True)
    bonus_num = models.IntegerField(null=True, blank=True)
    is_drawn = models.BooleanField(default=False, verbose_name="추첨 완료 여부")

    def __str__(self):
        return f"{self.round_number}회차"

    # [관리자용] 무작위 추첨 기능 함수
    def draw_numbers(self):
        numbers = random.sample(range(1, 46), 7) # 1~45 중 중복없이 7개 뽑기
        self.num1, self.num2, self.num3, self.num4, self.num5, self.num6 = numbers[:6]
        self.bonus_num = numbers[6]
        self.is_drawn = True
        self.save()


# 2. 유저가 구매한 티켓 정보를 저장하는 모델
class LottoTicket(models.Model):
    CHOICES_TYPE = [('A', '자동'), ('M', '수동')]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="구매자")
    lotto_round = models.ForeignKey(LottoRound, on_delete=models.CASCADE, verbose_name="회차")
    purchase_type = models.CharField(max_length=1, choices=CHOICES_TYPE, default='A')
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name="구매 일시")
    
    # 유저가 선택했거나 자동으로 부여된 번호 6개
    n1 = models.IntegerField()
    n2 = models.IntegerField()
    n3 = models.IntegerField()
    n4 = models.IntegerField()
    n5 = models.IntegerField()
    n6 = models.IntegerField()
    
    winning_result = models.CharField(max_length=10, default="미추첨", verbose_name="당첨 결과")

    def __str__(self):
        return f"{self.user.username}의 {self.lotto_round.round_number}회차 티켓 ({self.get_purchase_type_display()})"