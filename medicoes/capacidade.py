"""Refaz a medição de capacidade da rota de número: Ollama direto, sem o switch. Dado sintético."""
import json, statistics, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, ".")
from switch.medicao import load_items, _messages

BASE = "http://localhost:11434"
MODELO = "qwen2.5:7b"
IDS = ("q03", "q04", "q08", "q09", "q10", "q19")
SAIDA = sys.argv[1]


def get(caminho):
    with urllib.request.urlopen(BASE + caminho, timeout=30) as r:
        return json.load(r)


def chat(item):
    corpo = json.dumps({"model": MODELO, "messages": _messages(item), "stream": False}).encode()
    req = urllib.request.Request(BASE + "/api/chat", data=corpo, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=1800) as r:
        d = json.load(r)
    parede = time.perf_counter() - t0
    return {
        "id": item["id"], "parede_s": round(parede, 2), "tokens": d["eval_count"], "prompt_tokens": d.get("prompt_eval_count"),
        "geracao_s": round(d["eval_duration"] / 1e9, 2), "prompt_s": round(d.get("prompt_eval_duration", 0) / 1e9, 2),
        "carga_s": round(d.get("load_duration", 0) / 1e9, 2), "total_s": round(d["total_duration"] / 1e9, 2),
    }


def resumo(nome, linhas, parede_lote):
    tokens = sum(l["tokens"] for l in linhas)
    paredes = sorted(l["parede_s"] for l in linhas)
    r = {
        "teste": nome, "respostas": len(linhas), "tokens": tokens, "media_tokens": round(tokens / len(linhas), 1),
        "mediana_s": round(statistics.median(paredes), 1), "min_s": paredes[0], "max_s": paredes[-1],
        "lote_s": round(parede_lote, 1), "vazao_somada_tps": round(tokens / parede_lote, 2),
        "prompt_s_min_max": [min(l["prompt_s"] for l in linhas), max(l["prompt_s"] for l in linhas)],
    }
    print(json.dumps(r, ensure_ascii=False), flush=True)
    return r


def salvar():
    json.dump(out, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


itens = {i["id"]: i for i in load_items("data/conjunto_medicao.json")}
seis = [itens[i] for i in IDS]
out = {"versao": get("/api/version"), "modelo": MODELO, "testes": [], "linhas": {}}

t0 = time.perf_counter()
aquece = chat(dict(seis[1]))  # carrega o modelo; fica fora das contas
out["aquecimento"] = dict(aquece, parede_total_s=round(time.perf_counter() - t0, 1))
out["ps"] = get("/api/ps")
print("aquecimento", json.dumps(out["aquecimento"]), flush=True)
for m in out["ps"].get("models", []):
    print("ps", m["name"], "size", m["size"], "size_vram", m["size_vram"], "context", m.get("context_length"), flush=True)

t0 = time.perf_counter(); linhas = [chat(i) for _ in range(2) for i in seis]; lote = time.perf_counter() - t0
out["linhas"]["um_por_vez"] = linhas; out["testes"].append(resumo("um por vez, duas rodadas", linhas, lote)); salvar()

for n in (5, 10):
    fila = [seis[k % len(seis)] for k in range(n)]
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=n) as ex:
        linhas = list(ex.map(chat, fila))
    lote = time.perf_counter() - t0
    out["linhas"][f"{n}_juntos"] = linhas; out["testes"].append(resumo(f"{n} ao mesmo tempo", linhas, lote)); salvar()

out["ps_fim"] = get("/api/ps")
json.dump(out, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FIM", flush=True)
