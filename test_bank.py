import os
import tempfile
import unittest

import index


class BankingSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.temp_dir.name, "accounts.json")
        index.ACCOUNTS_FILE = self.data_file
        index.load_accounts()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_register_login_and_multi_account_flow(self):
        user = index.register_user("Ada", "StrongPass1!")
        self.assertEqual(user["username"], "Ada")

        account1 = index.create_account("Ada", "StrongPass1!", 1000)
        account2 = index.create_account("Ada", "StrongPass1!", 500)
        self.assertEqual(len(index.view_balances("Ada", "StrongPass1!")), 2)

        updated = index.deposit_money(account1["account_number"], "Ada", "StrongPass1!", 250)
        self.assertEqual(updated["balance"], 1250)

        updated = index.withdraw_money(account2["account_number"], "Ada", "StrongPass1!", 300)
        self.assertEqual(updated["balance"], 200)

        summary = index.get_transaction_summary(account1["account_number"], "Ada", "StrongPass1!")
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0]["type"], "deposit")

    def test_rejects_weak_password(self):
        with self.assertRaises(ValueError):
            index.register_user("Grace", "weak")


if __name__ == "__main__":
    unittest.main()
