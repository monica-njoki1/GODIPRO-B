from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event

db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key = True)
    phone = db.Column(db.String(20), unique = True, nullable = False)
    kyc_status = db.Column(db.String(20), nullable = False, default = "pending" )
    created_at = db.Column(db.DateTime(timezone = True), nullable = False, default = utcnow)


class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable = True)
    kind = db.Column(db.String(10), nullable = False, default = "user")
    name = db.Column(db.String (60), nullable = False, default = "wallet")
    currency = db.Column(db.String(3), nullable = False, default = "AMO")
    balance_cents = db.Column(db.BigInteger, nullable = False, default = 0)
    created_at = db.Column(db.DateTime(timezone = True), nullable = False, default = utcnow)


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key = True)
    idempotency_key = db.Column(db.String(100), unique = True, nullable = False)
    kind = db.Column(db.String(20), nullable = False)
    status = db.Column(db.String(20), nullable = False, default = "completed")
    amount_cents = db.Column(db.BigInteger, nullable = False)
    risk_score = db.Column(db.Integer, nullable = False, default = 0)
    created_at = db.Column(db.DateTime(timezone = True), nullable = False, default = utcnow)


class LedgerEntry(db.Model):
    __tablename__ = "ledger_entries"

    id = db.Column(db.Integer, primary_key = True)
    transaction_id = db.Column(db.Integer, db.ForeignKey("transactions.id"), nullable = False)
    account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), nullable = False)
    direction = db.Column(db.String(6), nullable = False)
    accounts_cents = db.Column(db.BigInteger, nullable = False)
    created_at = db.Column(db.DateTime(timezone = True), nullable = False, default = utcnow)


@event.listens_for(LedgerEntry, "before_update")
def block_update(mapper, connection, target):
    raise RuntimeError("ledger entry cannot be changed")

