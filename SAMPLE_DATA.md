# DEJEBANK - Sample Data and Demo Scenarios

The application starts with no pre-created customers. Create the following sample records from the main menu when demonstrating the project.

| Customer | Username | Password (demo only) | Account number | Type | Opening balance |
|---|---|---|---|---|---:|
| Ali Test | `ali_test` | `1234` | `1001` | normal | 10000 |
| Sara Test | `sara_test` | `5678` | `1002` | normal | 5000 |

Administrator: `admin` / `admin123`.

## Required demonstrations

1. Enter an incorrect customer password three times, verify the lock, then unlock the customer from the administrator menu.
2. Try a withdrawal greater than the balance, zero, and a negative amount. Confirm that the balance is unchanged.
3. Transfer 2000 from account 1001 to 1002. Expected balances: 8000 and 7000.
4. Make three successful transfers of 100, then request a transfer of 5000 to the same recipient. Expected risk score: 55. Decline confirmation and verify that balances do not change.
5. Use the administrator menu to view suspicious transactions and all transaction reports.

Note: sample data must be recreated each time the application is restarted because this project version stores data in memory only.
