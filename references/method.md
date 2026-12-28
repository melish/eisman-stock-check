# The method

Source: Steve Eisman, "The Real Eisman Playbook", https://www.youtube.com/watch?v=XwupghZ8G2E
(moats 14:48 to 17:43, valuation 17:43 to 26:55). The rules below paraphrase him. Items marked
**[ours]** are additions of this skill and must not be presented as his.

## Test 1: is it cheap?

"Cheap compared to what?" Compare the yardstick with:
1. **Peers.**
2. **The company's own history.** Near the top of its range, good news is mostly in the price.
3. **Growth.** 30 times earnings with 25% growth can be cheaper than 20 times with 3%.

**[ours]** A comparison counts as cheap when more than 5% below, expensive when more than 5%
above, otherwise in line. Peers means the median of the others in the group. History means
fiscal year-end readings, at least three of them. "Cheap" overall needs all three; one or two
is "partly".

### Choosing the yardstick

Use what the sector's specialists use, whether you agree or not.

| Situation | Field |
|---|---|
| Most profitable companies | `fwd_pe` (professionals look ahead) |
| Banks, insurers | `p_tbv` (price to tangible book) |
| Heavy depreciation or debt, or profit near zero or negative | `ev_ebitda` |

With `ev_ebitda`, repeat his warning that it leaves out what it costs to build the business,
and show capital spending beside it. A P/E on tiny profits (say 60 or 500) says nothing about
value; do not rank on it. He dislikes discounted cash flow, because nobody can forecast decades.

## Test 2: is there a moat?

- Best number: **return on equity, high and kept high for years.** He contrasts JPMorgan at
  about 20% with Citigroup, below 10% for years.
- Best test: **pricing power.** Look for price growth against volume growth and inflation.
- Other kinds: switching costs, network effects, scale, regulation. Ask what could drain it.
- **[ours]** Debt inflates return on equity, so read return on invested capital and debt too.
  Buybacks and spin-offs also shrink equity and distort it.

## Test 3: will the earnings hold?

- The E in P/E is not fixed. People lose the most when a company's earning power changes.
- **Cyclicals look cheapest at the top of the cycle.** Say which kind this is: growth,
  cyclical or safety.
- **Cheap for a reason?** Find the reason and say whether it is temporary.
- "There's never just one cockroach": one guidance cut is often followed by another.
- **[ours]** Compare operating profit with interest. When interest takes most of it, small
  changes in rates or currency decide the result for shareholders.

## Before buying

Write "I own this because..." and the one or two numbers that would prove it wrong. If the
reason stops being true, sell, even if the stock is now cheaper. He calls ignoring this
"thesis creep". The same check applies to stocks already owned.

## Verdicts

| Cheap | Moat | Earnings | Say |
|---|---|---|---|
| yes | yes | yes | Passes. Give the thesis and what would break it. |
| partly | yes | yes | Good business at a fair price. Give the price that would pass. |
| yes | no | any | Likely trap. |
| yes | yes | no | Cheap for a reason. Say what must be resolved first. |
| no | any | any | Not now. |

The build script's `cheap_price` is the price at which all three comparisons are at least 5%
below, with estimates and peers unchanged. With `ev_ebitda` it accounts for debt, so a
company with much debt can need a very large fall. It is arithmetic, not a forecast.
