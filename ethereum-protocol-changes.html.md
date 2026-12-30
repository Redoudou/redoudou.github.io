[←   All writing](https://helloredwan.me/writing.html)   Protocol management

# When should you build around an EIP?

When Ethereum developers replaced EIP-3074 with EIP-7702, what could a wallet team keep and what did it have to rebuild?

Redwan Meslem

Imagine a customer opens your wallet app to send a dollar stablecoin. They have enough to make the payment, but they have no ETH to cover the network fee. You’d like to pay that fee for them.

In April 2024, Ethereum developers agreed to test a way to do that. They selected Ethereum Improvement Proposal (EIP) 3074 for the first developer network of the Pectra upgrade. Would you have put it on your product roadmap?

## What changed before Pectra went live

EIP-3074 proposed two new instructions that would let a contract act on a user’s behalf. After discussions among wallet developers, researchers and the teams building Ethereum’s software, a different design took its place.

When Pectra went live on May 7, 2025, it included EIP-7702. An account holder could now authorize their account to use code at another address. A wallet could use that capability to support sponsored transactions. If you had already built the screen showing customers who would pay the fee, you could keep it. If you had built the software that requested their signature for EIP-3074, you’d have to revisit it.

## Which decision are you making?

I’d check two records before committing engineering time. The EIP tells you how the proposed change works and how far the specification has progressed. The plan for the upgrade tells you whether the teams building Ethereum’s software are considering it, testing it or preparing to ship it.

When the design is open,  bring a real transaction to the discussion. For the wallet, what happens if a customer approves a transfer and the sponsor refuses to pay the fee? This is when a concrete failure case can influence the design.

When developers are testing the change,  build a small prototype. Run the same transfer through the software your customers will use. Check what the customer signs, who pays and what your support team sees if the transfer fails.

When the upgrade is scheduled,  check the final scope, the software releases and the activation date. Confirm that your wallet and fee provider support the feature on the network you serve before promising a launch.

I’d have put one test on the roadmap in April 2024. Can a customer with no ETH send a stablecoin while we cover and reconcile the fee? That test would have been useful under either proposal.

## Sources

- [AllCoreDevs meeting 185 notes](https://github.com/ethereum/pm/blob/master/AllCoreDevs-EL-Meetings/Meeting%20185.md)
- [Tim Beiko on how Pectra’s scope changed](https://paragraph.com/@timbeiko/allcoredevs-update-017-pectra)
- [EIP-3074 and its withdrawal](https://eips.ethereum.org/EIPS/eip-3074)
- [EIP-7702 and account delegation](https://eips.ethereum.org/EIPS/eip-7702)
- [Pectra activation on Ethereum](https://ethereum.org/roadmap/pectra/)
- [EIP-1 on proposal status](https://eips.ethereum.org/EIPS/eip-1)
- [EIP-7723 on network upgrade inclusion](https://eips.ethereum.org/EIPS/eip-7723)

## Related work

- [Governing Ethereum as global public infrastructure](https://helloredwan.me/Ethereum-Governance-Futures/)
- [How Ethereum changes · EEA guide](https://intelligence.entethalliance.org/atlas.html)
- [Ethereum Change & Impact Map](https://intelligence.entethalliance.org/eip-matrix.html)

Source: https://helloredwan.me/ethereum-protocol-changes.html
