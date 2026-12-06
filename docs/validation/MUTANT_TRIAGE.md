# Batch 01 — Mutation triage (30-mutant sample)

**Source:** run #81, commit `08c18af4c8edb31f3c6897289998b1a0fcb58e79`  
**Tool:** mutmut 3.10.0 / Python 3.13.18  
**Population:** 1,025 mutants; 706 killed; 319 survived; 68.88% score.  
**Sample:** 10 `core.contracts`, 10 `MT5Client.connect`, 5 `SymbolDiscovery.discover`, 5 `ReconnectPolicy` / `AdaptiveLookback`.

This is a targeted diagnostic sample, not a random sample. It does not classify the remaining 289 survivors.

| # | Mutant | Change | Decision | Follow-up |
|---:|---|---|---|---|
| 1 | `core.contracts.x__finite_number__mutmut_3` | Error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 2 | `core.contracts.x__finite_number__mutmut_6` | Conversion error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 3 | `core.contracts.x__finite_number__mutmut_9` | Non-finite error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 4 | `core.contracts.x__non_negative_integer__mutmut_6` | Error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 5 | `core.contracts.x__utc_datetime__mutmut_2` | Type error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 6 | `core.contracts.x__utc_datetime__mutmut_4` | Offset error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 7 | `core.contracts.x__utc_datetime__mutmut_5` | timezone `or` becomes `and` | `KILLED IN RUN #84` | Added tzinfo/None-offset regression |
| 8 | `core.contracts.x__utc_datetime__mutmut_8` | Awareness error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 9 | `core.contracts.x__utc_datetime__mutmut_9` | `astimezone(UTC)` becomes local timezone | `KILLED IN RUN #84` | Added non-UTC-host regression |
| 10 | `core.contracts.x__utc_datetime__mutmut_10` | UTC-range error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 11 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_4` | Retry warning message removed | `SURVIVED_REQUIRES_REVIEW` | Warning assertion added |
| 12 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_5` | Retry traceback removed | `KILLED IN RUN #84` | `exc_info` assertion added |
| 13 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_6` | Retry warning text removed | `SURVIVED_REQUIRES_REVIEW` | Warning assertion added |
| 14 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_14` | Pending False becomes None | `SURVIVED_EQUIVALENT` | Lock-protected truthiness-only flag |
| 15 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_15` | Pending remains true after successful retry | `SURVIVED_EQUIVALENT` | Connected state remains true; any later health-check failure reasserts pending, and close clears it |
| 16 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_26` | Health-check warning loses traceback | `KILLED IN RUN #84` | Run #83 exposed a weak `is not None` assertion; corrected to require a truthy traceback |
| 17 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_27` | Transient False becomes None | `SURVIVED_EQUIVALENT` | Lock-protected; normalized before exit |
| 18 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_28` | Transient False becomes True | `SURVIVED_EQUIVALENT` | Lock-protected; normalized before exit |
| 19 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_29` | Pending cleared to None after shutdown failure | `SURVIVED_UNTESTED_BEHAVIOR` | Follow-up reconnect regression added |
| 20 | `mt5.connection.client.xǁMT5Clientǁconnect__mutmut_30` | Pending cleared after shutdown failure | `SURVIVED_UNTESTED_BEHAVIOR` | Same retryability regression as #19 |
| 21 | `mt5.symbol_metadata.discovery.xǁSymbolDiscoveryǁdiscover__mutmut_4` | Empty-symbol error text None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 22 | `mt5.symbol_metadata.discovery.xǁSymbolDiscoveryǁdiscover__mutmut_5` | Empty-symbol error text altered | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 23 | `mt5.symbol_metadata.discovery.xǁSymbolDiscoveryǁdiscover__mutmut_6` | Error capitalization changed | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 24 | `mt5.symbol_metadata.discovery.xǁSymbolDiscoveryǁdiscover__mutmut_7` | Error capitalization changed | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 25 | `mt5.symbol_metadata.discovery.xǁSymbolDiscoveryǁdiscover__mutmut_27` | Omits `trade_tick_size` | `KILLED IN RUN #84` | Full metadata assertions added |
| 26 | `mt5.connection.reconnect.xǁReconnectPolicyǁ__post_init____mutmut_3` | Error text becomes None | `SURVIVED_REQUIRES_REVIEW` | Diagnostic text observable |
| 27 | `mt5.connection.reconnect.xǁReconnectPolicyǁ__post_init____mutmut_6` | Rejects one attempt | `KILLED IN RUN #84` | Valid single-attempt test added |
| 28 | `mt5.connection.reconnect.xǁReconnectPolicyǁ__post_init____mutmut_7` | Rejects one attempt | `KILLED IN RUN #84` | Same boundary test as #27 |
| 29 | `mt5.market_data.adaptive_lookback.xǁAdaptiveLookbackǁ__post_init____mutmut_16` | Rejects equal bounds | `KILLED IN RUN #84` | Fixed-size policy test added |
| 30 | `mt5.market_data.adaptive_lookback.xǁAdaptiveLookbackǁ__post_init____mutmut_21` | Boolean type guard `or` becomes `and` | `SURVIVED_EQUIVALENT` | Booleans still fail the subsequent greater-than-one validation |

## Distinct gaps identified

1. UTC normalization must reject a tzinfo whose `utcoffset()` returns None.
2. UTC normalization must not depend on the host's local timezone.
3. Failed stale-session shutdown must remain pending and retry before later reinitialization; successful retry must clear the pending state.
4. Symbol discovery must map `trade_tick_size` as well as other metadata fields.
5. `ReconnectPolicy(max_attempts=1)` is valid.
6. `AdaptiveLookback(minimum_bars == maximum_bars)` is a valid fixed-size policy.

Regression tests for these cases and retry-warning observability have been added to existing tracked test modules. Run #84 killed 10 of the 30 sampled mutants; 7 additional survivors in the sample were classified as equivalent after review. No production behavior was changed in this triage step.

### Follow-up run #83

- 141 tests passed; branch-aware coverage was 97.13%.
- Ruff production, Ruff tests/scripts, and Vulture passed.
- Mutation: 744 killed, 281 survived, score 72.59%.

### Follow-up run #84

- 141 tests passed; branch-aware coverage was 97.13%.
- Ruff production, Ruff tests/scripts, and Vulture passed.
- Mutation: 746 killed, 279 survived, 0 timeout, 0 no-tests, 0 suspicious, 0 segfault, 0 skipped; score 72.78%.
- The 10 sampled mutants killed by the new regression tests are #7, #9, #11, #12, #13, #16, #25, #27, #28, and #29. The 20 sampled survivors consist of 13 diagnostic-message mutants requiring review and 7 behaviorally equivalent internal-state/type mutants.
- The other 259 survivors outside this sample remain unreviewed; no equivalence claim is made.

## Interpretation and limits

- `SURVIVED_EQUIVALENT` is used only for changes that remain internal/lock-protected or are rejected by a later invariant before affecting the public result.
- `SURVIVED_REQUIRES_REVIEW` is not a claim of equivalence; error text and traceback visibility are observable diagnostics.
- `SURVIVED_UNTESTED_BEHAVIOR` identifies missing assertions. The next mutation run must confirm whether the added tests kill those mutants.
- The other 259 survivors outside the sample remain unreviewed and must not be described as equivalent.
