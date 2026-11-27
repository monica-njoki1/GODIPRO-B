from models import Account, Transaction, LedgerEntry, db

class LedgerError(Exception):
    pass
class InvalidTransaction(LedgerError):
    pass
class InsufficientFunds(LedgerError):
    pass

def _validate_entries(entries):
    if len(entries) < 2:
        raise InvalidTransaction("A transaction needs at least two entries.")

    debit = 0 
    credit = 0

    for account_id, direction, amount in entries:
         if not isinstance (amount, int) or amount <= 0:
             raise InvalidTransaction("The amount must be positive whole numbers.")
         if direction == 'debit':
            debit += amount
         elif direction == 'credit':
            credit += amount
         else:
            raise InvalidTransaction("Direction must be either debit or credit.")
    if debit != credit:
        raise InvalidTransaction("The debit and credit amounts must be equal.")
    return debit


def post_transaction(idempotency_key, kind, entries, risk_score = 0):
    if not idempotency_key:
        raise InvalidTransaction("idempotency_key is required")
        total = _validate_entries(entries)
        existing = Transaction.query.filter_by(idempotency_key = idempotency_key).first()
        if existing:
            return existing
    try:
        ids = sorted({entry[0] for entry in entries})
        accounts = (
            Account.query.filter(Account.id.in_(ids))
            .order_by (Account.id)
            .with_for_update()
            .all()
        )
        by_id ={a.id: a for a in accounts}
        if len(by_id) != len(ids):
            raise InvalidTransaction("one or more accounts does not exist")
        txn = transaction(
            idempotency_key = idempotency_key,
            kind = kind,
            amount_cents = total,
            risk_core = risk_core,
        ) 
        db.session.add(txt)
        db.session.flush()
        for account_id, direction, amount in entries:
            account = by_id[account_id]   
            if direction == "credit":
                account.balance_cents += amount
            else:
                account.balance_cents -=  amount
            if account.kind == "user" or account.balance_cents < 0:
                raise insufficientFunds("Not enough funds in the account")
    except exception:
            db.session.rollback()
            raise

