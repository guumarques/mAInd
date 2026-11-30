# mAInd

Chatbot de acolhimento para pessoas passando por ansiedade, depressão, estresse e outros sofrimentos. Conversa como um amigo, ajuda a pessoa a entender o que sente e mostra caminhos de apoio. **Não faz diagnóstico e não substitui um profissional.** Em emergência: CVV 188 · SAMU 192.

Projeto da disciplina C318 (Fundamentos de Machine Learning, Inatel).

## Como ligar

Precisa de Python 3.11 ou mais novo.

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows
# source .venv/bin/activate        # Linux / Mac
pip install -r requirements.txt
copy .env.example .env             # Linux / Mac: cp .env.example .env  (depois preencha as chaves)

python -m servidor
```

Abra **http://127.0.0.1:8000**. O mesmo comando liga a API e o site. A documentação das rotas fica em http://127.0.0.1:8000/api/docs.

A chave do Gemini (`MAIND_IA_CHAVE`) é gratuita e se cria em https://aistudio.google.com/apikey. Sem ela, o site funciona, mas a IA responde com frases fixas e o tema fica sem tradução. Na primeira vez, o servidor baixa o modelo de embeddings da biblioteca (cerca de 500 MB), o que pode levar alguns minutos.

**Relatório final:** [`docs/relatorio.md`](docs/relatorio.md)

### Com Docker

```bash
docker build -t maind .
docker run --rm -p 8000:7860 -e MAIND_IA_CHAVE=sua_chave maind
```

Abra **http://127.0.0.1:8000**. A imagem já vem com o modelo de embeddings, então não há download na primeira mensagem. A chave entra só na hora de rodar, nunca na imagem.

### Hospedado (Hugging Face Spaces)

O mesmo `Dockerfile` roda num Space gratuito do Hugging Face, e quem só quer usar o mAInd abre um link, sem instalar nada nem precisar da chave.

1. Crie o Space em https://huggingface.co/new-space (SDK **Docker**, plano gratuito).
2. Em *Settings → Variables and secrets*, crie o secret `MAIND_IA_CHAVE` com a chave do Gemini.
3. Publique o código: `pip install huggingface_hub`, `hf auth login` e `python deploy/publicar_space.py <usuario>/<nome-do-space>`.

O script envia só o que está no último commit, nunca o `.env` nem o banco de conversas. Cuidados: quem tiver o link usa a cota diária gratuita da mesma chave; o Space dorme depois de 48 h sem uso e leva uns minutos para acordar; e as conversas ficam no servidor do Hugging Face, num disco que é apagado a cada reinício.

Para rodar os testes: `python -m pytest`.

## Como funciona

Cada mensagem passa por 5 etapas, nesta ordem:

```
 mensagem ─► 1. SEGURANÇA ─► 2. ENTENDIMENTO ─► 3. CONHECIMENTO ─► 4. CONVERSA ─► 5. REVISÃO ─► site
             crise? resposta   tema e intenção    trechos da         a IA escreve    frase a frase,
             fixa na hora                         biblioteca                         antes de aparecer
```

Cada etapa é uma parte separada, num arquivo em `servidor/partes/`. Durante o desenvolvimento, cada parte começou com uma versão provisória, trocada depois pela real; o site avisa se alguma ainda for provisória. O que cada parte recebe e devolve está em [`CONTRATOS.md`](CONTRATOS.md).

## Pastas

```
servidor/            API (FastAPI), memória da conversa e junção das partes
  partes/            uma parte por arquivo: seguranca, tema, intencao,
                     conhecimento, ia
  contratos.py       formatos que cada parte recebe e devolve
  pipeline.py        ordem das etapas, tratamento de falhas, revisão frase a frase
  memoria.py         conversas em SQLite (dados/conversas.db), apagáveis pelo usuário
  textos.py          textos fixos (resposta de crise e de reserva), nunca gerados pela IA
modelos/tema/        modelo de tema (posts do Reddit + tradução)               · python -m modelos.tema.treinar
modelos/intencao/    modelo de intenção (frases em português)                  · python -m modelos.intencao.treinar
modelos/seguranca/   detector de crise: frases de treino, treino e resultados  · python -m modelos.seguranca.treinar
modelos/ia/          personalidade, instruções e escolha da IA (Gemini)
conhecimento/        biblioteca de textos com fonte, busca e agrupamento        · python -m conhecimento.src.avaliar
ml/risco/            estudo de risco por questionário (Kaggle)                 · ver ml/risco/README.md
docs/relatorio.md    relatório final
docs/seguranca/      protocolo de crise e cuidados éticos e de privacidade
frontend/            o site (HTML/CSS/JS puros)                                  · ver frontend/README.md
experimento/         experimento comparativo das 3 versões                       · ver experimento/README.md
testes/              testes automáticos da plataforma
dados/               banco de conversas local (não vai para o GitHub)
legado/              bot antigo (questionário de 24 perguntas), guardado para a comparação
```

O treino dos modelos (notebooks, dados, modelos salvos) fica fora de `servidor/`, por exemplo em `modelos/<parte>/` e `conhecimento/notebooks/`. Para abrir os notebooks: `pip install jupyter matplotlib`. O arquivo em `servidor/partes/` só carrega o modelo e responde.

## Configuração

Tudo pelo arquivo `.env` (modelo em [`.env.example`](.env.example)). O `.env` guarda chaves de acesso e **nunca vai para o GitHub**. Os principais itens:

| Variável | Para quê |
|---|---|
| `MAIND_PERFIL` | quais partes ficam ligadas: `completo`, `so_ia`, `ia_tema`, `ia_tema_conhecimento` |
| `MAIND_PARTE_<NOME>` | liga ou desliga uma parte específica (`1`/`0`) |
| `MAIND_LIMIAR` | confiança mínima para o bot seguir com o tema |
| `MAIND_GUARDAR_CONVERSAS` | `0` para não gravar nada em disco |
| `MAIND_RETER_DIAS` | conversas paradas há mais dias que isso são apagadas ao ligar (padrão 30) |
| `MAIND_IA_CHAVE` | chave da IA que escreve as respostas |
| `MAIND_HOST` / `MAIND_PORTA` | endereço e porta do servidor (`0.0.0.0` para aceitar conexões de fora, como no Docker) |

## Privacidade

As conversas ficam só no computador onde o servidor roda (`dados/conversas.db`; na versão hospedada, no servidor do Hugging Face, apagado a cada reinício), o botão "Apagar conversa" do chat as remove e as paradas há mais de 30 dias são apagadas sozinhas quando o servidor liga. As mensagens passam pelo Gemini (Google) para a resposta ser escrita; no plano gratuito, o Google pode usá-las, e o site avisa isso antes da primeira conversa. Com `MAIND_GUARDAR_CONVERSAS=0`, nada é gravado.
