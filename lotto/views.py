from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import LottoRound, LottoTicket
import random

# 1. 로또 메인 페이지 (회차 목록 및 구매 화면)
def lotto_main(request):
    # 가장 최근에 만든 회차 하나를 가져옵니다.
    current_round = LottoRound.objects.order_by('-round_number').first()
    
    # 로그인한 유저라면 자신이 구매한 티켓 목록을 가져옵니다.
    my_tickets = []
    if request.user.is_authenticated and current_round:
        my_tickets = LottoTicket.objects.filter(user=request.user, lotto_round=current_round)
        
        # 만약 해당 회차가 추첨 완료되었다면, 내 티켓들의 당첨 결과를 즉시 계산해서 업데이트합니다.
        if current_round.is_drawn:
            for ticket in my_tickets:
                if ticket.winning_result == "미추첨":
                    ticket.winning_result = check_winning(ticket, current_round)
                    ticket.save()

    context = {
        'current_round': current_round,
        'my_tickets': my_tickets,
    }
    return render(request, 'lotto/main.html', context)


# 2. 복권 구매 처리 로직
@login_required(login_url='/admin/login/') # 로그인 안 가 있으면 장고 로그인 화면으로 보냅니다.
def buy_ticket(request):
    if request.method == 'POST':
        current_round = LottoRound.objects.order_by('-round_number').first()
        if not current_round:
            return redirect('lotto_main')
            
        purchase_type = request.POST.get('purchase_type') # 'A'(자동) 또는 'M'(수동)
        
        if purchase_type == 'A':
            # 자동 구매: 1~45 중 무작위 6개 숫자를 뽑아 정렬
            numbers = sorted(random.sample(range(1, 46), 6))
        else:
            # 수동 구매: 사용자가 화면에서 입력한 숫자 6개를 가져옴
            try:
                numbers = [
                    int(request.POST.get('n1')),
                    int(request.POST.get('n2')),
                    int(request.POST.get('n3')),
                    int(request.POST.get('n4')),
                    int(request.POST.get('n5')),
                    int(request.POST.get('n6'))
                ]
                numbers.sort()
            except (TypeError, ValueError):
                return redirect('lotto_main') # 입력 값이 올바르지 않으면 새로고침

        # 데이터베이스에 티켓 저장
        LottoTicket.objects.create(
            user=request.user,
            lotto_round=current_round,
            purchase_type=purchase_type,
            n1=numbers[0], n2=numbers[1], n3=numbers[2],
            n4=numbers[3], n5=numbers[4], n6=numbers[5]
        )
        
    return redirect('lotto_main')


# [내부 함수] 당첨 등수 계산 알고리즘
def check_winning(ticket, lotto_round):
    # 관리자가 뽑은 당첨 번호 6개를 셋(Set)으로 만듭니다.
    win_numbers = {lotto_round.num1, lotto_round.num2, lotto_round.num3, lotto_round.num4, lotto_round.num5, lotto_round.num6}
    # 내가 구매한 번호 6개를 셋으로 만듭니다.
    my_numbers = {ticket.n1, ticket.n2, ticket.n3, ticket.n4, ticket.n5, ticket.n6}
    
    # 교집합을 이용해 몇 개가 일치하는지 계산합니다.
    match_count = len(win_numbers.intersection(my_numbers))
    
    if match_count == 6:
        return "1등"
    elif match_count == 5:
        # 5개가 맞고, 남은 숫자가 보너스 번호와 같은지 확인
        if lotto_round.bonus_num in my_numbers:
            return "2등"
        return "3등"
    elif match_count == 4:
        return "4등"
    elif match_count == 3:
        return "5등"
    else:
        return "낙첨(꽝)"