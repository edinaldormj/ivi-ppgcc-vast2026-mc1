"""Preparação autocontida de E1. A lista de confiança aceita só o pacote histórico."""
import hashlib
import importlib
from importlib import metadata
import inspect
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import zipfile

VERSAO = "W5 v1 · teste E1"
MANIFESTO = "b1cdb53ec5a9f237514410f1173a44ac024f0b6696e3073158595c404460f935"
BASE = "bd210025220a4a353f1bdafe961e28565bf6cb4fb8a3bb49b6c70b4686eaf03f"
MC1 = "364e1d31cc59337f25a0b2c62d1cb59c1252efa82c617327919468c1457b6de8"
JSON_MC1 = "9f19bb5130e7f3380138ad33747036d737525a910584e11908233f3a3ffa7734"
MEMBRO = "VAST_Challenge_2026_MC1/MC1_final_00.json"
EXTRAS = {"altair": "5.5.0", "vl-convert-python": "1.8.0", "Pillow": "11.3.0"}
NUCLEO = ("numpy", "pandas", "ipykernel", "IPython")


def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def caminho(valor, nome):
    p = Path(valor or "").expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"{nome} ausente. Selecione o ZIP ou corrija o caminho absoluto.")
    exigir(p.stat().st_size < 80_000_000, nome+" excede o tamanho previsto para E1.")
    return p


def validar_zip(z):
    nomes = set()
    infos = z.infolist()
    exigir(0 < len(infos) <= 2000 and sum(i.file_size for i in infos) <= 120_000_000,
           "ZIP fora dos limites de E1.")
    for i in infos:
        n = i.filename.rstrip("/")
        exigir(n and not any(c in n for c in ("\\", ":")) and
               all(p not in ("", ".", "..") for p in n.split("/")) and
               not PurePosixPath(n).is_absolute() and i.orig_filename == i.filename,
               "Caminho inseguro no ZIP.")
        exigir(n.casefold() not in nomes, "Caminho duplicado no ZIP.")
        nomes.add(n.casefold())
        modo = stat.S_IFMT(i.external_attr >> 16)
        exigir(modo in (0, stat.S_IFREG, stat.S_IFDIR) and not (i.flag_bits & 1),
               "Link simbólico, arquivo especial ou criptografado no ZIP.")
    exigir(z.testzip() is None, "Falha de CRC no ZIP. Baixe novamente.")


def conferir(arquivos, nome, resumo):
    exigir(sha(arquivos.get(nome, b"")) == resumo,
           "Hash divergente de "+nome+". Selecione o candidato W5 v1 preservado.")
    vistos = set()
    for linha in arquivos[nome].decode("utf-8").splitlines():
        h, item = linha.split("  ", 1)
        exigir(item not in vistos and item in arquivos and sha(arquivos[item]) == h,
               "Hash divergente ou item ausente em "+nome+" • "+item)
        vistos.add(item)
    return vistos


def preparar(pacote, oficial):
    w = caminho(pacote, "Pacote W5")
    mc = caminho(oficial, "MC1")
    exigir(sha(mc.read_bytes()) == MC1, "Hash divergente do ZIP MC1. Use o ZIP oficial intacto.")
    try:
        with zipfile.ZipFile(mc) as z:
            validar_zip(z)
            exigir(MEMBRO in z.namelist() and sha(z.read(MEMBRO)) == JSON_MC1,
                   "Hash divergente do JSON MC1.")
        with zipfile.ZipFile(w) as z:
            validar_zip(z)
            arquivos = [i.filename for i in z.infolist() if not i.is_dir()]
            bases = [n for n in arquivos if PurePosixPath(n).name == "BASE.sha256"]
            exigir(len(bases) == 1, "Raiz W5 ausente ou ambígua. Confira o pacote.")
            prefixo = bases[0][:-len("BASE.sha256")]
            exigir(all(n.startswith(prefixo) for n in arquivos), "Item fora da raiz W5.")
            dados = {n[len(prefixo):]: z.read(n) for n in arquivos}
    except zipfile.BadZipFile as e:
        raise ValueError("ZIP inválido ou CRC divergente. Baixe novamente.") from e
    validos = conferir(dados, "MANIFESTO.sha256", MANIFESTO)
    exigir(validos == set(dados)-{"MANIFESTO.sha256"}, "Arquivos fora do manifesto.")
    base = conferir(dados, "BASE.sha256", BASE)
    exigir({"codigo/src/w5.py", "codigo/w4/col_d/build.py", "codigo/w4/col_c/check.py",
            "atlas/dados.js", "insumos/qs.txt", "logs/cli.json"} <= validos, "Pacote incompleto.")
    # Somente nomes fixados no manifesto autenticado chegam ao disco.
    raiz = Path(tempfile.mkdtemp(prefix="w5e1-")).resolve()
    for nome, conteudo in dados.items():
        p = raiz / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f:
            f.write(conteudo)
    return raiz, mc, {"manifesto": len(validos), "base": len(base), "mc1": sha(mc.read_bytes())}


def escolher(pacote="", oficial=""):
    if pacote or oficial:
        return pacote, oficial
    if os.getenv("W5_PACOTE") or os.getenv("W5_MC1"):
        return os.getenv("W5_PACOTE"), os.getenv("W5_MC1")
    try:
        from google.colab import files
    except ImportError as e:
        raise RuntimeError("Fora do Colab, preencha os dois caminhos dos ZIPs na primeira célula.") from e
    recebidos = files.upload()
    exigir(len(recebidos) == 2, "Selecione os dois ZIPs juntos.")
    pasta = Path(tempfile.mkdtemp(prefix="entradas-"))
    pares = {}
    for b in recebidos.values():
        tipo = "MC1" if sha(b) == MC1 else "W5"
        exigir(tipo not in pares, "Confira o hash do MC1 e selecione um ZIP de cada tipo.")
        p = pasta / (tipo+".zip")
        p.write_bytes(b)
        pares[tipo] = str(p)
    os.environ.update(W5_PACOTE=pares["W5"], W5_MC1=pares["MC1"])
    return pares["W5"], pares["MC1"]


def perfil(instalar=True):
    exigir(sys.version_info >= (3,10), "Use um ambiente Python 3.10 ou mais recente.")
    def versao(nome):
        try:
            return metadata.version(nome)
        except metadata.PackageNotFoundError:
            return None
    antes = {k: versao(k) for k in NUCLEO}
    exigir(all(antes.values()), "Ambiente incompleto. Use um kernel Python com NumPy, pandas e IPython.")
    faltam = [k+"=="+v for k,v in EXTRAS.items() if versao(k) is None]
    if faltam:
        exigir(instalar, "Complementos ausentes. Ative a instalação ou instale "+", ".join(faltam))
        with tempfile.TemporaryDirectory() as pasta:
            lock = Path(pasta)/"nucleo.txt"
            lock.write_text("\n".join(k+"=="+v for k,v in antes.items()), encoding="utf-8")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                                "-c", str(lock), *faltam], check=True)
            except subprocess.CalledProcessError as e:
                raise RuntimeError("Instalação interrompida. Confira rede e conflitos. Reinicie em sessão limpa.") from e
        importlib.invalidate_caches()
    efetivas = {"Python": sys.version.split()[0]}
    for nome in (*NUCLEO, *EXTRAS):
        modulo = {"Pillow":"PIL", "vl-convert-python":"vl_convert"}.get(nome, nome)
        try:
            v = importlib.import_module(modulo).__version__
        except (ImportError, OSError, ValueError, AttributeError) as e:
            raise RuntimeError("Falha ao carregar "+nome+". Reinicie com um ambiente compatível.") from e
        exigir(v == versao(nome) and (nome not in antes or v == antes[nome]),
               "Versão carregada divergente para "+nome+". Reinicie a sessão e execute desde o início.")
        efetivas[nome] = v
    exigir(int(efetivas["altair"].split(".")[0]) >= 5 and
           tuple(map(int, efetivas["vl-convert-python"].split(".")[:2])) >= (1,8),
           "Ambiente incompatível. Use o perfil de complementos numa sessão limpa e reinicie.")
    return efetivas, faltam


def iniciar(raiz, mc):
    codigo = (raiz/"codigo").resolve()
    anterior = os.environ.get("W5E_CODIGO")
    locais = [n for n in sys.modules if n.split(".")[0] in ("src","w4")]
    for n in locais:
        mod = sys.modules[n]
        paths = list(getattr(mod,"__path__",[])) or [getattr(mod,"__file__",None)]
        exigir(anterior and paths and all(p and Path(p).resolve().is_relative_to(anterior) for p in paths),
               "Outra cópia de src ou w4 está carregada. Reinicie o kernel e execute desde o início.")
    for n in locais:
        del sys.modules[n]
    sys.path[:] = [str(codigo)] + [p for p in sys.path if p not in (anterior,str(codigo))]
    os.environ.update(W5_ROOT=str(raiz), MC1_INPUT=str(mc), MC1_REBUILD_NORMAL="1",
                      W5E_CODIGO=str(codigo))
    os.environ.pop("MC1_MARITACA",None)
    importlib.invalidate_caches()
    # Impede colisões com outros pacotes chamados src ou w4.
    import types
    for n in ("src","w4"):
        pacote = types.ModuleType(n)
        pacote.__path__ = [str(codigo/n)]
        pacote.__package__ = n
        sys.modules[n] = pacote
    from src.w5 import Dossier
    return Dossier(raiz)


def comparar(a, b, chave="resumo"):
    if isinstance(b, dict):
        exigir(isinstance(a,dict) and set(a)==set(b), chave)
        for k in b:
            comparar(a[k], b[k], chave+"."+k)
    elif isinstance(b,list):
        exigir(len(a)==len(b),chave)
        for i,v in enumerate(b):
            comparar(a[i],v,chave+str(i))
    elif isinstance(b,float):
        exigir(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10), "Valor divergente em "+chave)
    else:
        exigir(a==b, "Valor divergente em "+chave)


def controles(d):
    from w4.col_c.check import specs
    from src.w3_behavior import model_cell
    resumo = d.summary()
    comparar(resumo,json.loads(d.text("../logs/cli.json")))
    exigir(resumo["unidades"]==dict(rounds=23, messages=912, participants=100)
           and resumo["janelas"]==dict(A=417,B=384,C=55,D=56)
           and resumo["cenarios"]==dict(S0=483,S1=309,S2=483)
           and resumo["posts"]==dict(official_post=28, personal_post=37, anonymous_post=12)
           and resumo["ledger"]==dict(records=102,claims=32,links=158,reviews=49)
           and len(d.events)==27 and len(d.atlas["cases"])==6, "Contagens divergentes.")
    dados = specs(d.root/"atlas","V04")[3]["datasets"]
    tabela, = (v for v in dados.values() if len(v)==132)
    modelos = {"Independência":"E_ind","Referência A":"E_A","Ajuste por agente":"E_covered"}
    celulas, unicos = {}, set()
    zeros = positivos = 0
    for x in tabela:
        chave = x["dimensão"], x["categoria"], x["janela"]
        if chave not in celulas:
            celulas[chave] = model_cell(d.data,d.sha,*chave)["result"]
        m = celulas[chave]
        k = modelos[x["modelo"]]
        esperado = m[k]
        obs = m["O_covered" if k=="E_covered" else "O"]
        n = m["N_covered" if k=="E_covered" else "N_window"]
        r = (obs-esperado)/math.sqrt(esperado) if esperado else None
        comparar([obs,float(esperado),r,n,m["N_window"]], [x["O"],x["E"],x["r"],x["N_coberto"],x["N_janela"]],str(chave))
        unicos.add((*chave,k))
        zeros += int(esperado==0)
        positivos += int(esperado==0 and obs>0)
    exigir((len(celulas),len(unicos),zeros,positivos)==(44,132,16,10),"Grade V04 divergente.")
    for q in ("CF-Q1","CF-Q2","CF-Q3"):
        exigir(len(d.trace(q)[1])>0, "Sem vínculos para "+q)
    return {"V04":len(unicos),"E zero":zeros,"E zero com O positivo":positivos,
            "marcos":len(d.events),"sentinelas":len(d.atlas["cases"]),
            "vínculos":len(d.ledger["links"]),"CLI":"confere"}
