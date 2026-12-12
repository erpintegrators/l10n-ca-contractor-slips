## 20.0.1.7

- Correct signed allocation of fully settled bill and credit groups without payment journal entries.
- Stop calculation and finalization for ambiguous groups until their documents are reconciled.
- Apply CRA weekend and listed public-holiday rules to filing dates.
- Correct the 2026 maintenance notice to start on 23 December.

## 20.0.1.6

- The Odoo Apps listing has a new cover image and states the price: US$199 for this Odoo version. The module is otherwise unchanged.

## 20.0.1.5

- Add optional two-sided recipient slips with matching English or French instructions and paired batch pages.

# 20.0.1.4

- Restrict manual CRA schema downloads to accounting and system administrators.
- Add permission regression tests and Python checks to the build.
- Shorten internal documentation and remove unused code and duplicate assertions.
- Keep return status messages as internal notes.
- Clarify the calendar due-date help.
- Read listing price and currency from the manifest when generating documentation.

Update the module through Odoo Apps, then restart all Odoo workers to load the new code.
Reporting settings, filed XML and calculated amounts retain their existing behavior.
