
import math


# ============================================================
# DEJEBANK
# Digital Banking System with Fraud Detection
# Python - AIOLEARN / ONE IDEA ONE WORLD
# ============================================================


# ============================================================
# 1. CUSTOMER CLASS
# ============================================================

class Customer:

    def __init__(self, customer_id, first_name, last_name,
                 username, password):

        self.customer_id = customer_id
        self.first_name = first_name
        self.last_name = last_name
        self.username = username
        self.password = password

        self.failed_attempts = 0
        self.is_locked = False

    def check_password(self, password):

        if self.is_locked:
            return False

        if self.password == password:
            self.failed_attempts = 0
            return True

        self.failed_attempts += 1

        if self.failed_attempts >= 3:
            self.is_locked = True

        return False

    def unlock_account(self):

        self.is_locked = False
        self.failed_attempts = 0


# ============================================================
# 2. ACCOUNT CLASS
# ============================================================

class Account:

    def __init__(self, account_number, owner_id,
                 balance, account_type):

        self.account_number = account_number
        self.owner_id = owner_id
        self.balance = balance
        self.account_type = account_type

    def can_withdraw(self, amount):

        if amount <= 0:
            return False

        if self.account_type == "savings":
            return self.balance - amount >= 500

        return self.balance - amount >= 0


# ============================================================
# 3. TRANSACTION CLASS
# ============================================================

class Transaction:

    def __init__(self, transaction_id, customer_id,
                 transaction_type, source_account,
                 destination_account, amount):

        self.transaction_id = transaction_id
        self.customer_id = customer_id

        self.transaction_type = transaction_type

        self.source_account = source_account
        self.destination_account = destination_account

        self.amount = amount

        self.risk_score = 0
        self.warning_reason = []

        self.status = "PENDING"

    @property
    def risk_level(self):
        if self.risk_score >= 50:
            return "HIGH"
        if self.risk_score >= 30:
            return "MEDIUM"
        return "LOW"

    def __str__(self):

        source = (
            self.source_account.account_number
            if self.source_account else "-"
        )

        destination = (
            self.destination_account.account_number
            if self.destination_account else "-"
        )

        return (
            f"\nTransaction ID: {self.transaction_id}\n"
            f"Type: {self.transaction_type}\n"
            f"Source: {source}\n"
            f"Destination: {destination}\n"
            f"Amount: {self.amount}\n"
            f"Risk Score: {self.risk_score}\n"
            f"Risk Level: {self.risk_level}\n"
            f"Warning Reasons: {self.warning_reason}\n"
            f"Status: {self.status}\n"
        )


# ============================================================
# 4. FRAUD DETECTOR CLASS
# ============================================================

class FraudDetector:

    @staticmethod
    def analyze(customer, destination_account,
                amount, transaction_history):

        risk_score = 0
        reasons = []

        # Get all successful operations of this customer
        successful_operations = [
            transaction
            for transaction in transaction_history
            if transaction.customer_id == customer.customer_id
            and transaction.status == "SUCCESS"
        ]

        # Get successful outgoing transfers
        successful_transfers = [
            transaction
            for transaction in successful_operations
            if transaction.transaction_type == "TRANSFER"
        ]

        # ----------------------------------------------------
        # RULE 1: Unusual Transfer Amount (+30)
        # ----------------------------------------------------

        if len(successful_transfers) >= 3:

            last_three = successful_transfers[-3:]

            average = sum(
                transaction.amount
                for transaction in last_three
            ) / 3

            if amount > 5 * average:

                risk_score += 30

                reasons.append(
                    "Unusual transfer amount (+30)"
                )

        # ----------------------------------------------------
        # RULE 2: Consecutive Transfers (+25)
        # ----------------------------------------------------

        if len(successful_operations) >= 2:

            last_two = successful_operations[-2:]

            if all(
                transaction.transaction_type == "TRANSFER"
                for transaction in last_two
            ):

                risk_score += 25

                reasons.append(
                    "Consecutive transfers (+25)"
                )

        # ----------------------------------------------------
        # RULE 3: New Recipient With High Amount (+50)
        # ----------------------------------------------------

        previous_recipients = [
            transaction.destination_account.account_number
            for transaction in successful_transfers
            if transaction.destination_account is not None
        ]

        if (
            destination_account.account_number
            not in previous_recipients
            and amount > 1000
        ):

            risk_score += 50

            reasons.append(
                "New recipient with high amount (+50)"
            )

        return risk_score, reasons


# ============================================================
# 5. DEJEBANK CLASS
# ============================================================

class DejeBank:

    def __init__(self):

        self.customers = {}
        self.accounts = {}
        self.transactions = []

        self.next_customer_id = 1
        self.next_transaction_id = 1

        self.admin_username = "admin"
        self.admin_password = "admin123"

    # --------------------------------------------------------
    # CREATE CUSTOMER
    # --------------------------------------------------------

    def create_customer(self, first_name, last_name,
                        username, password):

        if username in self.customers:
            print("Username already exists!")
            return None

        customer = Customer(
            self.next_customer_id,
            first_name,
            last_name,
            username,
            password
        )

        self.customers[username] = customer

        self.next_customer_id += 1

        print("\nCustomer created successfully!")

        return customer

    # --------------------------------------------------------
    # CREATE ACCOUNT
    # --------------------------------------------------------

    def create_account(self, customer, account_number,
                       balance, account_type):

        if customer is None:
            print("Invalid customer!")
            return False

        if not isinstance(account_number, str) or not account_number.strip():
            print("Invalid account number!")
            return False

        account_number = account_number.strip()

        if account_number in self.accounts:
            print("Account number already exists!")
            return False

        if (
            not isinstance(balance, (int, float))
            or isinstance(balance, bool)
            or not math.isfinite(balance)
            or balance < 0
        ):
            print("Invalid balance!")
            return False

        if account_type not in ("normal", "savings"):
            print("Invalid account type!")
            return False

        if account_type == "savings" and balance < 500:
            print("Savings account needs at least 500 units!")
            return False

        account = Account(
            account_number,
            customer.customer_id,
            balance,
            account_type
        )

        self.accounts[account_number] = account

        print("Account created successfully!")

        return True

    # --------------------------------------------------------
    # CUSTOMER LOGIN
    # --------------------------------------------------------

    def login(self, username, password):

        customer = self.customers.get(username)

        if customer is None:
            print("Customer not found!")
            return None

        if customer.is_locked:
            print("Your account is locked!")
            return None

        if customer.check_password(password):

            print("Login successful!")

            return customer

        if customer.is_locked:
            print("Account locked after 3 failed attempts!")
        else:
            print("Incorrect password!")

        return None

    # --------------------------------------------------------
    # CUSTOMER ACCOUNTS
    # --------------------------------------------------------

    def get_customer_accounts(self, customer):

        return [
            account
            for account in self.accounts.values()
            if account.owner_id == customer.customer_id
        ]

    # --------------------------------------------------------
    # SAVE TRANSACTION
    # --------------------------------------------------------

    def save_transaction(self, customer, transaction_type,
                         source_account, destination_account,
                         amount, status, risk_score=0,
                         reasons=None):

        transaction = Transaction(
            self.next_transaction_id,
            customer.customer_id,
            transaction_type,
            source_account,
            destination_account,
            amount
        )

        transaction.status = status
        transaction.risk_score = risk_score
        transaction.warning_reason = reasons or []

        self.transactions.append(transaction)

        self.next_transaction_id += 1

        return transaction

    # --------------------------------------------------------
    # DEPOSIT
    # --------------------------------------------------------

    def deposit(self, customer, account_number, amount):

        account = self.accounts.get(account_number)

        if account is None or account.owner_id != customer.customer_id:
            print("Invalid account!")
            return False

        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or not math.isfinite(amount)
            or amount <= 0
        ):
            print("Invalid amount!")
            return False

        account.balance += amount

        self.save_transaction(
            customer,
            "DEPOSIT",
            None,
            account,
            amount,
            "SUCCESS"
        )

        print("Deposit successful!")
        print("New balance:", account.balance)

        return True

    # --------------------------------------------------------
    # WITHDRAW
    # --------------------------------------------------------

    def withdraw(self, customer, account_number, amount):

        account = self.accounts.get(account_number)

        if account is None or account.owner_id != customer.customer_id:
            print("Invalid account!")
            return False

        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or not math.isfinite(amount)
        ):
            print("Invalid amount!")
            return False

        if not account.can_withdraw(amount):
            print("Withdrawal not allowed!")
            return False

        account.balance -= amount

        self.save_transaction(
            customer,
            "WITHDRAW",
            account,
            None,
            amount,
            "SUCCESS"
        )

        print("Withdrawal successful!")
        print("New balance:", account.balance)

        return True

    # --------------------------------------------------------
    # TRANSFER
    # --------------------------------------------------------

    def transfer(self, customer, source_number,
                 destination_number, amount):

        source = self.accounts.get(source_number)

        destination = self.accounts.get(destination_number)

        if source is None or destination is None:
            print("Invalid account!")
            return False

        if source.owner_id != customer.customer_id:
            print("You do not own the source account!")
            return False

        if source_number == destination_number:
            print("Cannot transfer to the same account!")
            return False

        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or not math.isfinite(amount)
        ):
            print("Invalid amount!")
            return False

        if not source.can_withdraw(amount):
            print("Insufficient balance or minimum balance restriction!")
            return False

        # Fraud detection
        risk_score, reasons = FraudDetector.analyze(
            customer,
            destination,
            amount,
            self.transactions
        )

        print("\nRisk Score:", risk_score)

        for reason in reasons:
            print("Warning:", reason)

        # Medium risk: record warning and continue
        if 30 <= risk_score < 50:

            print("MEDIUM RISK: Transaction warning!")

        # High risk: request confirmation
        if risk_score >= 50:

            print("\nHIGH RISK TRANSACTION!")

            confirmation = input(
                "Do you confirm this transfer? (yes/no): "
            ).strip().lower()

            if confirmation != "yes":

                self.save_transaction(
                    customer,
                    "TRANSFER",
                    source,
                    destination,
                    amount,
                    "REJECTED",
                    risk_score,
                    reasons
                )

                print("Transfer rejected!")

                return False

        # Execute transfer only after all checks
        source.balance -= amount

        destination.balance += amount

        self.save_transaction(
            customer,
            "TRANSFER",
            source,
            destination,
            amount,
            "SUCCESS",
            risk_score,
            reasons
        )

        print("\nTransfer successful!")

        print("Source balance:", source.balance)

        print("Destination balance:", destination.balance)

        return True

    # --------------------------------------------------------
    # CUSTOMER TRANSACTION HISTORY
    # --------------------------------------------------------

    def show_customer_history(self, customer):

        customer_transactions = [
            transaction
            for transaction in self.transactions
            if transaction.customer_id == customer.customer_id
        ]

        if not customer_transactions:
            print("No transactions found!")
            return

        print("\n===== TRANSACTION HISTORY =====")

        for transaction in customer_transactions:
            print(transaction)

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    def admin_login(self, username, password):

        return (
            username == self.admin_username
            and password == self.admin_password
        )

    # --------------------------------------------------------
    # ADMIN: SHOW CUSTOMERS
    # --------------------------------------------------------

    def show_customers(self):

        if not self.customers:
            print("No customers registered!")
            return

        print("\n===== CUSTOMER LIST =====")

        for customer in self.customers.values():

            status = "LOCKED" if customer.is_locked else "ACTIVE"

            print(
                f"ID: {customer.customer_id} | "
                f"Name: {customer.first_name} {customer.last_name} | "
                f"Username: {customer.username} | "
                f"Status: {status}"
            )

            customer_accounts = self.get_customer_accounts(customer)
            if customer_accounts:
                for account in customer_accounts:
                    print(
                        f"  Account: {account.account_number} | "
                        f"Type: {account.account_type} | "
                        f"Balance: {account.balance}"
                    )
            else:
                print("  No bank accounts registered.")

    # --------------------------------------------------------
    # ADMIN: UNLOCK CUSTOMER
    # --------------------------------------------------------

    def admin_unlock_customer(self, username):

        customer = self.customers.get(username)

        if customer is None:
            print("Customer not found!")
            return False

        customer.unlock_account()

        print("Customer account unlocked successfully!")

        return True

    # --------------------------------------------------------
    # ADMIN: SHOW SUSPICIOUS TRANSACTIONS
    # --------------------------------------------------------

    def show_suspicious_transactions(self):

        suspicious = [
            transaction
            for transaction in self.transactions
            if transaction.risk_score >= 30
        ]

        if not suspicious:
            print("No suspicious transactions found!")
            return

        print("\n===== SUSPICIOUS TRANSACTIONS =====")

        for transaction in suspicious:

            print(transaction)

    # --------------------------------------------------------
    # ADMIN: SHOW ALL TRANSACTIONS
    # --------------------------------------------------------

    def show_all_transactions(self):

        if not self.transactions:
            print("No transactions found!")
            return

        print("\n===== ALL TRANSACTIONS =====")

        for transaction in self.transactions:
            print(transaction)


# ============================================================
# 6. INPUT HELPER FUNCTIONS
# ============================================================

def get_amount():

    try:

        amount = float(input("Enter amount: "))

        if not math.isfinite(amount):
            print("Please enter a finite number!")
            return None

        return amount

    except ValueError:

        print("Please enter a valid number!")

        return None


def get_account_number():

    return input("Enter account number: ").strip()


# ============================================================
# 7. CUSTOMER MENU
# ============================================================

def customer_menu(bank, customer):

    while True:

        print("\n========== CUSTOMER MENU ==========")

        print("1. View Account Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Transfer Money")
        print("5. View Transaction History")
        print("6. Logout")

        choice = input("Select an option: ").strip()

        if choice == "1":

            accounts = bank.get_customer_accounts(customer)

            if not accounts:
                print("No accounts found!")

            for account in accounts:

                print("\nAccount:", account.account_number)

                print("Balance:", account.balance)

                print("Type:", account.account_type)

        elif choice == "2":

            account_number = get_account_number()

            amount = get_amount()

            if amount is not None:
                bank.deposit(customer, account_number, amount)

        elif choice == "3":

            account_number = get_account_number()

            amount = get_amount()

            if amount is not None:
                bank.withdraw(customer, account_number, amount)

        elif choice == "4":

            source = input("Source account number: ").strip()

            destination = input("Destination account number: ").strip()

            amount = get_amount()

            if amount is not None:

                bank.transfer(
                    customer,
                    source,
                    destination,
                    amount
                )

        elif choice == "5":

            bank.show_customer_history(customer)

        elif choice == "6":

            print("Logged out successfully!")

            break

        else:

            print("Invalid choice! Try again.")


# ============================================================
# 8. ADMIN MENU
# ============================================================

def admin_menu(bank):

    while True:

        print("\n========== ADMIN MENU ==========")

        print("1. View Customers")
        print("2. Unlock Customer Account")
        print("3. View Suspicious Transactions")
        print("4. View Transaction Reports")
        print("5. Logout")

        choice = input("Select an option: ").strip()

        if choice == "1":

            bank.show_customers()

        elif choice == "2":

            username = input("Enter customer username: ").strip()

            bank.admin_unlock_customer(username)

        elif choice == "3":

            bank.show_suspicious_transactions()

        elif choice == "4":

            bank.show_all_transactions()

        elif choice == "5":

            print("Admin logged out!")

            break

        else:

            print("Invalid choice! Try again.")


# ============================================================
# 9. CREATE CUSTOMER AND ACCOUNT
# ============================================================

def register_customer(bank):

    print("\n========== CUSTOMER REGISTRATION ==========")

    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    if not all([first_name, last_name, username, password]):
        print("All fields are required!")
        return

    if username in bank.customers:
        print("Username already exists!")
        return

    print("\n========== CREATE BANK ACCOUNT ==========")
    account_number = input("Account number: ").strip()
    account_type = input(
        "Account type (normal/savings): "
    ).strip().lower()
    amount = get_amount()

    # Validate all account details before creating the customer.
    if not account_number:
        print("Account number cannot be empty!")
        return

    if account_number in bank.accounts:
        print("Account number already exists!")
        return

    if account_type not in ("normal", "savings"):
        print("Invalid account type!")
        return

    if amount is None or amount < 0:
        print("Invalid opening balance!")
        return

    if account_type == "savings" and amount < 500:
        print("Savings account needs at least 500 units!")
        return

    customer = bank.create_customer(
        first_name,
        last_name,
        username,
        password
    )

    if customer is not None:
        bank.create_account(
            customer,
            account_number,
            amount,
            account_type
        )


# ============================================================
# 10. MAIN MENU
# ============================================================

def main():

    bank = DejeBank()

    while True:

        print("\n")
        print("======================================")
        print("          WELCOME TO DEJEBANK")
        print("      DIGITAL BANKING SYSTEM")
        print("======================================")

        print("1. Customer Login")
        print("2. Admin Login")
        print("3. Create New Customer")
        print("4. Exit")

        choice = input("\nSelect an option: ").strip()

        # Customer Login
        if choice == "1":

            username = input("Username: ").strip()

            password = input("Password: ").strip()

            customer = bank.login(username, password)

            if customer is not None:

                customer_menu(bank, customer)

        # Admin Login
        elif choice == "2":

            username = input("Admin username: ").strip()

            password = input("Admin password: ").strip()

            if bank.admin_login(username, password):

                print("Admin login successful!")

                admin_menu(bank)

            else:

                print("Invalid admin username or password!")

        # Customer Registration
        elif choice == "3":

            register_customer(bank)

        # Exit
        elif choice == "4":

            print("\nThank you for using DEJEBANK!")

            break

        else:

            print("Invalid choice! Please try again.")


# ============================================================
# 11. PROGRAM START
# ============================================================

if __name__ == "__main__":

    main()
