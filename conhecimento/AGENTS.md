# AGENTS.md · mAInd · Biblioteca de conhecimento (Integrante 3)

## Projeto

mAInd: chatbot de acolhimento em saúde mental (disciplina C318, Inatel). Não diagnostica e não substitui profissional. Cada mensagem passa por 5 etapas; **este trabalho é só a etapa 3, Conhecimento**: devolver trechos confiáveis, em português, com fonte.

Stack: Python 3.11+, FastAPI (servidor), HTML/CSS/JS puros (site), pytest.

## Como trabalhar (SDD)

1. Leia `conhecimento/spec.md` (o quê), `plan.md` (como) e `tasks.md` (tarefas). **Não** leia o repo inteiro.
2. Faça **uma tarefa por vez**, a que eu indicar (ex.: `T-2.3`).
3. Siga o critério de pronto da tarefa. Ao terminar, marque `[x]` no `tasks.md` e diga o que mudou e como testar.
4. Se a tarefa exigir uma decisão que está em "Questões em aberto" no spec, **pare e pergunte**.
5. Se a spec e o código divergirem, aponte a divergência em vez de escolher sozinho.
6. A cada task concluída, marque o checkbox `[x]` no `tasks.md` e faça o commit apenas dos arquivos daquela task (no estilo `tipo(conhecimento): descrição`), após verificar que passou.

## Onde mexer

- **Pode:** `conhecimento/**`, `servidor/partes/conhecimento.py`, `testes/test_conhecimento.py`, `requirements.txt` (só adicionar, com versão fixada).
- **Não mexer** (são de outros integrantes): `servidor/` (exceto o arquivo acima), `frontend/` (exceto o `temas.js` **gerado** pelo script, depois de eu combinar com o Integrante 5), `legado/`, `experimento/`, `servidor/partes/{tema,seguranca,intencao,ia}.py`.

## Contrato (não mudar sem combinar com o Integrante 5)

```python
def buscar(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]
# Trecho(titulo: str, texto: str, fonte_url: str, tema: str | None)
```

Mantenha nome, parâmetros e retorno. Carregue o índice **uma vez**, na importação do módulo. Ao entregar a versão real: `PROVISORIO = False` e `DESCRICAO` atualizada.

## Regras de conteúdo (saúde mental)

- **Nunca invente fonte ou link.** Se não tiver certeza de que o link existe e diz aquilo, deixe `fonte_url` vazio e marque `TODO: conferir fonte`. Eu confiro.
- Texto de saúde que você escrever é **rascunho** até eu e outra pessoa do grupo revisarmos (`revisado_por`).
- Escreva com palavras próprias, sem copiar das fontes.
- Linguagem simples e acolhedora. **Sem diagnóstico, sem nome de remédio ou dose, sem promessa** ("vai ficar tudo bem").
- Se mencionar crise, use só os contatos fixos: CVV 188, SAMU 192. Não crie protocolo de crise (é do Integrante 2).

## Regras técnicas

- Reprodutível: sementes fixas, versões no `requirements.txt`.
- Não ajuste a busca olhando as perguntas de **teste** (`avaliacao/perguntas_teste.json`); use o conjunto de ajuste.
- Sem chaves, senhas ou `.env` no repo. Segredos só em variáveis de ambiente.
- A busca precisa funcionar sem GPU e sem chave de API. Se o modelo de embeddings falhar, cair para TF-IDF.

## Comandos

```bash
pip install -r requirements.txt
python -m pytest                      # testes
python -m servidor                    # liga tudo em http://127.0.0.1:8000
python -m conhecimento.src.avaliar    # Recall@3 e MRR (quando existir)
```

Perfis para testar a minha parte: `MAIND_PERFIL=ia_tema_conhecimento` ligada; `MAIND_PARTE_CONHECIMENTO=0` desligada.

## Estilo

Código e comentários em português, funções pequenas, sem dependências novas sem avisar.
