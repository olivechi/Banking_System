import json
import os
import re
from pathlib import Path

ACCOUNTS_FILE = Path(__file__).with_name("accounts.json")
users = []
accounts = []


def load_accounts():
    global users, accounts
    if os.path.exists(ACCOUNTS_FILE):
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            users = data.get("users", [])
            accounts = data.get("accounts", [])
    else:
        users = []
        accounts = []
    return users, accounts


def save_accounts():
    with open(ACCOUNTS_FILE, "w", encoding="utf-8") as file:
        json.dump({"users": users, "accounts": accounts}, file, indent=2)


def is_strong_password(password):
    return (
        len(password) >= 8
        and re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
        and re.search(r"[^A-Za-z0-9]", password)
    )


def register_user(username, password):
    if not username.strip():
        raise ValueError("Username cannot be empty")
    if not is_strong_password(password):
        raise ValueError("Password must be at least 8 characters and include uppercase, lowercase, number, and special character")
    if any(user["username"] == username for user in users):
        raise ValueError("Username already exists")

    user = {"username": username.strip(), "password": password}
    users.append(user)
    save_accounts()
    return user


def _find_user(username):
    for user in users:
        if user["username"] == username:
            return user
    raise LookupError(f"User {username} not found")


def _authenticate_user(username, password):
    user = _find_user(username)
    if user["password"] != password:
        raise PermissionError("Invalid password")
    return user


def create_account(username, password, initial_balance=0):
    _authenticate_user(username, password)
    if initial_balance < 0:
        raise ValueError("Initial balance cannot be negative")

    account_number = str(len(accounts) + 1).zfill(6)
    account = {
        "account_number": account_number,
        "owner": username,
        "balance": initial_balance,
        "transactions": [],
    }
    accounts.append(account)
    save_accounts()
    return account


def _find_account(account_number):
    for account in accounts:
        if account["account_number"] == account_number:
            return account
    raise LookupError(f"Account {account_number} not found")


def _authorize_account(username, password, account_number):
    _authenticate_user(username, password)
    account = _find_account(account_number)
    if account["owner"] != username:
        raise PermissionError("Account does not belong to this user")
    return account


def deposit_money(account_number, username, password, amount):
    if amount <= 0:
        raise ValueError("Deposit amount must be greater than zero")
    account = _authorize_account(username, password, account_number)
    account["balance"] += amount
    account["transactions"].append({"type": "deposit", "amount": amount})
    save_accounts()
    return account


def withdraw_money(account_number, username, password, amount):
    if amount <= 0:
        raise ValueError("Withdrawal amount must be greater than zero")
    account = _authorize_account(username, password, account_number)
    if account["balance"] < amount:
        raise ValueError("Insufficient funds")
    account["balance"] -= amount
    account["transactions"].append({"type": "withdraw", "amount": amount})
    save_accounts()
    return account


def view_balance(account_number, username, password):
    account = _authorize_account(username, password, account_number)
    return account["balance"]


def get_transaction_summary(account_number, username, password):
    account = _authorize_account(username, password, account_number)
    return account["transactions"]


def view_balances(username, password):
    _authenticate_user(username, password)
    return [account for account in accounts if account["owner"] == username]


def list_accounts():
    return accounts


def main():
    load_accounts()
    print("Banking System")
    print("1. Register")
    print("2. Create account")
    print("3. Deposit money")
    print("4. Withdraw money")
    print("5. View balances")
    print("6. View transaction summary")
    print("7. Exit")

    while True:
        choice = input("Choose an option: ").strip()

        if choice == "1":
            username = input("Enter username: ").strip()
            password = input("Enter a strong password: ").strip()
            try:
                register_user(username, password)
                print("User registered successfully")
            except ValueError as exc:
                print(f"Error: {exc}")

        elif choice == "2":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            try:
                balance = float(input("Enter initial balance: ").strip())
                account = create_account(username, password, balance)
                print(f"Account created successfully: {account['account_number']}")
            except (ValueError, LookupError, PermissionError) as exc:
                print(f"Error: {exc}")

        elif choice == "3":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            account_number = input("Enter account number: ").strip()
            try:
                amount = float(input("Enter deposit amount: ").strip())
                account = deposit_money(account_number, username, password, amount)
                print(f"Deposit successful. New balance: {account['balance']:.2f}")
            except (ValueError, LookupError, PermissionError) as exc:
                print(f"Error: {exc}")

        elif choice == "4":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            account_number = input("Enter account number: ").strip()
            try:
                amount = float(input("Enter withdrawal amount: ").strip())
                account = withdraw_money(account_number, username, password, amount)
                print(f"Withdrawal successful. New balance: {account['balance']:.2f}")
            except (ValueError, LookupError, PermissionError) as exc:
                print(f"Error: {exc}")

        elif choice == "5":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            try:
                balances = view_balances(username, password)
                if balances:
                    for account in balances:
                        print(f"{account['account_number']}: {account['balance']:.2f}")
                else:
                    print("No accounts found")
            except (LookupError, PermissionError) as exc:
                print(f"Error: {exc}")

        elif choice == "6":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            account_number = input("Enter account number: ").strip()
            try:
                summary = get_transaction_summary(account_number, username, password)
                if summary:
                    print("Transaction summary:")
                    for item in summary:
                        print(f"- {item['type']}: {item['amount']:.2f}")
                else:
                    print("No transactions yet")
            except (LookupError, PermissionError) as exc:
                print(f"Error: {exc}")

        elif choice == "7":
            print("Goodbye!")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
