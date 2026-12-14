import json
import os
import secrets
import threading
import time
from pathlib import Path
from urllib.parse import unquote
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from switch.auth import allowed
from switch.avatar import DESCONHECIDA, avatar, parse_cor
from switch.imagem import SEM_IMAGEM, SO_A_PROPRIA, TIPOS, ImagemRecusada, apagar as apagar_imagem, caminho as caminho_imagem
from switch.imagem import conferir as conferir_imagem, gravar as gravar_imagem, ler_corpo
from switch.imagem import url as imagem_url
from switch.conversa import (
    ADMIN_DENIED,
    EMPTY,
    GATEWAY_FAILURE,
    NOT_FOUND,
    NOT_YOURS,
    account_view,
    esta_conversa,
    present_conversation,
    present_historico,
    present_turn,
    turn_lines,
)
from switch.conversa import history as conversation_history
from switch.equipe import ADMIN_NO_READ, NOT_TEAM, ONLY_MANAGER, notice, present_team
from switch.gateway import GatewayError, LiteLLMGateway
from switch.indicators import build as build_indicators, com_real, load_casos, load_medicao
from switch.inicio import ADMIN_HOME, build as build_inicio, home
from switch.jornada import build as build_jornada, dica_do_motivo
from switch.limits import LimitRejected, forte_block, parse_token_amount, usage_counter
from switch.meses import mes_titulo, meses_recentes
from switch.modelos import ONLY_ADMIN as ONLY_ADMIN_MODELOS, build as build_modelos
from switch.page import render_page, render_registros
from switch.pdf import REFUSAL, Rejected, extract_text
from switch.pesquisa import PesquisaInputError, parse_texto, search as search_conversations
from switch.pessoas import DUPLICATE, ONLY_ADMIN as ONLY_ADMIN_PESSOAS, PessoaInputError, parse_edicao, parse_nova, present_pessoa
from switch.pessoas import DEACTIVATED, NOT_FOUND as PESSOA_NOT_FOUND, SELF as SELF_DEACTIVATE
from switch.pessoas import build as build_pessoas
from switch.mudanca import MudancaRecusada
from switch.jornada import so_leitura
from switch.pessoas import SEM_MUDANCA, parse_mudanca
from switch.pricing import cost_usd
from switch.router import decide
from switch.exemplo import MARCA, SO_LEITURA, exemplo_on, preparar
from switch.indicators import build_exemplo as build_indicators_exemplo
from switch.series import SeriesInputError, meses_para_ler, parse_periodo
from switch.series import uso_serie as build_uso_serie
from switch.indicators import META_ATIVAS, META_FRACAO_CUSTO
from switch.series import indicadores_serie as build_indicadores_serie
from switch.series import registros_por_dia
from switch.ranking import build as build_ranking
from switch.usage import SUMMARY_TYPES
from switch.session import (
    COOKIE,
    DENIED,
    HOURS,
    NO_SESSION,
    check_password,
    demo_on,
    demo_password,
    hash_password,
)
from switch.simulador import ONLY_ADMIN as ONLY_ADMIN_SIMULADOR, SimuladorInputError, parse_entrada, simular
from switch.store import PENDING_SEM_SESSAO, Store
from switch.usage import (
    SAFETY,
    UsageInputError,
    parse_event_type,
    machine_from_env,
    parse_machine,
    parse_month,
    parse_rate,
    parse_model_filter,
    parse_events,
    parse_page,
    parse_route_filter,
    pagina_registros,
    present,
    present_registros,
    rate_info,
    report,
    scope_snapshot,
    swap_rows,
    with_brl,
)
from switch.usage import today_local

MEDICAO = "medicoes/20261130T081633329158.json"
# Exemplo (R3b, porta 4): o que grava e o que fica livre; as páginas HTML da V1 não são servidas.
ESCRITA = ("POST", "PUT", "DELETE", "PATCH")
# A busca do chat só lê (decisão do autor de 10/12/2026): responde também no exemplo.
ESCRITA_LIVRE = ("/api/entrar", "/api/sair", "/api/trocar", "/api/pesquisa")
PAGINAS_V1 = ("/uso", "/registros")
ONLY_ADMIN_PANEL = "Só o administrador vê os indicadores."
ONLY_ADMIN_SWAP = "Só quem entrou como administrador troca de pessoa."

MODEL_SECTOR = {
    "setor-financeiro": "financeiro",
    "setor-juridico": "juridico",
    "setor-rh": "rh",
}


class _Web(StaticFiles):
    # O index.html aponta para o bundle do build; sem cache, um build novo chega no próximo carregamento.
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if path in ("", ".", "index.html"):
            response.headers["Cache-Control"] = "no-cache"
        return response


class AttachmentCache:
    def __init__(self):
        self._items: dict[str, tuple[str, float]] = {}
        self._lock = threading.Lock()

    def put(self, email: str, text: str) -> None:
        with self._lock:
            self._items[email.casefold()] = (text, time.monotonic())

    def match(self, email: str, blob: str) -> str | None:
        with self._lock:
            item = self._items.get(email.casefold())
        if not item:
            return None
        text = item[0]
        # The stamp stays so a late chat still sees the PDF. The route does not expire.
        if text and text in blob:
            return text
        return None


def create_app(
    *,
    db_path: str,
    gateway,
    api_key: str,
    web_dir: str | Path | None = None,
    medicao_path: str | Path | None = None,
    evals_path: str | Path | None = None,
) -> FastAPI:
    app = FastAPI()
    # Exemplo (R3b, porta 3): a conferência vem antes de qualquer escrita no arquivo.
    exemplo = exemplo_on()
    preparar(db_path, exemplo)
    store = Store(db_path)
    store.init(seed_cast=not exemplo)
    store.seed_passwords(demo_password())
    app.state.demo = demo_on()
    app.state.exemplo = exemplo
    if exemplo:
        # No exemplo o registro não ganha evento (critério 19): nem a recusa de uma leitura fora do perfil.
        store.add_event = lambda **_: None
        # A troca de pessoa funciona e também não grava em `person_swaps` (decisão do autor de 10/12/2026).
        store.record_swap = lambda *_args, **_kwargs: None
        # Entrar com senha não grava `first_login_at` nem tira a marca de pendente (critérios 7 e 8).
        store.record_first_login = lambda *_args, **_kwargs: None
        store.pending_sql = PENDING_SEM_SESSAO
    app.state.store = store
    app.state.gateway = gateway
    app.state.api_key = api_key
    app.state.cache = AttachmentCache()
    app.state.medicao_path = Path(medicao_path if medicao_path is not None else os.environ.get("SWITCH_MEDICAO", MEDICAO))
    app.state.evals_path = Path(evals_path if evals_path is not None else os.environ.get("SWITCH_EVALS", "evals/casos.jsonl"))

    @app.get("/v1/models")
    def models(request: Request):
        _require_key(request)
        data = [
            {"id": model_id, "object": "model", "owned_by": "switch"}
            for model_id in MODEL_SECTOR
        ]
        return {"object": "list", "data": data}

    @app.post("/v1/chat/completions")
    async def chat(request: Request):
        _require_key(request)
        body = await _json_body(request)
        model = body.get("model")
        if not isinstance(model, str) or model not in MODEL_SECTOR:
            raise HTTPException(status_code=422, detail="Este setor não existe.")
        user = _user(request)
        sector = app.state.store.sector_by_slug(MODEL_SECTOR[model])
        if not allowed(user, sector["slug"]):
            app.state.store.add_event(
                user_id=user["id"],
                sector_id=sector["id"],
                event_type="access_denied",
            )
            raise HTTPException(status_code=403, detail="Você não tem acesso a este setor.")

        messages = body.get("messages")
        if not isinstance(messages, list) or not messages:
            raise HTTPException(status_code=422, detail="Envie uma pergunta.")
        current, history = split_messages(messages)
        blob = "\n".join([current, *history])
        attachment = app.state.cache.match(user["email"], blob)
        question = current.replace(attachment, " ").strip() if attachment and attachment in current else current
        if not question.strip() and not attachment:
            raise HTTPException(status_code=422, detail="Envie uma pergunta.")

        decision = decide(question, attachment, history)
        if decision.route == "forte":
            account = app.state.store.account(user["id"])
            blocked = forte_block(user["role"], account["cap"], account["limit"], account["spent"])
            if blocked:
                app.state.store.add_event(
                    user_id=user["id"],
                    sector_id=sector["id"],
                    event_type="blocked_by_limit",
                    route="forte",
                    route_reason="bloqueado por limite",
                )
                raise HTTPException(status_code=429, detail=blocked)
        return await _complete(
            app,
            body,
            model,
            messages,
            decision.model_id,
            record=(user, sector, decision),
        )

    @app.put("/process")
    async def process(request: Request):
        _require_key(request)
        user = _user(request)
        data = await request.body()
        try:
            text = extract_text(request.headers.get("content-type", ""), data)
        except Rejected:
            app.state.store.add_event(
                user_id=user["id"],
                sector_id=user["sector_id"],
                event_type="attachment_rejected",
            )
            raise HTTPException(status_code=422, detail=REFUSAL) from None
        app.state.cache.put(user["email"], text)
        filename = unquote(request.headers.get("x-filename") or "")
        return {"page_content": text, "metadata": {"source": filename}}

    @app.post("/api/entrar")
    async def entrar(request: Request):
        body = await _maybe_json(request)
        email = body.get("email")
        senha = body.get("senha")
        if not isinstance(email, str) or not isinstance(senha, str):
            raise HTTPException(status_code=401, detail=DENIED)
        person, stored = request.app.state.store.login_row(email)
        # A senha é conferida antes do estado: a demora não diz se a pessoa existe nem se foi desativada.
        if not check_password(senha, stored) or person is None or person["deactivated_at"] is not None:
            raise HTTPException(status_code=401, detail=DENIED)
        request.app.state.store.record_first_login(person["id"])
        return _opened(request, person)

    @app.post("/api/sair")
    def sair(request: Request):
        request.app.state.store.close_session(request.cookies.get(COOKIE) or "")
        response = Response(status_code=204)
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="lax")
        return response

    @app.get("/api/sessao")
    def sessao(request: Request):
        person = _viewer(request)
        return {
            "pessoa": _pessoa(person),
            "entrou_como": _entrou_como(person),
            "demo": _demo(request, _quem_entrou(person)),
            "frase_seguranca": SAFETY,
            "exemplo": request.app.state.exemplo,
        }

    @app.put("/api/perfil/cor")
    async def perfil_cor(request: Request):
        # A cor é da pessoa que a sessão vê (critério 22); nada mais da pessoa muda por aqui.
        viewer = _viewer(request)
        try:
            cor = parse_cor(await _maybe_body(request))
        except ValueError:
            return JSONResponse(status_code=422, content={"detail": DESCONHECIDA, "campo": "cor"})
        return {"pessoa": _pessoa(request.app.state.store.set_avatar_color(viewer["id"], cor))}

    # ------------------------------------------------------------ a imagem do avatar (R3c, porta 7)

    @app.put("/api/perfil/imagem")
    async def perfil_imagem(request: Request):
        # Só a própria pessoa, com a sessão aberta pela senha (critério 39); o tipo sai dos bytes (37, 38).
        viewer = _dona_da_imagem(request)
        try:
            dados = await ler_corpo(request.stream())
            extensao = conferir_imagem(dados)
        except ImagemRecusada as exc:
            return JSONResponse(status_code=exc.status, content={"detail": exc.detail})
        store = request.app.state.store
        gravar_imagem(store.path, viewer["id"], extensao, dados)
        person = store.set_avatar_image(viewer["id"], extensao)
        # A anterior sai depois que a nova está gravada (critério 36).
        apagar_imagem(store.path, viewer["id"], menos=extensao)
        return {"pessoa": _pessoa(person)}

    @app.delete("/api/perfil/imagem")
    def perfil_imagem_remover(request: Request):
        viewer = _dona_da_imagem(request)
        store = request.app.state.store
        person = store.set_avatar_image(viewer["id"], None)
        apagar_imagem(store.path, viewer["id"])
        return {"pessoa": _pessoa(person)}

    @app.delete("/api/pessoas/{email}/imagem")
    def pessoa_imagem_remover(request: Request, email: str):
        # Critério 40: o administrador remove; não envia por outra pessoa.
        viewer = _admin_pessoas(request)
        store = request.app.state.store
        target = store.user_by_email(email)
        if target is None:
            raise HTTPException(status_code=404, detail=PESSOA_NOT_FOUND)
        person = store.set_avatar_image(target["id"], None)
        apagar_imagem(store.path, target["id"])
        return present_pessoa(person, viewer["email"])

    @app.get("/api/avatares/{user_id}")
    def avatar_imagem(request: Request, user_id: int):
        # Critério 41: quem tem sessão vê; o tipo é o gravado, e o navegador não adivinha outro.
        _viewer(request)
        store = request.app.state.store
        person = store._person(user_id)
        extensao = person.get("avatar_image") if person else None
        if extensao not in TIPOS:
            raise HTTPException(status_code=404, detail=SEM_IMAGEM)
        arquivo = caminho_imagem(store.path, user_id, extensao)
        if not arquivo.is_file():
            raise HTTPException(status_code=404, detail=SEM_IMAGEM)
        return Response(
            content=arquivo.read_bytes(),
            media_type=TIPOS[extensao],
            headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private"},
        )

    @app.get("/api/como-funciona")
    def como_funciona(request: Request):
        # Os três perfis leem o mesmo corpo; nada é gravado, nem para o administrador (critérios 1 e 2).
        _viewer(request)
        return build_jornada()

    @app.get("/api/elenco")
    def elenco(request: Request):
        _swapper(request)
        return {"elenco": [_pessoa(person) for person in request.app.state.store.cast()]}

    @app.post("/api/trocar")
    async def trocar(request: Request):
        viewer = _swapper(request)
        body = await _maybe_json(request)
        email = body.get("email")
        target, _stored = (
            request.app.state.store.login_row(email) if isinstance(email, str) else (None, None)
        )
        if target is None or target["deactivated_at"] is not None:
            raise HTTPException(status_code=404, detail="Esta pessoa não existe.")
        # Porta 2: a sessão nova guarda quem entrou; uma troca de dentro de outra copia a origem.
        actor = _quem_entrou(viewer)
        request.app.state.store.close_session(request.cookies.get(COOKIE) or "")
        response = _opened(request, target, origin=None if target["id"] == actor["id"] else actor)
        # Porta 3: a troca que deu certo, inclusive a volta, fica no registro do administrador.
        request.app.state.store.record_swap(actor["id"], target["id"])
        return response

    @app.get("/api/conversas")
    def listar_conversas(request: Request):
        viewer = _chatter(request)
        rows = request.app.state.store.conversations(viewer["id"])
        return {"conversas": [_com_leitura(present_historico(row), row, viewer) for row in rows], "aviso": notice(viewer["role"])}

    @app.post("/api/conversas", status_code=201)
    def criar_conversa(request: Request):
        viewer = _chatter(request)
        conversation_id = request.app.state.store.create_conversation(viewer["id"], viewer["sector_id"], viewer["role"])
        return {"id": conversation_id}

    @app.get("/api/conversas/{conversation_id}")
    def abrir_conversa(request: Request, conversation_id: int):
        viewer = _chatter(request)
        row = _own(request, viewer, conversation_id)
        rate = _rate()
        turns = request.app.state.store.turns(conversation_id)
        return {
            **_com_leitura(present_conversation(row), row, viewer),
            "turnos": [present_turn(turn, rate) for turn in turns],
            "esta_conversa": esta_conversa(turns),
            "cotacao": rate_info(rate),
        }

    @app.put("/api/conversas/{conversation_id}/anexo")
    async def anexar(request: Request, conversation_id: int):
        viewer = _chatter(request)
        _writable(_own(request, viewer, conversation_id), viewer)
        data = await request.body()
        try:
            text = extract_text(request.headers.get("content-type", ""), data)
        except Rejected:
            request.app.state.store.add_event(
                user_id=viewer["id"],
                sector_id=viewer["sector_id"],
                event_type="attachment_rejected",
            )
            raise HTTPException(status_code=422, detail=REFUSAL) from None
        name = unquote(request.headers.get("x-filename") or "").strip() or "anexo.pdf"
        attachment_id = request.app.state.store.add_attachment(conversation_id, name, text)
        return {"anexo_id": attachment_id, "nome": name}

    @app.post("/api/conversas/{conversation_id}/turnos")
    async def perguntar(request: Request, conversation_id: int):
        viewer = _chatter(request)
        _writable(_own(request, viewer, conversation_id), viewer)
        store = request.app.state.store
        body = await _maybe_json(request)
        raw = body.get("mensagem")
        question = raw.strip() if isinstance(raw, str) else ""
        attachment = None
        attachment_id = body.get("anexo_id")
        if attachment_id is not None:
            if isinstance(attachment_id, bool) or not isinstance(attachment_id, int):
                raise HTTPException(status_code=422, detail="Anexe o arquivo de novo.")
            attachment = store.attachment(conversation_id, attachment_id)
            if attachment is None:
                raise HTTPException(status_code=422, detail="Anexe o arquivo de novo.")
        if not question and attachment is None:
            raise HTTPException(status_code=422, detail=EMPTY)

        earlier = store.turns(conversation_id)
        decision = decide(question, attachment["text"] if attachment else None, conversation_history(earlier))
        if decision.route == "forte":
            account = store.account(viewer["id"])
            blocked = forte_block(viewer["role"], account["cap"], account["limit"], account["spent"])
            if blocked:
                store.add_event(
                    user_id=viewer["id"],
                    sector_id=viewer["sector_id"],
                    event_type="blocked_by_limit",
                    route="forte",
                    route_reason="bloqueado por limite",
                )
                raise HTTPException(status_code=429, detail=blocked)
        lines = turn_lines(
            store=store,
            gateway=request.app.state.gateway,
            user=viewer,
            conversation_id=conversation_id,
            question=question,
            attachment=attachment,
            decision=decision,
            earlier=earlier,
            rate=_rate(),
        )
        return StreamingResponse(lines, media_type="application/x-ndjson")

    @app.get("/api/equipe")
    def equipe(request: Request, pessoa: str | None = None):
        viewer = _manager(request)
        people, conversations = request.app.state.store.team(viewer["sector_id"], viewer["id"])
        return present_team(people, conversations, pessoa, viewer["sector_id"])

    @app.get("/api/equipe/conversas/{conversation_id}")
    def ler_conversa(request: Request, conversation_id: int):
        viewer = _manager(request)
        store = request.app.state.store
        row = store.conversation(conversation_id)
        if row is None:
            raise HTTPException(status_code=404, detail=NOT_FOUND)
        author = store.team_author(conversation_id, viewer["sector_id"], viewer["id"])
        if author is None:
            _deny(request, viewer, NOT_TEAM)
        rate = _rate()
        return {
            **present_conversation(row),
            "pessoa": {"email": author["email"], "nome": author["name"]},
            "turnos": [present_turn(turn, rate) for turn in store.turns(conversation_id)],
            "cotacao": rate_info(rate),
        }

    @app.post("/api/pesquisa")
    async def pesquisar(request: Request):
        # O texto vem no corpo e não é gravado: a pesquisa não cria evento nem toca em `updated_at` (critério 12).
        viewer = _chatter(request)
        try:
            texto = parse_texto(await _maybe_body(request))
        except PesquisaInputError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        return search_conversations(texto, request.app.state.store.search_turns(viewer["id"]))

    @app.get("/api/conta")
    def conta(request: Request):
        viewer = _chatter(request)
        rate = _rate()
        return {**account_view(request.app.state.store, viewer, rate), "cotacao": rate_info(rate)}

    @app.get("/api/inicio")
    def inicio(request: Request):
        viewer = _viewer(request)
        if viewer["role"] == "admin":
            _deny(request, viewer, ADMIN_HOME)
        store = request.app.state.store
        month_key = parse_month(None)
        snap = scope_snapshot(store.snapshot(month_key), viewer)
        payload = report(snap["sectors"], snap["users"], snap["events"], month=month_key, machine_monthly_usd=None)
        rate = _rate()
        shown = with_brl(build_inicio(viewer=viewer, conta=account_view(store, viewer, rate), payload=payload), rate)
        shown["cotacao"] = rate_info(rate)
        return shown

    @app.get("/api/indicadores")
    def indicadores(request: Request, month: str | None = None):
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail=ONLY_ADMIN_PANEL)
        try:
            month_key = parse_month(month)
        except UsageInputError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        store = request.app.state.store
        snap = store.snapshot(month_key)
        payload = report(snap["sectors"], snap["users"], snap["events"], month=month_key, machine_monthly_usd=None)
        rate = _rate()
        if request.app.state.exemplo:
            # Exemplo: só o que sai do banco de exemplo, sem medição, casos, baseline nem meta (critério 21).
            shown = with_brl(build_indicators_exemplo(payload, store.number_route_models(), rate), rate)
            shown["cotacao"] = rate_info(rate)
            return shown
        panel = build_indicators(
            payload,
            load_medicao(request.app.state.medicao_path),
            load_casos(request.app.state.evals_path),
            store.number_route_models(),
            rate,
        )
        shown = com_real(panel, rate)
        shown["cotacao"] = rate_info(rate)
        return shown

    @app.get("/api/simulador")
    def simulador(
        request: Request,
        pessoas: str | None = None,
        licenca_usd: str | None = None,
        perguntas_dia: str | None = None,
    ):
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail=ONLY_ADMIN_SIMULADOR)
        try:
            entrada = parse_entrada(pessoas, licenca_usd, perguntas_dia)
        except SimuladorInputError as exc:
            return JSONResponse(status_code=422, content={"detail": str(exc), "campo": exc.campo})
        rate = _rate()
        shown = simular(entrada, load_medicao(request.app.state.medicao_path), rate)
        shown["cotacao"] = rate_info(rate)
        return shown

    @app.get("/api/modelos")
    def modelos(request: Request):
        # Só leitura e sem banco: nada é gravado, nem o 403 vira `access_denied` (critérios 1 e 2).
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail=ONLY_ADMIN_MODELOS)
        return build_modelos(_rate())

    @app.get("/api/uso")
    def api_uso(
        request: Request,
        month: str | None = None,
        machine_monthly_usd: str | None = None,
        events: str | None = None,
    ):
        return _usage(request, month, machine_monthly_usd, events)

    @app.put("/api/setores/{slug}/teto")
    async def put_cap(request: Request, slug: str):
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail="Só o administrador define o teto do setor.")
        sector = request.app.state.store.sector_by_slug(slug)
        if sector is None:
            raise HTTPException(status_code=404, detail="Este setor não existe.")
        body = await _object_body(request)
        try:
            tokens = parse_token_amount(body.get("monthly_cap_tokens"), allow_null=False)
            return request.app.state.store.set_cap(sector["id"], tokens)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/pessoas")
    def listar_pessoas(request: Request):
        viewer = _admin_pessoas(request)
        rows, sectors = request.app.state.store.people()
        return build_pessoas(rows, sectors, viewer["email"])

    @app.post("/api/pessoas", status_code=201)
    async def criar_pessoa(request: Request):
        viewer = _admin_pessoas(request)
        store = request.app.state.store
        _rows, sectors = store.people()
        try:
            entrada = parse_nova(await _maybe_body(request), {s["slug"] for s in sectors})
        except PessoaInputError as exc:
            return JSONResponse(status_code=422, content={"detail": str(exc), "campo": exc.campo})
        password = demo_password()
        try:
            created = store.create_person(
                name=entrada["nome"],
                email=entrada["email"],
                role=entrada["perfil"],
                sector_slug=entrada["setor"],
                password_hash=hash_password(password) if password else None,
                job_title=entrada["cargo"],
            )
        except MudancaRecusada as exc:
            # Um gestor por setor (R3c, porta 4): a mesma recusa de promover e mover.
            return JSONResponse(status_code=422, content=exc.recusa)
        if created is None:
            return JSONResponse(status_code=409, content={"detail": DUPLICATE, "campo": "email"})
        return present_pessoa(created, viewer["email"])

    @app.put("/api/pessoas/{email}")
    async def editar_pessoa(request: Request, email: str):
        # Porta 6: corpo parcial; o campo ausente não muda. O 403 não grava evento, como nas outras rotas de pessoas.
        viewer = _admin_pessoas(request)
        body = await _maybe_body(request)
        try:
            changes = parse_edicao(body)
        except PessoaInputError as exc:
            return JSONResponse(status_code=422, content={"detail": str(exc), "campo": exc.campo})
        mudanca = parse_mudanca(body)
        try:
            person, decisao = request.app.state.store.update_person(email, changes, mudanca)
        except MudancaRecusada as exc:
            # Porta 2: a mesma `recusa` da prévia; nada do pedido foi gravado (critério 29).
            return JSONResponse(status_code=422, content=exc.recusa)
        if person is None:
            raise HTTPException(status_code=404, detail=PESSOA_NOT_FOUND)
        shown = present_pessoa(person, viewer["email"])
        if decisao is not None and decisao.mudou:
            shown["limite_devolvido"] = decisao.devolve
            shown["bonus_futuro_devolvido"] = decisao.devolve_futuro
        return shown

    @app.get("/api/pessoas/{email}/mudanca")
    def previa_mudanca(request: Request, email: str, perfil: str | None = None, setor: str | None = None):
        # Porta 2: a prévia não grava nada; o 403 não grava evento, como nas outras rotas de pessoas.
        _admin_pessoas(request)
        mudanca = {key: value for key, value in (("perfil", perfil), ("setor", setor)) if value is not None}
        if not mudanca:
            return JSONResponse(status_code=422, content={"detail": SEM_MUDANCA, "campo": "setor"})
        decisao = request.app.state.store.preview_change(email, mudanca)
        if decisao is None:
            raise HTTPException(status_code=404, detail=PESSOA_NOT_FOUND)
        return decisao.previa()

    @app.post("/api/pessoas/{email}/desativar")
    def desativar_pessoa(request: Request, email: str):
        viewer = _admin_pessoas(request)
        if email.strip().casefold() == viewer["email"].casefold():
            raise HTTPException(status_code=422, detail=SELF_DEACTIVATE)
        person, returned = request.app.state.store.deactivate_person(email)
        if person is None:
            raise HTTPException(status_code=404, detail=PESSOA_NOT_FOUND)
        return {**present_pessoa(person, viewer["email"]), "limite_devolvido": returned}

    @app.put("/api/pessoas/{email}/limite")
    async def put_limit(request: Request, email: str):
        viewer = _viewer(request)
        if viewer["role"] != "gestor":
            raise HTTPException(status_code=403, detail="Só o gestor do setor define o limite.")
        target = request.app.state.store.user_by_email(email)
        if target is None:
            raise HTTPException(status_code=404, detail="Esta pessoa não existe.")
        if target["role"] == "admin":
            raise HTTPException(status_code=422, detail="O administrador não tem limite neste setor.")
        if target["sector_id"] != viewer["sector_id"]:
            raise HTTPException(status_code=403, detail="Só o gestor do setor define o limite.")
        if target["deactivated_at"] is not None:
            raise HTTPException(status_code=422, detail=DEACTIVATED)
        body = await _object_body(request)
        try:
            tokens = parse_token_amount(body.get("monthly_limit_tokens"), allow_null=True)
            return request.app.state.store.set_limit(target["id"], tokens)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.post("/api/pessoas/{email}/bonus")
    async def post_person_bonus(request: Request, email: str):
        viewer = _viewer(request)
        if viewer["role"] != "gestor":
            raise HTTPException(status_code=403, detail="Só o gestor do setor dá o bônus.")
        target = request.app.state.store.user_by_email(email)
        if target is None:
            raise HTTPException(status_code=404, detail="Esta pessoa não existe.")
        if target["role"] == "admin":
            raise HTTPException(status_code=422, detail="O administrador não tem limite neste setor.")
        if target["sector_id"] != viewer["sector_id"]:
            raise HTTPException(status_code=403, detail="Só o gestor do setor dá o bônus.")
        if target["deactivated_at"] is not None:
            raise HTTPException(status_code=422, detail=DEACTIVATED)
        tokens, month = await _bonus_input(request)
        try:
            return request.app.state.store.add_user_bonus(target["id"], tokens, month)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.post("/api/setores/{slug}/bonus")
    async def post_sector_bonus(request: Request, slug: str):
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail="Só o administrador sobe o teto do mês.")
        sector = request.app.state.store.sector_by_slug(slug)
        if sector is None:
            raise HTTPException(status_code=404, detail="Este setor não existe.")
        tokens, month = await _bonus_input(request)
        try:
            return request.app.state.store.add_sector_bonus(sector["id"], tokens, month)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/registros")
    def api_registros(
        request: Request,
        month: str | None = None,
        event_type: str | None = None,
        route: str | None = None,
        pessoa: str | None = None,
        modelo: str | None = None,
        page: str | None = None,
    ):
        return _registros(request, month, event_type, route, pessoa, modelo, page=page)

    @app.get("/registros")
    def registros_page(
        request: Request,
        month: str | None = None,
        event_type: str | None = None,
        route: str | None = None,
    ):
        # A página da V1 continua com os quatro tipos de hoje: a troca é da tela nova.
        payload = _registros(request, month, event_type, route, trocas=False)
        return HTMLResponse(render_registros(payload, user_email=""))

    @app.get("/uso")
    def uso_page(
        request: Request,
        month: str | None = None,
        machine_monthly_usd: str | None = None,
    ):
        payload = _usage(request, month, machine_monthly_usd)
        return HTMLResponse(
            render_page(
                payload,
                user_email="",
                machine_query=payload.get("machine_monthly_usd") or "",
            )
        )

    # ------------------------------------------------------------ produto com dados de exemplo (R3b)

    @app.middleware("http")
    async def so_leitura(request: Request, call_next):
        # Porta 4: a recusa do exemplo é decidida aqui, antes de qualquer rota, para rota nova nascer fechada.
        if request.app.state.exemplo:
            path = request.url.path
            if request.method in ESCRITA and path not in ESCRITA_LIVRE:
                return JSONResponse(status_code=403, content={"detail": SO_LEITURA})
            if request.method == "GET" and path == "/api/simulador":
                return JSONResponse(status_code=403, content={"detail": SO_LEITURA})
            if path in PAGINAS_V1:
                return JSONResponse(status_code=404, content={"detail": "Not Found"})
        return await call_next(request)

    @app.get("/api/ambiente")
    def ambiente(request: Request):
        exemplo_ligado = request.app.state.exemplo
        return {"exemplo": exemplo_ligado, "marca": MARCA if exemplo_ligado else None}

    # ------------------------------------------------------------ séries no tempo (R3b)

    @app.get("/api/uso/serie")
    def uso_serie(request: Request, periodo: str | None = None, month: str | None = None):
        # O mesmo alcance de GET /api/uso (critério 3); a janela e a soma são do `series` (porta 5).
        viewer = _viewer(request)
        try:
            chosen = parse_periodo(periodo)
            month_key = parse_month(month)
        except (SeriesInputError, UsageInputError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        hoje = today_local()
        first, last = meses_para_ler(chosen, month_key, hoje)
        snap = scope_snapshot(request.app.state.store.snapshot_between(first, last), viewer)
        return build_uso_serie(snap["events"], chosen, month_key, hoje, _rate())

    @app.get("/api/indicadores/serie")
    def indicadores_serie(request: Request, periodo: str | None = None, month: str | None = None):
        # Só o administrador, com o 403 de GET /api/indicadores (critério 29); metas só no medido (critério 28).
        viewer = _viewer(request)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail=ONLY_ADMIN_PANEL)
        try:
            chosen = parse_periodo(periodo)
            month_key = parse_month(month)
        except (SeriesInputError, UsageInputError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        hoje = today_local()
        first, last = meses_para_ler(chosen, month_key, hoje)
        snap = request.app.state.store.snapshot_between(first, last)
        meta_custo, meta_ativas = None, None
        if not request.app.state.exemplo:
            medicao = load_medicao(request.app.state.medicao_path)
            meta_custo = None if medicao is None else medicao["licenca_min"] * META_FRACAO_CUSTO
            meta_ativas = META_ATIVAS
        return build_indicadores_serie(snap["users"], snap["events"], chosen, month_key, hoje, _rate(), meta_custo, meta_ativas)

    @app.get("/api/uso/ranking")
    def uso_ranking(request: Request, month: str | None = None):
        # O alcance de GET /api/uso (critério 41); a contagem e a ordem são do `ranking` (porta 8).
        viewer = _viewer(request)
        try:
            month_key = parse_month(month)
        except UsageInputError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        snap = scope_snapshot(request.app.state.store.snapshot(month_key), viewer)
        shown = build_ranking(snap["events"], colaborador=viewer["role"] == "colaborador")
        _com_meses(shown, month_key)
        return shown

    # O front construído fica na raiz; as rotas acima, registradas antes, têm precedência.
    web = Path(web_dir if web_dir is not None else os.environ.get("SWITCH_WEB_DIR", "web/dist"))
    if (web / "index.html").is_file():
        app.mount("/", _Web(directory=web, html=True), name="web")

    return app


async def _complete(app, body, model, messages, model_id, record):
    try:
        text, prompt_tokens, completion_tokens = app.state.gateway.complete(model_id, messages)
    except GatewayError:
        raise HTTPException(status_code=502, detail=GATEWAY_FAILURE) from None
    total = prompt_tokens + completion_tokens
    user, sector, decision = record
    app.state.store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type="turn",
        route=decision.route,
        route_reason=decision.reason,
        model_id=decision.model_id,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        cost_usd=float(cost_usd(decision.model_id, prompt_tokens, completion_tokens)),
    )
    account = app.state.store.account(user["id"])
    counter, warning = usage_counter(
        user["role"], account["cap"], account["limit"], account["spent"]
    )
    visible = text + footer(decision, prompt_tokens, completion_tokens, total, counter, warning)
    if body.get("stream") is True:
        return StreamingResponse(_sse(visible, model), media_type="text/event-stream")
    return _completion(visible, model, prompt_tokens, completion_tokens, total)


def _require_key(request: Request) -> None:
    expected = request.app.state.api_key or ""
    got = _bearer(request.headers.get("authorization"))
    if not expected or not got or not secrets.compare_digest(got, expected):
        raise HTTPException(status_code=401, detail="Credencial inválida.")


def _bearer(header: str | None) -> str:
    if not header:
        return ""
    scheme, _, value = header.partition(" ")
    if scheme.lower() != "bearer":
        return ""
    return value.strip()


def _user(request: Request) -> dict:
    email = (request.headers.get("x-openwebui-user-email") or "").strip()
    user = request.app.state.store.user_by_email(email)
    if user is None or user["deactivated_at"] is not None:
        raise HTTPException(status_code=401, detail="Não reconheço este usuário.")
    return user


def _viewer(request: Request) -> dict:
    user = request.app.state.store.session_user(request.cookies.get(COOKIE) or "")
    if user is None:
        raise HTTPException(status_code=401, detail=NO_SESSION)
    return user


def _chatter(request: Request) -> dict:
    viewer = _viewer(request)
    if viewer["role"] == "admin":
        request.app.state.store.add_event(
            user_id=viewer["id"], sector_id=viewer["sector_id"], event_type="access_denied"
        )
        raise HTTPException(status_code=403, detail=ADMIN_DENIED)
    return viewer


def _deny(request: Request, viewer: dict, detail: str):
    request.app.state.store.add_event(
        user_id=viewer["id"], sector_id=viewer["sector_id"], event_type="access_denied"
    )
    raise HTTPException(status_code=403, detail=detail)


def _manager(request: Request) -> dict:
    """Sessão, depois perfil: só o gestor passa, antes de qualquer conferência do id."""
    viewer = _viewer(request)
    if viewer["role"] == "admin":
        _deny(request, viewer, ADMIN_NO_READ)
    if viewer["role"] != "gestor":
        _deny(request, viewer, ONLY_MANAGER)
    return viewer


def _own(request: Request, viewer: dict, conversation_id: int) -> dict:
    row = request.app.state.store.conversation(conversation_id)
    if row is None:
        raise HTTPException(status_code=404, detail=NOT_FOUND)
    if row["user_id"] != viewer["id"]:
        request.app.state.store.add_event(
            user_id=viewer["id"], sector_id=viewer["sector_id"], event_type="access_denied"
        )
        raise HTTPException(status_code=403, detail=NOT_YOURS)
    return row


def _com_leitura(shown: dict, row: dict, viewer: dict) -> dict:
    """`somente_leitura` e `aviso` da conversa da pessoa (R3c, porta 5)."""
    aviso = so_leitura(row, viewer)
    return {**shown, "somente_leitura": aviso is not None, "aviso": aviso}


def _writable(row: dict, viewer: dict) -> None:
    """Porta 5: a conversa só para leitura recusa pergunta e anexo com 409, antes de modelo, turno ou evento."""
    aviso = so_leitura(row, viewer)
    if aviso is not None:
        raise HTTPException(status_code=409, detail=aviso)


def _admin_pessoas(request: Request) -> dict:
    """Sessão, depois perfil; o 403 não grava evento, como nas outras telas do administrador (AD-036)."""
    viewer = _viewer(request)
    if viewer["role"] != "admin":
        raise HTTPException(status_code=403, detail=ONLY_ADMIN_PESSOAS)
    return viewer


def _swapper(request: Request) -> dict:
    """Sessão, depois `SWITCH_DEMO`, depois quem entrou: só o administrador troca, mesmo vendo outra pessoa (critério 33)."""
    viewer = _viewer(request)
    if not request.app.state.demo:
        raise HTTPException(status_code=404, detail="Not Found")
    if _quem_entrou(viewer)["role"] != "admin":
        raise HTTPException(status_code=403, detail=ONLY_ADMIN_SWAP)
    return viewer


def _dona_da_imagem(request: Request) -> dict:
    """Sessão, depois a origem: a sessão nascida do atalho de troca não mexe na imagem (critério 39)."""
    viewer = _viewer(request)
    if viewer.get("origin") is not None:
        raise HTTPException(status_code=403, detail=SO_A_PROPRIA)
    return viewer


def _quem_entrou(person: dict) -> dict:
    """Quem entrou com a senha: a origem da sessão, ou a própria pessoa vista."""
    return person.get("origin") or person


def _entrou_como(person: dict) -> dict | None:
    """Porta 7: quem entrou, só quando a pessoa vista é outra."""
    origin = person.get("origin")
    return None if origin is None else {"nome": origin["name"], "email": origin["email"]}


def _demo(request: Request, entrou: dict) -> bool:
    """O atalho existe com `SWITCH_DEMO` e só para quem entrou como administrador (critério 32)."""
    return bool(request.app.state.demo) and entrou["role"] == "admin"


def _pessoa(person: dict) -> dict:
    return {
        "email": person["email"],
        "nome": person["name"],
        "perfil": person["role"],
        "setor": person.get("sector_name"),
        "setor_slug": person.get("sector_slug"),
        "inicio": home(person["role"]),
        "cargo": person.get("job_title"),
        "avatar": avatar(person["email"], person.get("avatar_color"), imagem_url(person.get("id"), person.get("avatar_image"), person.get("avatar_image_at"))),
    }


def _opened(request: Request, person: dict, origin: dict | None = None) -> JSONResponse:
    token = request.app.state.store.open_session(person["id"], None if origin is None else origin["id"])
    response = JSONResponse(
        {
            "pessoa": _pessoa(person),
            "entrou_como": None if origin is None else {"nome": origin["name"], "email": origin["email"]},
            "demo": _demo(request, origin or person),
            "exemplo": request.app.state.exemplo,
        }
    )
    response.set_cookie(
        COOKIE,
        token,
        max_age=HOURS * 3600,
        path="/",
        httponly=True,
        samesite="lax",
    )
    return response


async def _maybe_json(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


async def _maybe_body(request: Request):
    """O corpo como veio; `None` quando não é JSON. Quem chama decide o que é inválido."""
    try:
        return await request.json()
    except Exception:
        return None


def _rate():
    return parse_rate(os.environ.get("SWITCH_USD_BRL"))


def _usage(request: Request, month: str | None, machine_raw: str | None, events: str | None = None):
    viewer = _viewer(request)
    try:
        month_key = parse_month(month)
        machine = parse_machine(machine_raw)
        com_eventos = parse_events(events)
    except UsageInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    if machine is None:
        machine = machine_from_env(os.environ.get("SWITCH_MACHINE_MONTHLY_USD"))
    snap = scope_snapshot(request.app.state.store.snapshot(month_key), viewer)
    payload = report(
        snap["sectors"],
        snap["users"],
        snap["events"],
        month=month_key,
        machine_monthly_usd=machine,
    )
    rate = _rate()
    shown = present(payload, viewer)
    # Porta 2 do plano `pontos-abertos-20261214`: com `events=0`, o mesmo corpo sem a lista do mês.
    if not com_eventos:
        shown.pop("events", None)
    shown = with_brl(shown, rate)
    shown["cotacao"] = rate_info(rate)
    _com_meses(shown, month_key)
    return shown


def _com_meses(shown: dict, month_key: str) -> None:
    """Os meses que a tela oferece e o subtítulo do mês pedido (critério 66)."""
    atual = parse_month(None)
    shown["meses"] = meses_recentes(atual)
    shown["mes_titulo"] = mes_titulo(month_key, atual)


def _registros(request, month, event_type, route, pessoa=None, modelo=None, trocas=True, page=None):
    viewer = _viewer(request)
    try:
        month_key = parse_month(month)
        kind = parse_event_type(event_type)
        chosen = parse_route_filter(route)
        model = parse_model_filter(modelo)
        pagina = parse_page(page)
    except UsageInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    snap = scope_snapshot(request.app.state.store.snapshot(month_key), viewer)
    payload = report(
        snap["sectors"],
        snap["users"],
        snap["events"],
        month=month_key,
        machine_monthly_usd=None,
    )
    # As trocas de pessoa vão só para o administrador; o alcance é o da pessoa vista (critérios 35 e 36).
    swaps = swap_rows(request.app.state.store.person_swaps(month_key)) if trocas and viewer["role"] == "admin" else None
    rate = _rate()
    shown = present_registros(payload, viewer, kind, chosen, pessoa, model, swaps, page=pagina)
    # O gráfico do registro (R3b, S4): do mesmo recorte da tabela, no mesmo pedido (critérios 33 e 36).
    # A troca de pessoa entra como quinto tipo só onde a lista a traz: para o administrador (critério 34).
    # Com `page`, sai da lista filtrada inteira, antes do corte (porta 1 do plano `pontos-abertos-20261214`).
    tipos = SUMMARY_TYPES if swaps is None else (*SUMMARY_TYPES, "person_swap")
    por_dia = registros_por_dia(shown["events"], month_key, tipos)
    if pagina is not None:
        shown["events"] = pagina_registros(shown["events"], pagina)
    shown = with_brl(shown, rate)
    for event in shown.get("events", []):
        event["motivo_dica"] = dica_do_motivo(event.get("route_reason")) if event.get("event_type") == "turn" else None
    shown["cotacao"] = rate_info(rate)
    _com_meses(shown, month_key)
    shown["por_dia"] = por_dia
    return shown


async def _bonus_input(request: Request) -> tuple[int, str]:
    body = await _object_body(request)
    try:
        tokens = parse_token_amount(body.get("tokens"), allow_null=False)
        month = parse_month(body.get("month"))
    except (LimitRejected, UsageInputError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return tokens, month


async def _object_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=422, detail="Informe um número inteiro de tokens.") from None
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail="Informe um número inteiro de tokens.")
    return body


async def _json_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=422, detail="Envie uma pergunta.") from None
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail="Envie uma pergunta.")
    return body


def split_messages(messages: list) -> tuple[str, list[str]]:
    last_user = None
    for index, message in enumerate(messages):
        if isinstance(message, dict) and message.get("role") == "user":
            last_user = index
    if last_user is None:
        return "", [_content(message) for message in messages]
    current = _content(messages[last_user])
    history = [_content(message) for index, message in enumerate(messages) if index != last_user]
    return current, history


def _content(message) -> str:
    if not isinstance(message, dict):
        return ""
    content = message.get("content") or ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                parts.append(part.get("text") or "")
        return "\n".join(parts)
    return ""


ROUTE_LABEL = {"numero": "número", "simples": "simples", "forte": "forte"}


def footer(decision, prompt_tokens: int, completion_tokens: int, total: int, counter: str, warning: str | None) -> str:
    text = (
        f"\n\nRota: {ROUTE_LABEL[decision.route]}\n"
        f"Motivo: {decision.reason}\n"
        f"Modelo: {decision.model_id}\n"
        f"Tokens: {prompt_tokens} + {completion_tokens} = {total}\n"
        f"{counter}"
    )
    if warning:
        text += f"\n{warning}"
    return text


def _completion(text, model, prompt_tokens, completion_tokens, total) -> dict:
    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": text},
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total,
        },
    }


def _sse(text: str, model: str):
    chunk = {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion.chunk",
        "model": model,
        "choices": [{"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": None}],
    }
    done = {
        "id": chunk["id"],
        "object": "chat.completion.chunk",
        "model": model,
        "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
    }
    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps(done, ensure_ascii=False)}\n\n"
    yield "data: [DONE]\n\n"


def _default_gateway() -> LiteLLMGateway:
    return LiteLLMGateway(
        os.environ.get("LITELLM_BASE_URL", "http://litellm:4000"),
        os.environ.get("LITELLM_API_KEY", ""),
    )


app = create_app(
    db_path=os.environ.get("SWITCH_DB_PATH", "data/switch.db"),
    gateway=_default_gateway(),
    api_key=os.environ.get("SWITCH_API_KEY", ""),
)
