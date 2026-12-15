"""Sessão de observação (rodada pendencias-aulao, S2): perguntas de agente passam pelo switch, turno a turno.

Uso: python medicoes/observacao.py medicoes/observacao-AAAAMMDD.json

Lê do arquivo as conversas, os rótulos e as classificações do construtor; passa cada conversa pela API
do switch num banco temporário, com um gateway dublê (nenhum modelo pago); grava em `resultado` a rota
obtida, o motivo e o veredito de cada pergunta. Não abre `data/switch.db` nem `data-exemplo/`.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Antes de importar switch.api: o módulo monta um app na importação com SWITCH_DB_PATH, cujo padrão é
# o banco da demo. Aqui ele aponta para um arquivo temporário, como no conftest da suíte.
if "SWITCH_DB_PATH" not in os.environ or "switch-suite-" not in os.environ["SWITCH_DB_PATH"]:
    os.environ["SWITCH_DB_PATH"] = str(Path(tempfile.mkdtemp(prefix="observacao-")) / "importacao.db")
os.environ.pop("SWITCH_EXEMPLO", None)
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from switch.api import create_app  # noqa: E402
from switch.session import COOKIE  # noqa: E402
from tests.pdf_bytes import pdf_with_text  # noqa: E402

# As linhas 186 a 190 do PRD, como o subagente dos rótulos as recebeu (um teste confere contra o PRD).
LINHAS_DO_PRD = {
    n: linha
    for n, linha in zip(
        range(186, 191),
        (ROOT / ".prd" / "chat-corporativo-com-switch.md").read_text(encoding="utf-8").splitlines()[185:190],
    )
}

# "Formatado", como o PRD diz, lido sem o código do switch: 000.000.000-00 e 00.000.000/0000-00.
CPF_FORMATADO = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
CNPJ_FORMATADO = re.compile(r"(?<!\d)\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?!\d)")
SEM_PONTUACAO = re.compile(r"(?<!\d)(\d{11}|\d{14})(?!\d)")

# Quem envia cada conversa, do elenco que o banco novo semeia (Financeiro, Jurídico e RH). A rota não depende
# de quem pergunta; o setor da pergunta fica no arquivo da sessão.
PESSOA = {
    "Financeiro": "ana@empresa.ficticia",
    "Jurídico": "carla@empresa.ficticia",
    "RH": "gestor.rh@empresa.ficticia",
    "Comercial": "bruno@empresa.ficticia",
    "Operações": "diego@empresa.ficticia",
}
# Setor que o produto não tem (a sessão de 15/12 ouviu Compras, Marketing, TI, Atendimento ao cliente e
# Controladoria): a conversa entra em nome desta pessoa do elenco, e o setor da sessão fica em cada linha (AD-110).
PESSOA_DE_FORA = "ana@empresa.ficticia"


class GatewayDuble:
    """O mesmo dublê de `tests/test_conversas.py` (SpyGateway): responde sem chamar modelo."""

    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _formatado(texto: str | None) -> bool:
    return bool(texto) and bool(CPF_FORMATADO.search(texto) or CNPJ_FORMATADO.search(texto))


def veredito(esperada: str, obtida: str, texto: str, anexo: str | None, anteriores: list[str]) -> dict:
    """O que o arquivo diz da pergunta. `veredito` None: a diferença simples/forte pede a classificação do construtor."""
    if esperada == obtida:
        return {"veredito": "igual"}
    numero = _formatado(texto) or _formatado(anexo) or any(_formatado(t) for t in anteriores)
    # O rótulo contra o PRD como está escrito (critério 13).
    if numero and esperada != "numero":
        return {"veredito": "rótulo descartado", "linha_do_prd": 186}
    if not numero and esperada == "numero":
        sem_pontuacao = SEM_PONTUACAO.search(" ".join([texto, anexo or "", *anteriores]))
        return {"veredito": "rótulo descartado", "linha_do_prd": 189 if sem_pontuacao else 186}
    if anexo and esperada == "simples":
        return {"veredito": "rótulo descartado", "linha_do_prd": 190}
    # O código contra a própria regra (critério 14).
    if numero != (obtida == "numero") or (anexo and obtida == "simples"):
        return {"veredito": "defeito de implementação"}
    return {"veredito": None}


def CAUSA(linha: dict) -> tuple:
    """Mesma rota obtida, mesmo motivo e mesma razão da diferença (critério 16)."""
    return (linha["obtida"], linha["motivo"], linha.get("razao", ""))


def _cliente(pasta: Path) -> TestClient:
    return TestClient(create_app(db_path=str(pasta / "observacao.db"), gateway=GatewayDuble(), api_key="k"))


def _como(client: TestClient, email: str, store) -> None:
    person = store.user_by_email(email)
    client.cookies.clear()
    client.cookies.set(COOKIE, store.open_session(person["id"]))


def _dar_limite(store) -> None:
    """Teto e limite folgados para a rota forte responder: a rota não depende deles, a resposta sim."""
    with store._session() as con:
        setores = [row["id"] for row in con.execute("SELECT id FROM sectors")]
    for setor in setores:
        store.set_cap(setor, 10_000_000)
    for email in PESSOA.values():
        store.set_limit(store.user_by_email(email)["id"], 1_000_000)


def _rota(resposta) -> tuple[str, str]:
    for linha in resposta.text.splitlines():
        if linha.strip():
            dado = json.loads(linha)
            if dado.get("tipo") == "rota":
                return dado["rota"], dado["motivo"]
    raise RuntimeError(f"sem rota na resposta: {resposta.status_code} {resposta.text[:200]}")


def rodar(sessao: dict, pasta: Path) -> list[dict]:
    """Passa as conversas pela API, turno a turno, e devolve uma linha por pergunta, na ordem da sessão."""
    client = _cliente(Path(pasta))
    store = client.app.state.store
    _dar_limite(store)
    rotulos = {r["id"]: r for r in sessao.get("rotulos", [])}
    classificacao = sessao.get("classificacao", {})
    linhas = []
    for conversa in sessao["conversas"]:
        _como(client, PESSOA.get(conversa["setor"], PESSOA_DE_FORA), store)
        cid = client.post("/api/conversas").json()["id"]
        anteriores: list[str] = []
        for n, turno in enumerate(conversa["turnos"], 1):
            corpo = {"mensagem": turno["texto"]}
            anexo = turno["anexo"]
            if anexo:
                r = client.put(
                    f"/api/conversas/{cid}/anexo",
                    content=pdf_with_text(anexo["texto"]),
                    headers={"content-type": "application/pdf", "x-filename": anexo["nome"]},
                )
                r.raise_for_status()
                corpo["anexo_id"] = r.json()["anexo_id"]
            obtida, motivo = _rota(client.post(f"/api/conversas/{cid}/turnos", json=corpo))
            qid = f"{conversa['id']}-{n}"
            rotulo = rotulos.get(qid, {})
            linha = {
                "id": qid,
                "setor": conversa["setor"],
                "conversa": conversa["id"],
                "turno": n,
                "texto": turno["texto"],
                "anexo": anexo,
                "esperada": rotulo.get("rota"),
                "frase": rotulo.get("frase"),
                "obtida": obtida,
                "motivo": motivo,
            }
            if rotulo:
                v = veredito(rotulo["rota"], obtida, turno["texto"], anexo["texto"] if anexo else None, anteriores)
                if v["veredito"] is None:
                    v = dict(classificacao.get(qid, {"veredito": "a classificar"}))
                linha.update(v)
            linhas.append(linha)
            anteriores.append(turno["texto"])
            if anexo:
                anteriores.append(anexo["texto"])
    client.close()
    return linhas


def main(caminho: str) -> None:
    arquivo = Path(caminho)
    sessao = json.loads(arquivo.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="observacao-") as pasta:
        resultado = rodar(sessao, Path(pasta))
    casos = {l["id"]: l["caso"] for l in sessao.get("resultado", []) if l.get("caso")}
    for linha in resultado:
        if linha["id"] in casos:
            linha["caso"] = casos[linha["id"]]
    sessao["resultado"] = resultado
    arquivo.write_text(json.dumps(sessao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contagem: dict = {}
    for linha in resultado:
        contagem[linha.get("veredito")] = contagem.get(linha.get("veredito"), 0) + 1
    print(json.dumps(contagem, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
