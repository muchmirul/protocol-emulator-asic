# Can a fixed sampling-clock shift meet the existing host contract?

G5.03 / REQ-020, evidence only. Using the frozen B17 host input setup and hold values already published, test whether there is any fixed clock-minus-data delay that lets the host use its full 10 ns setup and 5 ns hold allowance. Use the signed hold values, both transitions, seven used inputs and each retained corner. Distinguish a modeled impossibility from an installed timing measurement. Do not change or select a clock phase, contract, adapter, program or RTL. No STA, simulation, hardware access or gate change.
