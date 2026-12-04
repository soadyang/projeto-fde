from switch.session import COOKIE


def como(client, email):
    """Abre uma sessão da pessoa direto no banco e deixa o cookie no cliente."""
    store = client.app.state.store
    person = store.user_by_email(email)
    assert person is not None, email
    client.cookies.clear()
    client.cookies.set(COOKIE, store.open_session(person["id"]))
    return client
