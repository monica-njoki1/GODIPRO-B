from flask import Flask
from ledger import InsufficientFunds, deposit, get_or_create_system_account, transfer
from models import Account, db
import pytest


def make_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///:memory:"
    db.init_app(app)
    return app


def make_wallet(name, balance):
    wallet = Account(kind = "user", name = name, balance_cents = balance)
    db.session.add(wallet)
    db.session.commit()
    return wallet

def test_transfer_moves_money():
    app  = make_app()
    with app.app_context():
        db.create_all()
        alice = make_wallet("alice", 50000)
        bob = make_wallet("bob", 0)
        transfer("t1", alice.id, bob.id, 10000)
        transfer("t2", alice.id, bob.id, 20000)
        assert alice.balance_cents == 20000
        assert bob.balance_cents == 30000


def test_cannot_overspend():
    app = make_app()
    with app.app_context():
        db.create_all()
        alice = make_wallet("alice", 1000)
        bob = make_wallet("bob", 0)
        with pytest.raises(InsufficientFunds):
            transfer("t1", alice.id, bob.id, 2000)
            assert alice.balance_cents == 1000
            assert bob.balance_cents == 0


def test_same_key_does_not_pay_twice():
    app = make_app()
    with app.app_context():
        db.create_all()
        alice = make_wallet("alice", 50000)
        bob = make_wallet("bob", 0)
        transfer("t1", alice.id, bob.id, 10000)
        transfer("t1", alice.id, bob.id, 10000)
        assert alice.balance_cents == 40000
        assert bob.balance_cents == 10000


def test_deposit_comes_from_funding():
    app = make_app()
    with app.app_context():
        db.create_all()
        alice = make_wallet("alice", 0)
        deposit("d1", alice.id, 50000)
        funding = get_or_create_system_account("funding")
        assert alice.balance_cents == 50000
        assert funding.balance_cents == -50000
        assert alice.balance_cents + funding.balance_cents == 0
