# mAInd em um contêiner: API + site no mesmo endereço.
#   docker build -t maind .
#   docker run --rm -p 8000:7860 -e MAIND_IA_CHAVE=... maind     → http://127.0.0.1:8000
# A chave do Gemini entra só na hora de rodar (ou como secret da hospedagem), nunca na imagem.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/app HF_HOME=/app/.cache/huggingface \
    MAIND_HOST=0.0.0.0 MAIND_PORTA=7860

WORKDIR /app

# PyTorch só de CPU (bem menor que o padrão, que traz CUDA).
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
# Baixa o modelo de embeddings e calcula os vetores da biblioteca já no build,
# para a primeira mensagem não esperar o download.
RUN python -c "import conhecimento.src.indice as i; assert i.B2_VETORES is not None, i.B2_ERRO" \
 && mkdir -p dados && chown -R 1000:1000 /app

USER 1000
EXPOSE 7860
CMD ["python", "-m", "servidor"]
