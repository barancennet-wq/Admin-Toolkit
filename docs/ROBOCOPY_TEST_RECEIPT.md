# Robocopy Review verification receipt

- Original offline tool; existing seven tracked files unchanged.
- Actual Linux PowerShell 7.4.22 and Python standard-library unittest:
  `python -m unittest discover -s tests -v` with pwsh on PATH.
- 12/12 test methods PASS (40.528 seconds): prior 7, new 5.
- New 76 native CLI invocations (20 codes, 52 invalid cases, 2 example
  plans, 2 deterministic/redacted repeats); 1 native AST parse and exact
  six-command allowlist check. Prior 54 CLI cases and 53,100 independent
  storage arithmetic checks also passed. All fixture data fictional.
- New source SHA256:
  `92ac0c488242806186351d97ca8363c8b0a955145f855cad28c1614c734ada5c`.
- Tests SHA256:
  `63c360ffc92ba7a0a35ccfc0763aa2f3bdb6e6e43e809c72887cf4fdfac1a893`.
- No Robocopy execution, filesystem enumeration, copy or removal by
  the tool, network/credential/host access, or real Windows data.
- Preview is lexical and not a resolved-path safety determination.
- Windows actual Robocopy behavior and Windows PowerShell 5.1 NOT RUN.
- Official Microsoft documentation used for the fixed option semantics
  and return-code threshold; no third-party source copied.
