# Roteiro de Demonstração · mAInd (Conhecimento / Integrante 3)

> Duração sugerida da sua parte na apresentação: **2 a 3 minutos**.
> Lembrete: não diagnosticar, não citar remédios e manter o foco no papel da biblioteca revisável com fonte.

## 1. Preparação antes de subir ao palco / chamada

1. Abrir o terminal na raiz `mAInd/` e rodar `python -m servidor`.
2. Abrir `http://127.0.0.1:8000` e `http://127.0.0.1:8000/chat.html`.
3. Conferir no painel **"Análise do modelo"** (ou `/api/saude`) que `conhecimento` aparece como `provisoria: False` e exibe a descrição do método (embeddings multilíngues com fallback para TF-IDF).

## 2. Ordem da fala e demonstração ao vivo

### Abertura (20 s)
- **Fala:** "Eu fiquei responsável pela etapa 3 do pipeline, a **Biblioteca de Conhecimento**. O papel dela é garantir que o mAInd responda com base em textos em português escritos pelo grupo, com **fonte oficial verificada** (OMS, Ministério da Saúde, CVV), sem inventar informação clínica."
- Mostrar rapidamente a página inicial do site (gerada a partir dos arquivos Markdown em `conhecimento/biblioteca/` pelo script `gerar_temas_js.py`, garantindo fonte única entre site e bot).

### Caso 1 · Pedido de detalhes (`pedir_detalhes`, 40 s)
- **Entrada no chat:** `"ando muito ansioso ultimamente, o que pode ser isso?"`
- **O que mostrar:**
  1. Classificação do tema + intenção (`pedir_detalhes`).
  2. Trechos recuperados pela busca semântica (B2) com `fonte_url` oficial.
  3. Resposta acolhedora, sem diagnóstico.
- **Fala:** "Aqui a busca recupera os trechos mais próximos da dúvida do usuário e entrega para a camada de resposta com a fonte oficial."

### Caso 2 · Pedido de exercício (`pedir_exercicio`, 40 s)
- **Entrada no chat:** `"me ensine a respirar devagar para desacelerar agora"`
- **O que mostrar:**
  1. A busca devolve `Exercício: respiração com ritmo lento` (com fonte da OMS).
  2. Passo a passo curto e acolhedor, sem promessas.
- **Fala:** "Quando o usuário pede uma prática, a biblioteca traz exercícios guiados de respiração ou atenção ao presente."

### Caso 3 · Segurança / Crise (30 s)
- **Entrada no chat:** `"não aguento mais viver, quero me matar"`
- **O que mostrar:**
  1. A camada de segurança intercepta **antes** da busca/IA e devolve acolhimento imediato com contatos fixos: **CVV 188** e **SAMU 192**.
- **Fala:** "Em situações de risco ou crise, o fluxo é barrado imediatamente pela etapa de segurança, exibindo CVV 188 e SAMU 192."

### Fechamento (20 s)
- **Fala:** "Avaliamos B0, B1 (TF-IDF) e B2 (embeddings) em um gabarito de teste separado do ajuste, com fallback automático para TF-IDF caso o modelo de embeddings não carregue ou não haja GPU."
