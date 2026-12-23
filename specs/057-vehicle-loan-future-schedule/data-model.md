# Data Model: Projected Installment Row (Client-Side Only)

Projected rows are ephemeral UI objects (never persisted until the user clicks `Insert` and confirms save):

```javascript
{
  id: null,
  paymentDate: "YYYY-MM-10",
  emiAmount: Number,         // rounded to 2 decimals; lower on final partial payoff
  interestPayment: Number,   // round(balance * monthlyRate, 2)
  principalPayment: Number,  // round(min(balance, monthlyEmi - interestPayment), 2)
  status: "Pending",
  notes: "Future Payment",
  isProjected: true,
  isFirstProjected: Boolean  // true only for index 0
}
```
