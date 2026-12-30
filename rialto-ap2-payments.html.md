[←   All writing](https://helloredwan.me/writing.html)   Rialto · Agent payments

# Can an AI agent pay the same invoice twice?

A payment can go through even when the confirmation never arrives. What should happen when the agent tries again?

Redwan Meslem

Imagine you authorize an AI agent to pay a supplier 2,400 USDC for invoice 418. The agent submits the payment. The connection drops before it gets a receipt. A minute later, the supplier’s portal still says “unpaid.”

Should the agent try again? If the first payment failed, the supplier is waiting. If it succeeded, a second transfer could cost you another 2,400 USDC.

## What did you approve?

The Agent Payments Protocol (AP2) lets an agent present evidence of what you authorized it to buy and pay for. Ethereum records the transfer. To reconcile the two, someone needs to show that this transfer settled this particular authorization.

Matching the amount and the supplier won’t do. Invoice 419 could be for another 2,400 USDC. And the agent could submit two different Ethereum transactions for invoice 418. Each would have its own transaction hash.

## Give the payment a reference that survives a retry

Rialto is my research into how a wallet or smart contract could connect an AP2 authorization to a specific Ethereum payment. For a one-time payment, the same approval should always produce the same reference. A retry should carry that reference even if the agent submits a new transaction.

The contract would check the network, token, amount, payer, recipient and deadline against the authorization. It would record the reference as used in the same transaction that moves the funds. If that transaction fails, the reference stays available. If it succeeds, a retry through that contract cannot pay the supplier again.

## Where the guarantee ends

Now imagine the agent switches to a second payment provider. If the two providers keep separate records, each may see an unused authorization. The buyer needs to know which route can settle the payment and where to check its status. If someone approves invoice 418 twice, the buyer’s accounting system still has to catch those two separate authorizations.

That’s the test I’d put to two independent teams. Give them the same authorization, hide the first receipt and ask them to reconcile the retry. Can both point to the same payment for invoice 418 and still process invoice 419?

## Sources

- [Rialto research on AP2 and Ethereum settlement](https://hub.entethalliance.org/rialto-ap2-eth/)
- [Rialto technical specification](https://github.com/EntEthAlliance/rialto-ap2-eth/blob/main/SPEC.md)
- [Agent Payments Protocol specification](https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md)

## Related work

- [Walk through the proposed payment flow](https://hub.entethalliance.org/rialto-ap2-eth/demo.html)
- [Running an organization with agents](https://helloredwan.me/ai-operations.html)

Source: https://helloredwan.me/rialto-ap2-payments.html
