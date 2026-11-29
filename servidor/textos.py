"""Textos fixos do bot: nunca passam pela IA.

`RESPOSTA_CRISE` segue o protocolo de crise (`docs/seguranca/protocolo_crise.md`).
Qualquer mudança nele passa pela aprovação do grupo.
"""

RESPOSTA_CRISE = (
    "Obrigado por me contar. Sinto muito que você esteja passando por isso, e você não precisa "
    "enfrentar esse momento sem apoio. O mais importante agora é falar com uma pessoa: ligue para o "
    "CVV no 188 (gratuito, 24 horas) ou converse pelo chat em cvv.org.br. Se você estiver em perigo "
    "agora ou já tiver se machucado, ligue 192 (SAMU) ou vá ao pronto-socorro mais próximo. "
    "Se isso estiver acontecendo com alguém próximo, fique perto dessa pessoa e procurem esses "
    "contatos juntos. Eu sou uma IA e não substituo esse apoio, mas continuo aqui com você."
)

# Usada quando alguma parte falha, a IA não responde ou a revisão barra a resposta.
RESPOSTA_RESERVA = (
    "Desculpa, tive um problema para responder agora, mas continuo aqui com você. "
    "Pode me contar de novo, com suas palavras, o que está acontecendo? "
    "Se precisar conversar com alguém agora, o CVV atende 24h pelo 188."
)
