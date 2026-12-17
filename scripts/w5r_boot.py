"""Opção B. Biblioteca padrão até a validação dos bytes. Use junto de w5e_colab."""
import base64
import io
import secrets
from pathlib import Path
import os
import tempfile
import zipfile
if __name__ != "__main__":
    from .w5e_colab import exigir, sha, validar_zip, conferir, MC1, MEMBRO, JSON_MC1, BASE, caminho

NOME = "VAST_Challenge_2026_MC1.zip"
AVISO = "Aguardando sua seleção. Clique em Escolher arquivos abaixo. A execução está pausada de propósito."
V2 = "MANIFESTO-v2.sha256"


def validar_mc(b):
    exigir(sha(b) == MC1, "SHA-256 divergente. Baixe o ZIP oficial intacto e repita a seleção.")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        validar_zip(z)
        exigir(sha(z.read(MEMBRO)) == JSON_MC1, "Hash divergente do JSON original.")
    return b


def entrada(modo, cache, local="", widget=None):
    exigir(modo == "B", "Modo inválido. Este candidato aceita somente B.")
    exigir(not cache.is_symlink(), "Cache inválido. Use uma VM limpa.")
    if local:
        p = caminho(local, "ZIP oficial")
        itens = {p.name: p.read_bytes()}
    elif cache.is_file():
        try:
            b = validar_mc(cache.read_bytes())
            print("Cópia temporária da mesma versão conferida. Nenhuma seleção necessária.")
            return b
        except (ValueError, OSError, zipfile.BadZipFile):
            print("Cache divergente. Selecione novamente o original.", flush=True)
    else:
        itens = None
    if not local:
        if widget is None:
            try:
                from google.colab import files
                widget = files.upload
            except ImportError as exc:
                raise RuntimeError("Em Jupyter, informe o caminho do MC1 na opção avançada e execute novamente.") from exc
        print("Escolha somente "+NOME+" para reconstruir as tabelas do desafio.", flush=True)
        print(AVISO, flush=True)
        # files.upload grava arquivos no diretório corrente. Isole também essa cópia.
        anterior = Path.cwd()
        try:
            with tempfile.TemporaryDirectory(prefix="selecao-") as tmp:
                try:
                    os.chdir(tmp)
                    itens = widget()
                finally:
                    os.chdir(anterior)
        except (KeyboardInterrupt, EOFError, StopIteration, InterruptedError) as exc:
            raise ValueError("Seleção interrompida. Repita a etapa 1.") from exc
    exigir(itens, "Seleção cancelada. Repita a etapa 1 e escolha o ZIP oficial.")
    exigir(len(itens) == 1, "Seleção múltipla ou duplicada. Repita a etapa 1 com um único arquivo.")
    nome, b = next(iter(itens.items()))
    tipo = "ZIP" if zipfile.is_zipfile(io.BytesIO(b)) else "formato desconhecido"
    print("Recebido", Path(nome).name, "·", len(b), "bytes ·", tipo, "· conferência pendente.", flush=True)
    exigir(Path(nome).name == NOME and tipo=="ZIP", "Arquivo errado. Repita a etapa 1 com "+NOME)
    return b


def recursos(b, assinatura, inventario):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        validar_zip(z)
        itens = {i.filename: z.read(i) for i in z.infolist()}
    exigir(set(itens)==set(inventario)|{V2}, "Inventário incompleto ou item extra.")
    verificados = conferir(itens, V2, assinatura)
    exigir(verificados==set(inventario), "Manifesto v2 incompleto.")
    base = conferir(itens, "BASE.sha256", BASE)
    exigir(len(base)==31 and base<=verificados, "Base divergente.")
    return itens


def extrair(dados, b, cache):
    validar_mc(b)
    raiz = Path(tempfile.mkdtemp(prefix="e1r-")).resolve()
    for nome, valor in dados.items():
        p = raiz/nome
        exigir(p.resolve().is_relative_to(raiz), "Caminho inválido.")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as arq:
            arq.write(valor)
        exigir(sha(p.read_bytes()) == sha(valor), "Falha ao salvar "+nome)
    mc = raiz/NOME
    mc.write_bytes(b)
    validar_mc(mc.read_bytes())
    if not cache.is_symlink():
        tmp = cache.with_name(cache.name+"-"+secrets.token_hex(8))
        with tmp.open("xb") as arq:
            arq.write(b)
        tmp.chmod(0o600)
        tmp.replace(cache)
    return raiz, mc
