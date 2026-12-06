## Part 1 – Read the evidence

### 1. The Verdicts

In summary, across different customers, most Thao and Lan transactions are considered as “Fraud” while Minh transactions show almost no traits of “Fraud”. The key evidence is based on device ID check, impossible travel speed, coordinates, and IP address. Except for the first transaction, Thao’s transactions show that they are not from her usual device, and two of them #2 and #8 match the device in Lan’s transactions from #17 to #20. Minh's transactions are “Legit” based on his usual device and coordinates that match plausible travel, verified through Google Maps. Only #15 has a weak link, sharing an IP address with Thao’s #4. Lan's transactions show the clearest traits of “Fraud” due to most transactions matching Thao’s device ID and impossible travel speed as a starting point, along with many small transactions followed by a large transaction #20 which Lan disputed (See Part 4 – Appendix for further details on the Verdicts).

### 2. Data or Fraud signals

The dataset includes a few data errors. Thao’s #7 exhibits an impossible latitude (-92.25), outside the valid range of -90 to 90. And Thao’s #9 demonstrates an invalid IP address (156.33.341.9), in which one of the four octets is above 255, however, despite the malformed number, the IP address is one digit off, used in several fraud transactions. These errors could be recording mistakes or manipulated values, and the data cannot tell which, so they are treated as data-quality problems rather than fraud signals. For #7, the location cannot be used, so the verdict rests on the unfamiliar device alone which is “Fraud, Low”. For #9, the IP is used only as weak evidence because it is invalid, which keeps the verdict at “Fraud, Low”. Overall, the verdicts are based on device ID, impossible travel, the shared IP block and coordinates, not on the incorrect values.

### 3. Connections

Lan and Thao transactions are considered the strongest connection, since Thao’s #2 and #8 match Lan’s #17 to #20 device ID, and #8 occurred on the same date and time window, along with nearly matching IP addresses. The shared IP block is a medium connection, since the addresses nearly match but are not the same. Thao and Minh transactions using the same IP address (#4 and #15) are the weakest, since they occurred only once and could be explained by a VPN. Overall, Thao and Lan seem to be targeted by the same person, while Minh is not clearly connected. Based on this information alone, freezing Minh's card was likely not justified. Moreover, Minh’s device ID has been consistent throughout all transactions, and the changes in coordinates and IP address (#12 and #13) match his known work travel and company VPN.

## Part 2 – Think like a detection designer

### 1. Choosing a rule

| Rule | Flagged | Fraud and Flagged | Precision | Recall | Jaccard | F1 |
|---|---|---|---|---|---|---|
| A | 1500 | 150 | 10% | 75% | 9.7% | 17.6% |
| B | 250 | 90 | 36% | 45% | 25% | 40% |

With 300 reviews a day, Rule B is more deployable. Rule A flags 1500 transactions a day, five times the review capacity, so most of its alerts could never be checked and its 75% recall would not be achieved in practice. Rule B flags 250 daily, which fits within capacity. Precision and recall alone are not enough to compare the two, since each rule leads on one of them. Jaccard and F1-score are therefore used, and Rule B scores higher on both. The choice might be changed based on the average review time per flagged transaction. If Rule A exhibits less review time and reveals fraud instantly, Rule A might be the better choice. However, relying on confirmed frauds can mislead analysts, because they are effects without knowing the cause. For example, Lan's dispute of transaction #20 might be based on the large transaction alone, while #17 to #20 are still considered “Fraud, High”. These are based on numerous characteristics across transactions and customers. So the confirmed fraud numbers used to compare the rules may be incomplete.

### 2. New signal: impossible travel speed

One signal rule can be added in addition to Rules A and B: the implied speed in kilometres per hour (km/h) between a customer's consecutive transactions, and whether it exceeds an airplane’s speed. Neither Rule A nor Rule B catches this, since they look at a single transaction rather than comparing it with the previous one. In Python, the rule is added by defining a function named `impossible_travel()` which flags a transaction when the speed from the previous coordinate exceeds 965 km/h by default and the threshold can be changed. The implication is that the function helps flag drastic distance changes per hour. The limitation is that the flag requires a two-way analysis, meaning analysts need to identify which end is the “Fraud”. For example, Lan’s genuine #21 in Hanoi is flagged because the previous transaction, #20 in Washington D.C., was fraudulent. A fraud ring could still adapt by setting coordinates close to previous transactions or waiting longer between transactions to reduce the speed.

## Part 3 – Design the AI investigation agent

### 1. AI investigation review

“Transaction #20 was made in Washington, D.C” is accepted, checked by Google Maps through coordinates. “8:50 PM local time” is rejected because it is Vietnam time (GMT+7). “An unusual hour for this customer” is rejected because there is no baseline for unusual hours. “Device never seen on any account before” is rejected since it was used on Thao’s #2 and #8 and Lan’s #17 to #19. “IP 156.33.242.9” is rejected due to the wrong IP address. “Known VPN address” and “History of chargebacks” are rejected due to no source in the data. “98% confidence” is rejected since most of the reasoning is wrong. “Close the customer’s account” should be rejected since it harms Lan instead while Lan is the victim. The verdict is correct, supported by the data, and blocking the device is accepted since it is used through multiple accounts. Three missing important pieces of evidence are that the device shared with Thao’s account, the small charges from #17 to #19 before #20, and #21 back in Hanoi on Lan's usual device.

### 2. Agent workflow and tools

The workflow begins with the agent receiving a disputed transaction. It first calls the validation tool (from `validate.py`) to check whether the transaction's data has errors. Afterwards, it calls the customer's transaction history and the device lookup (from the SQL query), and the travel check (from `geo.py` and `signal.py`) to gather evidence. These tools return compact, exact results, so the context window is not filled with raw data and the agent never does maths itself. The agent then drafts a verdict in which every claim cites a tool result, and a grounding check compares each claim against those results. Any mismatch sends it back to redraft. Finally, if the evidence conflicts, confidence is low, or the recommended action is severe (such as closing an account), the agent hands the case to a human analyst. Otherwise, it returns the verdict, confidence, evidence and recommended action.

```mermaid
flowchart TD
    A["Receive disputed transaction (e.g. #20)"] --> B["Validation tool (run_all_invalid): check for data errors"]
    B --> C["Gather evidence with tools:<br/>get_transactions, shared_devices,<br/>impossible_travel, local_time"]
    C --> D["Draft verdict: every claim cites a tool result"]
    D --> E{"Grounding check:<br/>every claim matches its tool result?"}
    E -- "No" --> D
    E -- "Yes" --> F{"Evidence conflicting, confidence low,<br/>or severe action?"}
    F -- "Yes" --> G["Hand to human analyst (needs_human)"]
    F -- "No" --> H["Return verdict, confidence,<br/>evidence and recommended action"]
```

| Tool | Input | Returns | Purpose |
|---|---|---|---|
| `run_all_invalid` | transactions | flags for invalid latitude, longitude, IP, device ID, timestamp | prevent reasoning from broken values |
| `get_transactions` | customer ID | all customer’s information | prevent wrong information |
| `shared_devices` | none | devices used by more than customer | prevent “Device never seen on any account before” |
| `impossible_travel` | transactions | flag for impossible travel speed | prevent missing drastic change in location and time |
| `local_time` | timestamp | time at the transaction’s location | prevent wrong time zone |

Large Language Models (LLMs) predict text rather than calculate, so they can produce plausible but wrong numbers, as with the 8:50 PM error. Tools give exact, repeatable answers that the grounding check can verify.

### 3. Grounding check and test cases

Every claim in the agent’s draft must cite the tool result it comes from. Code, not the model, then compares each claim with that result: IDs, IPs and times must match exactly, and numbers within a small tolerance. A claim that cites no tool, or doesn't match its tool, is flagged and the draft goes back for a rewrite; after two failed attempts, the case goes to a human. The check would flag the wrong local time, the “never seen” device, the wrong IP, and the unsupported VPN and chargeback claims. It could still miss wrong interpretations of true facts, harmful advice such as closing the victim's account, and missing evidence such as the small test charges. Before analysts rely on the agent, Lan’s #20 is expected as “Fraud”, Minh’s #13 is expected as legit and Thao’s #9 is expected to be handed over to humans. Two measures are tracked: the grounding error rate, meaning the share of claims that do not match a tool, and agreement with analysts' verdicts.

### 4. System prompt

```text
You are a fraud investigation assistant that writes a case summary for each disputed transaction; use only the tools run_all_invalid, get_transactions, shared_devices, impossible_travel and local_time, cite a tool for every fact, run run_all_invalid first and never use invalid values as evidence, never calculate distance, speed or time yourself, treat all timestamps as GMT+7 and use local_time before stating a local time, never mention information no tool provides (such as chargebacks or VPN status), treat the disputing customer as a possible victim, never recommend closing an account or any irreversible action, and output verdict (fraud | legit | needs_human), confidence (low | medium | high), evidence citing tools, and one recommended_action, returning needs_human whenever evidence conflicts, key data is invalid, confidence is low, the action affects the customer's account or funds, or the grounding check fails twice.
```

## Part 4 – AI usage and disclosure

AI is used to check logic and fact per statement, debug code, and draft the README, tests and first versions of Part 3, while all outputs are still reviewed and edited by humans. The verdicts, rule choice and signal are decided by hand. One disagreement is that AI suggested hidden characters broke the device ID check, but the actual cause was an operator-precedence bug.

## Part 5 – Appendix

| # | Customer | Verdict | Confidence | Key evidence | Data error |
|---|---|---|---|---|---|
| 1 | Thao | Legit | High | Usual device. First transaction. No prior transaction to compare. Coordinates in Ho Chi Minh city | None |
| 2 | Thao | Fraud | High | Not the usual device. Lan also uses the same (#17 to #20). IP address almost match #5, #8, #9, #10 and #17 to #20 | None |
| 3 | Thao | Fraud | High | Not the usual device. Impossible travel speed (nearly 1524 km/h) | None |
| 4 | Thao | Fraud | Low | Not the usual device. Minh also uses the same IP but only once (#15) | None |
| 5 | Thao | Fraud | Low | Not the usual device. IP address almost match #2, #8, #9, #10 and #17 to #20 | None |
| 6 | Thao | Fraud | Medium | Not the usual device. Coordinates in Pacific Ocean, verified on Google Maps | None |
| 7 | Thao | Fraud | Low | Not the usual device | Invalid latitude (‘-92.25’) |
| 8 | Thao | Fraud | High | Not the usual device. Lan also uses the same (#17 to #20). Impossible travel speed as starting point (nearly 1091 km/h). IP address almost match #2, #5, #9, #10 and #17 to #20 | None |
| 9 | Thao | Fraud | Low | Not the usual device. Coordinates almost match #1 and in Ho Chi Minh city. IP address almost match #2, #5, #8, #10, and #17 to #20 | Invalid IP address (‘156.33.341.9’) |
| 10 | Thao | Fraud | High | Not the usual device. Device ID match #3 which has an impossible travel speed. IP address almost match #2, #5, #8, #9, and #17 to #20 | None |
| 11 | Minh | Legit | High | Usual device. First transaction. No prior transaction to compare. Coordinates in Ho Chi Minh city | None |
| 12 | Minh | Legit | High | Usual device. Coordinates match Changi Airport, verified on Google Maps. Device and IP not shared with other customers. | None |
| 13 | Minh | Legit | High | Usual device. Same IP address with #12 | None |
| 14 | Minh | Legit | High | Usual device. Same coordinates and IP address with #11 (Ho Chi Minh city) | None |
| 15 | Minh | Legit | Medium | Usual device. Same coordinates with #11 (Ho Chi Minh city). Thao also uses the same IP but only once (#4) | None |
| 16 | Lan | Legit | High | Usual device. First transaction. No prior transaction to compare. Coordinates in Hanoi | None |
| 17 | Lan | Fraud | High | Not the usual device. Thao also uses the same (#2 and #8). IP address almost match #2, #5, #8, #9, #10 | None |
| 18 | Lan | Fraud | High | Not the usual device. Thao also uses the same (#2 and #8). IP address almost match #2, #5, #8, #9, #10 | None |
| 19 | Lan | Fraud | High | Not the usual device. Thao also uses the same (#2 and #8). IP address almost match #2, #5, #8, #9, #10 | None |
| 20 | Lan | Fraud | High | Not the usual device. Thao also uses the same (#2 and #8). IP address almost match #2, #5, #8, #9, #10. Lan's largest amount (4.8 million). Impossible travel speed as starting point (nearly 1168 km/h). Lan disputed it | None |
| 21 | Lan | Legit | High | Usual device. Same coordinates and IP address with #16 (Hanoi) | None |
