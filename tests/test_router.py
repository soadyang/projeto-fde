from switch.router import decide

SHORT = "Qual a diferença entre nota de débito e crédito?"


def test_formatted_cpf_in_the_message_is_numero():
    decision = decide("Confira o CPF 123.456.789-00", None, [])
    assert decision.route == "numero"
    assert decision.model_id == "local-qwen"
    assert decision.reason == "havia CPF na mensagem"


def test_formatted_cnpj_in_the_message_is_numero():
    decision = decide("CNPJ 12.345.678/0001-99 no anexo", None, [])
    assert decision.route == "numero"
    assert decision.model_id == "local-qwen"
    assert decision.reason == "havia CNPJ na mensagem"


def test_cnpj_only_in_the_attachment_names_the_attachment():
    decision = decide("resume", "ficha CNPJ 12.345.678/0001-99", [])
    assert decision.route == "numero"
    assert decision.reason == "havia CNPJ no anexo"
    assert decision.model_id == "local-qwen"


def test_cpf_in_an_earlier_turn_stays_on_numero():
    history = ["o CPF é 123.456.789-00", "anotei"]
    decision = decide("resuma em 3 tópicos", None, history)
    assert decision.route == "numero"
    assert decision.reason == "havia CPF na conversa anterior"
    assert decision.model_id == "local-qwen"


def test_unformatted_digits_do_not_take_the_number_route():
    decision = decide("número 12345678900 sem formatação", None, [])
    assert decision.route == "simples"
    assert decision.reason == "pedido curto e direto"


def test_placeholder_cpf_format_is_numero():
    decision = decide("CPF 000.000.000-00", None, [])
    assert decision.route == "numero"
    assert decision.reason == "havia CPF na mensagem"


def test_current_message_wins_over_an_earlier_number():
    decision = decide("CNPJ 12.345.678/0001-99", None, ["123.456.789-00"])
    assert decision.reason == "havia CNPJ na mensagem"


def test_short_direct_request_is_simples():
    assert len(SHORT) == 48
    decision = decide(SHORT, None, [])
    assert decision.route == "simples"
    assert decision.model_id == "cheap-gemini"
    assert decision.reason == "pedido curto e direto"


def test_keyword_and_long_message_and_attachment_are_forte():
    contract = decide("Revise este contrato e aponte riscos trabalhistas", None, [])
    assert contract.route == "forte"
    assert contract.reason == "nenhum dos dois"
    assert contract.model_id == "strong-gemini"

    long_message = decide("a" * 250, None, [])
    assert long_message.route == "forte"

    at_limit = decide("b" * 200, None, [])
    assert at_limit.route == "simples"
    over_limit = decide("c" * 201, None, [])
    assert over_limit.route == "forte"

    with_pdf = decide(SHORT, "Contrato de prestação sem CPF e sem CNPJ", [])
    assert with_pdf.route == "forte"
    assert with_pdf.model_id == "strong-gemini"
    assert with_pdf.reason == "nenhum dos dois"


def test_compareco_stays_simple_and_the_verb_compare_does_not():
    arrived = decide("Como compareço à reunião?", None, [])
    assert arrived.route == "simples"
    assert arrived.reason == "pedido curto e direto"
    without_accent = decide("Como compareco a reuniao?", None, [])
    assert without_accent.route == "simples"
    verb = decide("Compare as duas propostas de fornecedor.", None, [])
    assert verb.route == "forte"
    plural = decide("liste as cláusulas de rescisão", None, [])
    assert plural.route == "forte"


def test_clauses_without_a_number_are_forte():
    decision = decide(
        "liste as cláusulas de rescisão",
        "Contrato de prestação de serviços, sem número.",
        [],
    )
    assert decision.route == "forte"
    assert decision.model_id == "strong-gemini"
    assert decision.reason == "nenhum dos dois"
