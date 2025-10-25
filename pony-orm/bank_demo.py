from pony.orm import Database, Required, db_session, commit, rollback, select
from datetime import datetime

# 1. Initialize the database
db = Database()


# 2. Define entities (tables)
class Transaction(db.Entity):
    user = Required(str)
    amount = Required(float)
    status = Required(str)  # "pending", "success", or "failed"


class AuditLog(db.Entity):
    user = Required(str)
    message = Required(str)
    timestamp = Required(datetime)


# 3. Bind database (SQLite file)
db.bind(provider="sqlite", filename="transactions.sqlite", create_db=True)
db.generate_mapping(create_tables=True)


# 4. Example data to process
transactions = [
    {"user": "Alice", "amount": 120.0, "status": "pending"},
    {"user": "Bob", "amount": -50.0, "status": "pending"},   # invalid
    {"user": "Carol", "amount": 300.0, "status": "pending"},
    {"user": "Dave", "amount": 0, "status": "pending"},      # invalid
    {"user": "Eve", "amount": 90.0, "status": "pending"},
]


# 5. Process transactions with manual commits
@db_session()
def process_transactions():
    for t in transactions:
        try:
            # Check validity
            if t["amount"] <= 0:
                raise ValueError("Invalid transaction amount")

            # Create and commit the transaction
            Transaction(user=t["user"], amount=t["amount"], status="success")
            commit()  # ✅ commit this transaction

            # Log success
            AuditLog(
                user=t["user"],
                message=f"Transaction succeeded for ${t['amount']}",
                timestamp=datetime.now(),
            )
            commit()

            print(f"✅ Committed transaction for {t['user']} (${t['amount']})")

        except Exception as e:
            rollback()  # ❌ undo failed transaction
            AuditLog(
                user=t["user"],
                message=f"Transaction failed: {e}",
                timestamp=datetime.now(),
            )
            commit()  # log the failure separately
            print(f"❌ Rolled back transaction for {t['user']} ({e})")


# 6. Run the processor
if __name__ == "__main__":
    process_transactions()

    # 7. Show results
    with db_session:
        print("\n--- Transactions Table ---")
        for t in select(t for t in Transaction):
            print(f"{t.user}: ${t.amount} ({t.status})")

        print("\n--- Audit Log ---")
        for log in select(l for l in AuditLog).order_by(lambda l: l.timestamp):
            print(f"[{log.timestamp:%H:%M:%S}] {log.user} - {log.message}")
