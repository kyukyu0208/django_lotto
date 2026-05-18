from django.contrib import admin
from .models import LottoRound, LottoTicket

# 관리자 페이지에서 추첨 기능을 쉽게 실행하기 위한 설정
@admin.register(LottoRound)
class LottoRoundAdmin(admin.ModelAdmin):
    list_display = ['round_number', 'draw_date', 'is_drawn', 'num1', 'num2', 'num3', 'num4', 'num5', 'num6', 'bonus_num']
    actions = ['run_lotto_draw']

    # 관리자 페이지에서 체크박스 선택 후 '로또 추첨하기'를 누르면 실행되는 기능
    @admin.action(description='선택한 회차 로또 추첨하기')
    def run_lotto_draw(self, request, queryset):
        for lotto_round in queryset:
            if not lotto_round.is_drawn:
                lotto_round.draw_numbers() # 우리가 모델에 만든 추첨 함수 실행
                self.message_user(request, f"{lotto_round.round_number}회차 추첨이 완료되었습니다!")
            else:
                self.message_user(request, f"{lotto_round.round_number}회차는 이미 추첨이 완료된 회차입니다.", level='warning')

@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'lotto_round', 'purchase_type', 'winning_result', 'purchase_date']
    list_filter = ['lotto_round', 'purchase_type', 'winning_result']
