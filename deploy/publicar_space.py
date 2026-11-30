"""Publica o mAInd num Space do Hugging Face (Docker).

    pip install huggingface_hub
    hf auth login                                   # token com permissão de escrita
    python deploy/publicar_space.py <usuario>/maind

Envia só o que está no último commit (via `git archive`): o `.env`, o banco de conversas e
outros arquivos locais nunca saem do computador. A chave do Gemini é configurada no próprio
Space, em Settings → Variables and secrets → New secret `MAIND_IA_CHAVE`.
"""
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

RAIZ = Path(__file__).resolve().parents[1]

CABECALHO = """---
title: mAInd
emoji: 💜
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
short_description: Chatbot de acolhimento em saúde mental (projeto acadêmico)
---

"""


def main() -> None:
    if len(sys.argv) != 2 or "/" not in sys.argv[1]:
        sys.exit("uso: python deploy/publicar_space.py <usuario>/<nome-do-space>")
    repo_id = sys.argv[1]

    pacote = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=RAIZ,
                            capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as pasta:
        with tarfile.open(fileobj=io.BytesIO(pacote)) as tar:
            tar.extractall(pasta, filter="data")
        # O Space lê a configuração do cabeçalho do README.
        readme = Path(pasta) / "README.md"
        readme.write_text(CABECALHO + readme.read_text(encoding="utf-8"), encoding="utf-8")

        api = HfApi()
        api.create_repo(repo_id, repo_type="space", space_sdk="docker", exist_ok=True)
        api.upload_folder(repo_id=repo_id, repo_type="space", folder_path=pasta,
                          commit_message="Publica o mAInd", delete_patterns=["*"])
    print(f"Publicado. Página: https://huggingface.co/spaces/{repo_id}")
    usuario, nome = repo_id.split("/")
    print(f"Site (quando o build terminar): https://{usuario.lower()}-{nome.lower()}.hf.space")


if __name__ == "__main__":
    main()
