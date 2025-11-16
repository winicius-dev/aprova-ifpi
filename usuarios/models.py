from django.db import models
from django.contrib.auth.models import User

DIFICULDADE_CHOICES = [
    ('F', 'Fácil'),
    ('M', 'Médio'),
    ('D', 'Difícil'),
]

DISCIPLINA_CHOICES = [
    ('PORT', 'Português'),
    ('MAT', 'Matemática'),
]

class Conteudo(models.Model):
    disciplina = models.CharField(max_length=4, choices=DISCIPLINA_CHOICES)
    titulo = models.CharField(max_length=200)
    descricao = models.TextField(blank=True)
    video_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.titulo} ({self.get_disciplina_display()})"

class Questao(models.Model):
    enunciado = models.TextField()
    ano = models.PositiveIntegerField(default=2025)
    dificuldade = models.CharField(max_length=1, choices=DIFICULDADE_CHOICES)
    disciplina = models.CharField(max_length=4, choices=DISCIPLINA_CHOICES)
    conteudo = models.ForeignKey(Conteudo, on_delete=models.SET_NULL, null=True, blank=True)
    imagem = models.ImageField(upload_to='questoes/', blank=True, null=True)

    alternativa_a = models.TextField()
    alternativa_b = models.TextField()
    alternativa_c = models.TextField()
    alternativa_d = models.TextField()
    alternativa_e = models.TextField()

    correta = models.CharField(
        max_length=1,
        choices=[('A','A'),('B','B'),('C','C'),('D','D'),('E','E')],
        default='A'
    )

    def __str__(self):
        return f"{self.enunciado[:50]}..."

    def get_alternativas(self):
        return {
            'A': self.alternativa_a,
            'B': self.alternativa_b,
            'C': self.alternativa_c,
            'D': self.alternativa_d,
            'E': self.alternativa_e,
        }

class QuestaoRespondida(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    questao = models.ForeignKey(Questao, on_delete=models.CASCADE)
    resposta_marcada = models.CharField(max_length=1)
    acertou = models.BooleanField(default=False)
    xp_ganho = models.IntegerField(default=0)
    respondida_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'questao')