# Checklist de Demonstração e Plano B · mAInd (T-5.6)

## 1. Antes da apresentação (ensaio offline / sem crédito da IA)

- [x] **Subir servidor sem chave de IA (`MAIND_IA_CHAVE` ausente):** o sistema responde com fallback seguro sem quebrar o chat (`provisoria: True` apenas para `ia`, demais partes reais).
- [x] **Testar perfil `ia_tema_conhecimento`:** `MAIND_PERFIL=ia_tema_conhecimento` e `MAIND_PARTE_CONHECIMENTO=0` validados via `/api/saude` e `/api/mensagem`.
- [x] **Fallback de embeddings:** caso `SentenceTransformer` falhe ou não haja internet para baixar modelo, `conhecimento/src/indice.py` cai automaticamente para `buscar_b1` (TF-IDF).
- [x] **Conversas de exemplo salvas:** `conhecimento/demo/conversas_exemplo.json` contém saídas reais dos 3 casos do roteiro (`pedir_detalhes`, `pedir_exercicio`, `crise`).

## 2. No dia da apresentação

- [ ] Conferir Python/venv ativado e rodar `python -m servidor` na pasta `mAInd/`.
- [ ] Abrir `http://127.0.0.1:8000` e testar `/api/saude` antes da banca/professor chegar.
- [ ] Deixar `conhecimento/demo/roteiro.md`, `conhecimento/demo/conversas_exemplo.json` e o **vídeo do plano B** (T-5.5) abertos para contingência caso a internet ou a API da IA caiam.
- [ ] Se a IA externa falhar durante a demo, mostrar o fallback local + as conversas salvas + o vídeo do plano B.
