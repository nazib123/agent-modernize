# BSG One-to-One Semantic Matching Audit (S1-S8)

## S1 (Gold=12, Extr=17, Matched=7, P=41.2%, R=58.3%)

- [MATCH] (explicit) **BR-001**: Order type must be one of NEW, DIS (disconnect), or MOD (modify) -> **BR-001**: Validate order type must be one of 'NEW', 'DIS', or 'MOD'.
- [MATCH] (explicit) **BR-002**: Account must exist in account master file -> **BR-002**: Check if the account exists and is eligible.
- [MATCH] (explicit) **BR-003**: Closed accounts cannot place any orders -> **BR-003**: A closed account cannot place an order.
- [MATCH] (explicit) **BR-004**: Suspended accounts can only place disconnect orders -> **BR-004**: Suspended accounts can only place disconnect orders.
- [MATCH] (implicit) **BR-005**: Accounts with past-due balance exceeding $500 are blocked unless Platinum tier -> **BR-005**: Check if past due balance exceeds threshold for non-Platinum accounts.
- [MISS] (explicit) **BR-006**: Product must exist in inventory for NEW and MOD orders
- [MISS] (explicit) **BR-007**: Discontinued products cannot be ordered
- [MISS] (explicit) **BR-008**: Order quantity must be within product min/max range
- [MISS] (implicit) **BR-009**: Sufficient available (unreserved) inventory must exist
- [MATCH] (implicit) **BR-010**: Discount percentage limited by account tier: Standard 15%, Gold 25%, Platinum 35% -> **BR-007**: Validate discount limits based on account tier.
- [MATCH] (implicit) **BR-011**: Rush priority (S) silently downgraded to Normal (N) for non-Gold/Platinum accounts -> **BR-008**: Validate priority for rush orders only for Gold and Platinum tiers.
- [MISS] (implicit) **BR-012**: Due date must be in the future (after order date); same-day only for Platinum rush orders

Unmatched extracted (10):
- [EXTRA] **BR-006**: Validate product for NEW and MOD orders.
- [EXTRA] **BR-009**: Validate due date must be at least 3 business days out for non-disconnect orders.
- [EXTRA] **BR-010**: Calculate pricing for orders that are not disconnects.
- [EXTRA] **BR-011**: Tax exemption for government accounts.
- [EXTRA] **BR-012**: Skip credit check for disconnect orders.
- [EXTRA] **BR-013**: Calculate new balance after order total for non-disconnect orders.
- [EXTRA] **BR-014**: Allow Platinum accounts a 10% credit overage allowance.
- [EXTRA] **BR-015**: Reserve inventory for orders that are not disconnects.
- [EXTRA] **BR-016**: Submit order if validation passed.
- [EXTRA] **BR-017**: Display order submission or rejection message based on validation result.

## S2 (Gold=12, Extr=10, Matched=10, P=100.0%, R=83.3%)

- [MATCH] (explicit) **BR-001**: Validate all required dispute input fields: dispute_id, account_id, dispute_type, dispute_amount -> **BR-001**: Validate dispute input fields to ensure all required fields are populated and valid.
- [MATCH] (explicit) **BR-002**: Dispute must be filed within 90 days of invoice date -> **BR-002**: Check if the dispute is within the allowed time window of 90 days from the invoice date.
- [MATCH] (explicit) **BR-003**: Maximum 12 disputes per year per account -> **BR-003**: Check the number of disputes filed by the customer within the year against the maximum allowed.
- [MATCH] (explicit) **BR-004**: Adjustment calculation based on dispute type: OVCHG=100%, LATFE=50%, TAXER=110%, SVCFL=75% (no SLA) or 100% (with SLA) -> **BR-004**: Calculate the adjustment amount based on the type of dispute.
- [MATCH] (explicit) **BR-005**: SLA violation with service failure gets automatic full credit -> **BR-005**: Automatically apply full credit for service failure disputes if SLA is violated.
- [MATCH] (implicit) **BR-006**: Loyalty bonus: customers with >24 months tenure get 15% extra on partial credits -> **BR-006**: Apply a loyalty bonus for customers who have been with the company for more than 24 months.
- [MATCH] (explicit) **BR-007**: Approval level: AUTO (<=500), SUPERVISOR (<=1000), MANAGER (>1000 with escalation) -> **BR-007**: Determine the approval level based on the adjustment amount.
- [MATCH] (implicit) **BR-008**: Platinum customers get auto-approval for disputes up to $1000 -> **BR-008**: Automatically approve disputes for Platinum customers up to a certain threshold.
- [MATCH] (explicit) **BR-009**: Auto-approved disputes apply credit immediately to account balance -> **BR-009**: Apply the resolution to the customer's account if the adjustment is auto-approved.
- [MISS] (explicit) **BR-010**: Non-auto-approved disputes set to PENDING status
- [MISS] (implicit) **BR-011**: Platinum customers exempt from yearly dispute frequency limit
- [MATCH] (implicit) **BR-012**: Account balance never goes below zero after credit (negative balance protection) -> **BR-010**: Prevent the account balance from going below zero.

## S3 (Gold=14, Extr=11, Matched=10, P=90.9%, R=71.4%)

- [MATCH] (explicit) **BR-001**: Validate required service request fields: request_id, account_id, service_type -> **BR-001**: Validate service request fields to ensure they are not empty.
- [MATCH] (explicit) **BR-002**: Bandwidth must not exceed port type limits: copper=100Mbps, fiber=10000Mbps, wireless=1000Mbps -> **BR-002**: Bandwidth must match port type limits.
- [MATCH] (explicit) **BR-003**: Facility must have available ports (>0) -> **BR-003**: Check facility port availability.
- [MATCH] (explicit) **BR-005**: Facility in maintenance blocks all activations -> **BR-005**: Facility must not be in maintenance.
- [MATCH] (explicit) **BR-006**: Provisioning plan based on port type: fiber=FIBER-INST/8hrs/tech, copper=COPPER-ACT/4hrs/tech, wireless=WLS-PROV/2hrs/no-tech -> **BR-006**: Determine provisioning type and SLA based on port and customer tier.
- [MATCH] (explicit) **BR-007**: Feature bundling: BUNDLE=VOICE+DATA+VIDEO, VOICE=VOICE-ONLY, DATA=DATA-ONLY, VIDEO=VIDEO+DATA -> **BR-007**: Feature bundling logic based on service type.
- [MATCH] (explicit) **BR-008**: Monthly rate: fiber=0.50/Mbps, copper=1.20/Mbps, wireless=0.80/Mbps. Bundle gets 20% discount. -> **BR-008**: Calculate monthly rate based on port type and apply bundle discount if applicable.
- [MATCH] (explicit) **BR-010**: Minimum 3-day lead time for activation scheduling. If requested date too soon, auto-adjust. -> **BR-010**: Schedule activation date must be at least 3 days lead time.
- [MISS] (implicit) **BR-004**: Enterprise tier exempt from 85% capacity threshold
- [MATCH] (implicit) **BR-009**: Enterprise gets 50% off activation fee -> **BR-009**: Enterprise gets a discount on activation fee.
- [MATCH] (implicit) **BR-011**: Enterprise gets next-day activation for wireless (overrides 3-day lead time) -> **BR-011**: Enterprise gets next-day activation for wireless service.
- [MISS] (implicit) **BR-012**: Video service requires minimum 25 Mbps bandwidth
- [MISS] (implicit) **BR-013**: Bundle service requires fiber or wireless (not copper)
- [MISS] (implicit) **BR-014**: SLA tier mapped from customer tier: ENTERPRISE=PREMIUM, BUSINESS=STANDARD, RESIDENTIAL=BASIC

Unmatched extracted (1):
- [EXTRA] **BR-004**: Check capacity utilization threshold.

## S4 (Gold=13, Extr=13, Matched=10, P=76.9%, R=76.9%)

- [MATCH] (explicit) **BR-001**: Validate circuit request fields based on action type. ASSIGN requires customer_id, circuit_type, and both site CLLIs. -> **BR-001**: Validate circuit request fields.
- [MATCH] (explicit) **BR-002**: Bandwidth must not exceed circuit type maximum: DS1=1544, DS3=44736, OC3=155520, OC12=622080, ETH=1000000 -> **BR-002**: Validate bandwidth for circuit type.
- [MATCH] (explicit) **BR-003**: Both sites must be ACTIVE for circuit assignment -> **BR-004**: Check both sites are active.
- [MATCH] (explicit) **BR-004**: Site must have available capacity (used < total) -> **BR-005**: Check site capacity.
- [MISS] (explicit) **BR-005**: Cross-connect limit of 64 per site
- [MATCH] (explicit) **BR-006**: Circuit modification requires ASSIGNED status and bandwidth within max -> **BR-006**: Modify circuit bandwidth.
- [MATCH] (explicit) **BR-008**: Decommission requires ASSIGNED or RESERVED status -> **BR-008**: Decommission circuit.
- [MATCH] (explicit) **BR-009**: Cannot decommission parent circuit with active children -> **BR-009**: Check parent-child dependency for decommissioning.
- [MATCH] (explicit) **BR-011**: Monthly cost: base rate per Kbps (DS1=0.15, DS3=0.08, OC3=0.04, OC12=0.02, ETH=0.01) * service class multiplier (PREM=1.5, STD=1.0, ECON=0.75) -> **BR-011**: Calculate monthly cost based on allocated bandwidth.
- [MATCH] (implicit) **BR-007**: Premium service class cannot downgrade bandwidth below 50% of current allocation -> **BR-007**: Restrict downgrades for premium circuits.
- [MISS] (implicit) **BR-010**: Premium service class can exceed cross-connect limit by up to 50% (max 96)
- [MATCH] (implicit) **BR-012**: Colocation site adds 15% premium to monthly cost -> **BR-013**: Apply colocation site premium to monthly cost.
- [MISS] (implicit) **BR-013**: Install fee equals first month cost

Unmatched extracted (3):
- [EXTRA] **BR-003**: Assign new circuit.
- [EXTRA] **BR-010**: Query circuit details.
- [EXTRA] **BR-012**: Apply service class multiplier to monthly cost.

## S5 (Gold=13, Extr=13, Matched=12, P=92.3%, R=92.3%)

- [MATCH] (explicit) **BR-001**: Validate ticket request fields. CREATE requires fault_type and severity (1-4). UPDATE/ESCAL/RESOLVE require ticket_id. -> **BR-001**: Validate the ticket request to ensure it has a valid action and required fields.
- [MISS] (explicit) **BR-002**: SLA targets by severity: Critical=60min, Major=240min, Minor=1440min, Info=4320min
- [MATCH] (explicit) **BR-004**: Cannot update resolved or closed tickets -> **BR-004**: Update the ticket status to 'WORKING' unless it is already resolved or closed.
- [MATCH] (explicit) **BR-005**: Cannot escalate resolved or closed tickets -> **BR-005**: Escalate the ticket if it is not resolved or closed.
- [MATCH] (explicit) **BR-006**: Maximum 5 escalations per ticket and max escalation level is 4 -> **BR-006**: Limit the number of escalations to a maximum defined value.
- [MATCH] (explicit) **BR-008**: Cannot resolve closed tickets -> **BR-008**: Resolve the ticket unless it is already closed.
- [MATCH] (explicit) **BR-009**: Resolution requires a resolution_code -> **BR-009**: Require a resolution code when resolving a ticket.
- [MATCH] (explicit) **BR-010**: Query requires ticket_id -> **BR-010**: Query the ticket to ensure a valid ticket ID is provided.
- [MATCH] (implicit) **BR-003**: Platinum tier reduces SLA by 50%, Gold tier reduces SLA by 25% -> **BR-003**: Adjust SLA based on customer tier.
- [MATCH] (implicit) **BR-007**: SLA breach flag set when elapsed time exceeds SLA target during escalation or resolution -> **BR-007**: Check for SLA breach upon escalation.
- [MATCH] (implicit) **BR-011**: Outage affecting >100 circuits auto-upgrades to Severity 1 and starts at escalation level 2 -> **BR-011**: Automatically escalate outage tickets with more than 100 affected circuits to severity 1.
- [MATCH] (implicit) **BR-012**: Critical severity tickets at level 3+ trigger VP notification (result code VP-NOTIFY) -> **BR-012**: Notify VP level for critical severity tickets at or above escalation level 3.
- [MATCH] (implicit) **BR-013**: SLA breach flag is set on resolution if resolved after SLA deadline -> **BR-013**: Set SLA breach flag if resolved after SLA time.

Unmatched extracted (1):
- [EXTRA] **BR-002**: Create a ticket with an initial status of 'OPEN' and set the current escalation level to 1.

## S6 (Gold=12, Extr=15, Matched=11, P=73.3%, R=91.7%)

- [MISS] (explicit) **BR-001**: Validate contract request. RENEW requires customer_id and valid term (12/24/36). All actions need contract_id.
- [MATCH] (explicit) **BR-002**: Only ACTIVE or EXPIRING contracts can be renewed -> **BR-002**: Only ACTIVE or EXPIRING contracts can be renewed.
- [MATCH] (explicit) **BR-003**: Term-based discount: 12mo=5%, 24mo=12%, 36mo=20% -> **BR-003**: Calculate base discount based on the new term selected.
- [MATCH] (explicit) **BR-005**: Loyalty tier by tenure: Silver=24mo, Gold=60mo, Platinum=120mo -> **BR-009**: Determine loyalty tier based on account tenure.
- [MATCH] (explicit) **BR-006**: ETF = remaining_months * $25/month -> **BR-011**: Calculate early termination fee based on remaining months and per-month fee.
- [MATCH] (explicit) **BR-007**: ETF capped at $500 -> **BR-012**: Cap early termination fee at a maximum value.
- [MATCH] (explicit) **BR-008**: Only ACTIVE contracts can be modified or terminated -> **BR-014**: Only ACTIVE contracts can be modified.
- [MATCH] (implicit) **BR-004**: Bundle discount of 5% added when customer has 3+ services and is bundled -> **BR-004**: Bundle discount applies if the contract is bundled and has 3 or more services.
- [MATCH] (implicit) **BR-009**: Loyalty tier adds extra discount: Platinum=3%, Gold=2%, Silver=1% -> **BR-005**: Loyalty tier discount is added based on the customer's loyalty tier.
- [MATCH] (implicit) **BR-010**: Total discount capped at 30% regardless of stacking -> **BR-006**: Cap total discount at 30%.
- [MATCH] (implicit) **BR-011**: Loyalty credit = 2% of annual spend (new_rate * 12 * 0.02) -> **BR-008**: Calculate loyalty credit as 2% of annual spend.
- [MATCH] (implicit) **BR-012**: Platinum loyalty customers get 50% ETF reduction -> **BR-013**: Loyalty platinum customers receive a 50% reduction on the early termination fee.

Unmatched extracted (4):
- [EXTRA] **BR-001**: Validate contract request fields: contract ID and action must not be empty.
- [EXTRA] **BR-007**: Calculate new monthly rate based on the discount percentage.
- [EXTRA] **BR-010**: Only ACTIVE contracts can be terminated.
- [EXTRA] **BR-015**: Query contract always returns 'OK'.

## S7 (Gold=15, Extr=14, Matched=10, P=71.4%, R=66.7%)

- [MATCH] (explicit) **BR-001**: Validate migration request. CHECK requires source and target platforms (must differ). All actions need account_id. -> **BR-001**: Validate migration request by checking if account ID and action are provided, and if the action is valid.
- [MATCH] (explicit) **BR-003**: Active orders block migration eligibility -> **BR-003**: No active orders are allowed for migration.
- [MATCH] (explicit) **BR-004**: More than 5 open tickets blocks migration -> **BR-004**: Limit the number of open tickets to a maximum of 5.
- [MATCH] (explicit) **BR-005**: Complexity: LOW (<=10 services AND <=100GB), MEDIUM (<=50 services AND <=1000GB), HIGH (otherwise) -> **BR-005**: Assess complexity based on the number of services and data size.
- [MATCH] (explicit) **BR-007**: Migration planning requires ELIGIBLE status -> **BR-007**: Plan migration only if the status is ELIGIBLE.
- [MISS] (explicit) **BR-008**: Cost = (services * $150) + (data_gb * $2.50), multiplied by customer type factor
- [MATCH] (explicit) **BR-009**: Migration execution requires PLANNED status -> **BR-009**: Execute migration only if the status is PLANNED.
- [MATCH] (explicit) **BR-010**: Verification requires EXECUTING or COMPLETE status -> **BR-010**: Verify migration only if the status is EXECUTING or COMPLETE.
- [MATCH] (explicit) **BR-012**: Rollback requires EXECUTING or COMPLETE status and rollback must be available -> **BR-012**: Rollback migration only if the status is EXECUTING or COMPLETE.
- [MISS] (implicit) **BR-002**: Source and target platform must be different
- [MATCH] (implicit) **BR-006**: Risk score = (services * 2) + (data_gb / 100) + (tickets * 10), enterprise gets 1.5x, capped at 100 -> **BR-006**: Calculate risk score based on services, data size, and open tickets.
- [MATCH] (implicit) **BR-011**: Enterprise accounts with failed services auto-rollback; non-enterprise get PARTIAL status -> **BR-011**: Check if all services have migrated successfully.
- [MISS] (implicit) **BR-013**: Customer type cost multiplier: Enterprise=2.0x, SMB=1.5x, Consumer=1.0x
- [MISS] (implicit) **BR-014**: Cutover window must be >= estimated duration (LOW=2hr, MEDIUM=4hr, HIGH=8hr)
- [MISS] (implicit) **BR-015**: Successful verification disables rollback permanently

Unmatched extracted (4):
- [EXTRA] **BR-002**: Check eligibility for migration based on active orders and open tickets.
- [EXTRA] **BR-008**: Estimate duration based on complexity level.
- [EXTRA] **BR-013**: Check if rollback is still available before performing rollback.
- [EXTRA] **BR-014**: Query migration status returns OK.

## S8 (Gold=15, Extr=16, Matched=12, P=75.0%, R=80.0%)

- [MATCH] (explicit) **BR-001**: Transaction type must be DEP, WDR, TRF, or BAL -> **BR-001**: Transaction type must be one of deposit, withdrawal, transfer, or balance inquiry.
- [MATCH] (explicit) **BR-002**: Source account must exist in account master -> **BR-002**: Source account must exist in the account file.
- [MATCH] (explicit) **BR-003**: Closed accounts cannot perform any transactions -> **BR-003**: Closed accounts cannot process transactions.
- [MATCH] (explicit) **BR-004**: Frozen accounts allow only balance inquiries -> **BR-004**: Frozen accounts can only perform balance inquiries.
- [MATCH] (explicit) **BR-006**: Transaction amount must be positive for non-inquiry transactions -> **BR-006**: Transaction amount must be positive for all transactions except balance inquiries.
- [MATCH] (explicit) **BR-007**: Withdrawal amount limited by account tier: Standard $5000, Premium $25000, VIP $100000 -> **BR-008**: Withdrawal limits vary by account tier.
- [MISS] (explicit) **BR-010**: Target account must exist for transfers
- [MISS] (explicit) **BR-011**: Target account must not be closed for transfers
- [MATCH] (implicit) **BR-005**: Dormant accounts are reactivated by deposits but reject all other transaction types -> **BR-005**: Dormant accounts can only be reactivated by a deposit.
- [MATCH] (implicit) **BR-008**: Daily withdrawal count limited by tier: Standard 3, Premium 10, VIP unlimited -> **BR-009**: Daily withdrawal count limits vary by account tier.
- [MATCH] (implicit) **BR-009**: Overdraft protection: checking accounts can go negative up to overdraft_limit with $35 fee; savings/business accounts have no overdraft -> **BR-011**: Overdraft is allowed for checking accounts within the overdraft limit.
- [MATCH] (implicit) **BR-012**: Savings accounts must maintain minimum balance of $100 after withdrawal -> **BR-012**: Savings accounts must maintain a minimum balance.
- [MATCH] (implicit) **BR-013**: Fraud flag raised for withdrawals and transfers exceeding $10,000 -> **BR-007**: Withdrawals and transfers over the fraud threshold flag the transaction for review.
- [MATCH] (implicit) **BR-014**: Transfer fee: Standard tier pays $25 fee, Premium and VIP pay no fee. Fee is deducted from source account in addition to transfer amount -> **BR-014**: Effective amount for transfer includes the transfer fee.
- [MISS] (implicit) **BR-015**: Balance inquiry succeeds for frozen accounts (exception to freeze rule)

Unmatched extracted (4):
- [EXTRA] **BR-010**: New balance is computed by subtracting the withdrawal amount from the account balance.
- [EXTRA] **BR-013**: Transfer fees are calculated based on account tier.
- [EXTRA] **BR-015**: Source account must have sufficient funds for the transfer including fees.
- [EXTRA] **BR-016**: Successful transactions are logged in the audit.
