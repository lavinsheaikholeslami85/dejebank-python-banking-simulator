# DEJEBANK | دژبانک

**Digital Banking System with Fraud Detection**  
A terminal-based educational banking simulator developed in Python for the AIOLEARN / ONE IDEA ONE WORLD project.

## Project overview

DEJEBANK manages customers and bank accounts, supports basic banking operations, records transaction history, and evaluates outgoing transfers with a rule-based fraud detection engine.

> This is an educational simulator, not a real banking application.

## Requirements

- Python 3.8 or later
- No third-party packages are required

## Run the application

Open a terminal in the project directory and run:

```bash
python dejebank.py
```

On Windows, the following command also works:

```powershell
py dejebank.py
```

## Default administrator login

- Username: `admin`
- Password: `admin123`

These credentials are fixed for demonstration purposes and must not be used in a real system.

## Main features

- Customer registration and bank-account creation
- Customer login with account lock after three consecutive failed attempts
- Administrator ability to unlock a customer account
- Normal and savings accounts
- Deposit, withdrawal, and account-to-account transfer
- Validation of account ownership, account numbers, and transaction amounts
- Savings-account minimum balance of 500 units
- Customer transaction history
- Administrator reports for customers, accounts, suspicious transactions, and all transactions
- Fraud-risk score and warning reasons recorded with transfer results

## Fraud detection rules

| Rule | Condition | Risk points |
|---|---|---:|
| Unusual amount | Current transfer is greater than five times the average of the customer's previous three successful outgoing transfers. This rule is inactive until three previous successful transfers exist. | 30 |
| Consecutive transfers | Current transfer is the third or later successful outgoing transfer in a row, with no successful deposit or withdrawal between them. | 25 |
| New recipient | First successful outgoing transfer to a particular destination account, with an amount greater than 1,000 units. An amount of exactly 1,000 does not trigger this rule. | 50 |

Risk decision:

- **0–29 (Low):** execute normally.
- **30–49 (Medium):** show and record a warning, then execute.
- **50 or more (High):** request confirmation again. If the customer declines, reject the transfer without changing either balance.

## Main classes

- `Customer`: customer identity and login-attempt / lock state.
- `Account`: account owner, account number, balance, account type, and withdrawal rules.
- `Transaction`: transaction details, risk score, warning reasons, risk level, and final status.
- `FraudDetector`: evaluates transfers using the three specified rules.
- `DejeBank`: coordinates customers, accounts, transactions, and administrator operations.

## Submission documents

- `SAMPLE_DATA.md`: sample accounts and manual demonstration scenarios.
- `TEST_REPORT_FA.md`: Persian report mapping the five required scenarios to automated tests and results.
- `PROJECT_EXPLANATION_FA.md`: Persian technical explanation and mentor-defense notes.

## Testing

Run the automated checks from the project directory:

```bash
python -m unittest -v test_dejebank.py
```

The test suite covers:

1. Locking a customer after three incorrect passwords and administrator unlocking.
2. Rejection of invalid, zero, negative, and non-finite amounts without changing balances.
3. Correct transfer arithmetic and preservation of the total balance.
4. Savings-account minimum balance enforcement.
5. Fraud score of 55 for the specified three-transfer-plus-large-transfer scenario, and rejection without balance changes when confirmation is declined.
6. Resetting the consecutive-transfer sequence after a successful deposit.
7. Administrator customer/account report contents.

The five required project scenarios were also manually exercised in the terminal: login lock/unlock, financial validation, transfer arithmetic, fraud detection, and administrator reports.

## Sample manual scenario

Create two normal accounts:

- Account A: `1001`, opening balance `10000`
- Account B: `1002`, opening balance `5000`

Transfer `2000` from A to B and confirm the high-risk prompt if shown. Expected balances: A = `8000`, B = `7000`, total = `15000`.

For the fraud test, make three successful transfers of `100` from A to B, then request a transfer of `5000` to the same recipient. The expected score is `55` (30 + 25). Declining confirmation must leave both balances unchanged.

## Data and security limitations

- Customer, account, and transaction data are stored in memory only. They are cleared when the program exits; database or file persistence is not required by the project specification.
- Passwords are stored as plain text and administrator credentials are hard-coded for demonstration. This is not suitable for production use.
- The application is a learning project and does not connect to real financial networks or move real money.
