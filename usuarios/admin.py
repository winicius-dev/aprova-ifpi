from django.contrib import admin
from .models import Questao, QuestaoRespondida, Conteudo

@admin.register(Conteudo)
class ConteudoAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'disciplina')
    list_filter = ('disciplina',)
    search_fields = ('titulo',)

@admin.register(Questao)
class QuestaoAdmin(admin.ModelAdmin):
    list_display = ('id', 'enunciado_curto', 'ano', 'dificuldade', 'disciplina', 'conteudo', 'correta')
    list_filter = ('ano', 'dificuldade', 'disciplina', 'conteudo')
    search_fields = ('enunciado',)
    fieldsets = (
        (None, {
            'fields': ('enunciado', 'ano', 'dificuldade', 'disciplina', 'conteudo', 'imagem')
        }),
        ('Alternativas', {
            'fields': ('alternativa_a','alternativa_b','alternativa_c','alternativa_d','alternativa_e','correta')
        }),
    )

    def enunciado_curto(self, obj):
        return obj.enunciado[:50] + ('...' if len(obj.enunciado) > 50 else '')
    enunciado_curto.short_description = 'Enunciado'

@admin.register(QuestaoRespondida)
class QuestaoRespondidaAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'questao_curto', 'resposta_marcada', 'acertou', 'xp_ganho', 'respondida_em')
    list_filter = ('acertou', 'respondida_em', 'questao__disciplina')
    search_fields = ('questao__enunciado', 'user__username')

    def questao_curto(self, obj):
        return obj.questao.enunciado[:50] + ('...' if len(obj.questao.enunciado) > 50 else '')
    questao_curto.short_description = 'Questão'
