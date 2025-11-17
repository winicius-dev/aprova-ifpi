from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as login_django, logout as logout_django
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from .models import Questao, QuestaoRespondida, Conteudo

def cadastro(request):
    if request.method == 'POST':
        nome = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        senha = request.POST.get('password', '').strip()
        confirm = request.POST.get('confirm_password', '').strip()

        if not nome or len(nome.split()) < 2:
            messages.error(request, "Por favor, insira seu nome completo.")
            return redirect('cadastro')

        if not email:
            messages.error(request, "Por favor, insira um email válido.")
            return redirect('cadastro')

        if len(senha) < 8:
            messages.error(request, "A senha deve ter pelo menos 8 caracteres.")
            return redirect('cadastro')

        if senha != confirm:
            messages.error(request, "As senhas devem ser iguais.")
            return redirect('cadastro')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Este email já está cadastrado.")
            return redirect('cadastro')

        User.objects.create_user(username=email, first_name=nome, email=email, password=senha)
        messages.success(request, "Cadastro realizado com sucesso! Faça login.")
        return redirect('login')

    return render(request, 'cadastro.html')

def login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        senha = request.POST.get("senha", "").strip()
        user = authenticate(request, username=username, password=senha)
        if user:
            login_django(request, user)
            return redirect('questoes')
        messages.error(request, "Nome de usuário ou senha incorretos.")
        return redirect('login')

    return render(request, 'login.html')


@login_required(login_url="/auth/login/")
def logout(request):
    logout_django(request)
    return redirect('login')

@login_required(login_url="/auth/login/")
def questoes(request):
    qs = Questao.objects.all().order_by('id')

    ano = request.GET.get('ano')
    if ano and ano != "TODOS":
        qs = qs.filter(ano=ano)

    dificuldade = request.GET.get('dificuldade')
    if dificuldade and dificuldade != "":
        qs = qs.filter(dificuldade=dificuldade)

    disciplina = request.GET.get('disciplina')
    if disciplina and disciplina != "AMB":
        qs = qs.filter(disciplina=disciplina)

    conteudo_id = request.GET.get('conteudo', "TODOS")
    if conteudo_id != "TODOS":
        try:
            qs = qs.filter(conteudo_id=int(conteudo_id))
        except ValueError:
            pass

    respostas = QuestaoRespondida.objects.filter(user=request.user)
    respondidas_ids = respostas.values_list('questao_id', flat=True)

    status = request.GET.get('status', 'nao')
    if status == 'nao':
        qs = qs.exclude(id__in=respondidas_ids)
    elif status == 'sim':
        qs = qs.filter(id__in=respondidas_ids)

    for q in qs:
        try:
            q.resposta_usuario = respostas.get(questao=q)
        except QuestaoRespondida.DoesNotExist:
            q.resposta_usuario = None

    anos = Questao.objects.values_list('ano', flat=True).distinct().order_by('-ano')
    conteudos = Conteudo.objects.all().order_by('titulo')

    return render(request, "questoes.html", {
        "questoes": qs,
        "anos": anos,
        "conteudos": conteudos,
        "filtro_conteudo": conteudo_id
    })

@login_required(login_url="/auth/login/")
def responder_questao(request, questao_id):
    questao = get_object_or_404(Questao, id=questao_id)

    resposta_usuario, created = QuestaoRespondida.objects.get_or_create(
        user=request.user,
        questao=questao
    )

    if request.method == "POST" and not resposta_usuario.acertou:
        marcada = request.POST.get("resposta")
        resposta_usuario.resposta_marcada = marcada
        resposta_usuario.acertou = (marcada == questao.correta)

        if resposta_usuario.acertou:
            if questao.dificuldade == "F":
                resposta_usuario.xp_ganho = 5
            elif questao.dificuldade == "M":
                resposta_usuario.xp_ganho = 10
            elif questao.dificuldade == "D":
                resposta_usuario.xp_ganho = 15
        else:
            resposta_usuario.xp_ganho = 0

        resposta_usuario.save()

    questao.resposta_usuario = resposta_usuario
    return render(request, "questoes.html", {"questoes": [questao], "anos": [2025]})

@login_required(login_url="/auth/login/")
def conteudos(request):
    conteudos_portugues = Conteudo.objects.filter(disciplina='PORT')
    conteudos_matematica = Conteudo.objects.filter(disciplina='MAT')

    disciplinas = [
        {'nome': 'Português', 'conteudos': conteudos_portugues},
        {'nome': 'Matemática', 'conteudos': conteudos_matematica},
    ]

    return render(request, 'conteudos.html', {'disciplinas': disciplinas})

@login_required(login_url="/auth/login/")
def ranking(request):
    ranking = User.objects.annotate(
        total_xp=Sum('questaorespondida__xp_ganho')
    ).order_by('-total_xp', 'first_name')
    for r in ranking:
        xp = r.total_xp or 0
        r.level = xp // 40
    return render(request, 'ranking.html', {'ranking': ranking})

@login_required(login_url="/auth/login/")
def sobre(request):
    return render(request, 'sobre.html')