import contextlib
import io
import unittest
from unittest.mock import patch

from dejebank import DejeBank, FraudDetector


class DejeBankTests(unittest.TestCase):
    def setUp(self):
        self.bank = DejeBank()
        self.ali = self.bank.create_customer('Ali', 'Test', 'ali', '1234')
        self.assertTrue(self.bank.create_account(self.ali, '1001', 10000, 'normal'))
        self.a = self.bank.accounts['1001']
        self.sara = self.bank.create_customer('Sara', 'Test', 'sara', '5678')
        self.assertTrue(self.bank.create_account(self.sara, '1002', 5000, 'normal'))
        self.b = self.bank.accounts['1002']

    def quiet(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def test_login_lock_and_admin_unlock(self):
        for _ in range(3):
            self.assertIsNone(self.quiet(self.bank.login, 'ali', 'wrong'))
        self.assertTrue(self.ali.is_locked)
        self.assertIsNone(self.quiet(self.bank.login, 'ali', '1234'))
        self.assertTrue(self.quiet(self.bank.admin_unlock_customer, 'ali'))
        self.assertIs(self.quiet(self.bank.login, 'ali', '1234'), self.ali)
        self.assertEqual(self.ali.failed_attempts, 0)

    def test_invalid_amounts_do_not_change_balance(self):
        initial = self.a.balance
        for amount in (0, -1, float('nan'), float('inf'), -float('inf')):
            self.assertFalse(self.quiet(self.bank.deposit, self.ali, '1001', amount))
            self.assertFalse(self.quiet(self.bank.withdraw, self.ali, '1001', amount))
            self.assertFalse(self.quiet(self.bank.transfer, self.ali, '1001', '1002', amount))
            self.assertEqual(self.a.balance, initial)
        self.assertFalse(self.quiet(self.bank.withdraw, self.ali, '1001', 11000))
        self.assertEqual(self.a.balance, initial)

    def test_successful_transfer_preserves_total(self):
        with patch('builtins.input', return_value='yes'):
            self.assertTrue(self.quiet(self.bank.transfer, self.ali, '1001', '1002', 2000))
        self.assertEqual(self.a.balance, 8000)
        self.assertEqual(self.b.balance, 7000)
        self.assertEqual(self.a.balance + self.b.balance, 15000)

    def test_savings_minimum_balance(self):
        owner = self.bank.create_customer('Sam', 'Save', 'sam', 'pass')
        self.assertTrue(self.bank.create_account(owner, '2001', 1000, 'savings'))
        self.assertFalse(self.quiet(self.bank.withdraw, owner, '2001', 501))
        self.assertTrue(self.quiet(self.bank.withdraw, owner, '2001', 500))
        self.assertEqual(self.bank.accounts['2001'].balance, 500)

    def test_fraud_score_55_and_rejection_keeps_balances(self):
        for _ in range(3):
            self.assertTrue(self.quiet(self.bank.transfer, self.ali, '1001', '1002', 100))
        before_a, before_b = self.a.balance, self.b.balance
        with patch('builtins.input', return_value='no'):
            result = self.quiet(self.bank.transfer, self.ali, '1001', '1002', 5000)
        self.assertFalse(result)
        rejected = self.bank.transactions[-1]
        self.assertEqual(rejected.risk_score, 55)
        self.assertEqual(rejected.status, 'REJECTED')
        self.assertEqual(rejected.risk_level, 'HIGH')
        self.assertEqual(self.a.balance, before_a)
        self.assertEqual(self.b.balance, before_b)
        self.assertEqual(len(rejected.warning_reason), 2)

    def test_deposit_breaks_consecutive_transfer_chain(self):
        self.assertTrue(self.quiet(self.bank.transfer, self.ali, '1001', '1002', 100))
        self.assertTrue(self.quiet(self.bank.transfer, self.ali, '1001', '1002', 100))
        self.assertTrue(self.quiet(self.bank.deposit, self.ali, '1001', 50))
        score, reasons = FraudDetector.analyze(self.ali, self.b, 100, self.bank.transactions)
        self.assertNotIn('Consecutive transfers (+25)', reasons)

    def test_admin_customer_report_includes_account(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.bank.show_customers()
        self.assertIn('Account: 1001', output.getvalue())
        self.assertIn('Balance: 10000', output.getvalue())


if __name__ == '__main__':
    unittest.main(verbosity=2)
