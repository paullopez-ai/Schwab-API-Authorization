
GET
/accounts/accountNumbers
Get list of account numbers and their encrypted values


GET
/accounts
Get linked account(s) balances and positions for the logged in user.


GET
/accounts/{accountNumber}
Get a specific account balance and positions for the logged in user.

Orders


GET
/accounts/{accountNumber}/orders
Get all orders for a specific account.


POST
/accounts/{accountNumber}/orders
Place order for a specific account.


GET
/accounts/{accountNumber}/orders/{orderId}
Get a specific order by its ID, for a specific account


DELETE
/accounts/{accountNumber}/orders/{orderId}
Cancel an order for a specific account


PUT
/accounts/{accountNumber}/orders/{orderId}
Replace order for a specific account


GET
/orders
Get all orders for all accounts


POST
/accounts/{accountNumber}/previewOrder
Preview order for a specific account. **Coming Soon**.

Transactions


GET
/accounts/{accountNumber}/transactions
Get all transactions information for a specific account.


GET
/accounts/{accountNumber}/transactions/{transactionId}
Get specific transaction information for a specific account

UserPreference


GET
/userPreference
Get user preference information for the logged in user.


