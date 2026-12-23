# Accrued interest by day-count convention

An interest accrual can differ when one system uses actual days over 360 and another uses a fixed 365 denominator. Instead of comparing only the final amount, this calculator reports the numerator, denominator and year fraction used to produce it.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python accrued_interest_engine.py example.json
```

The example accrues on 1,000 face at a 6% annual coupon from 1 January to 1 April 2026. With `ACT/360`, the previous coupon has run for 90 days: `1,000 × 0.06 × 90/360 = 15.00`. The CLI reports `numerator_days: 90`, `denominator_days: 360` and `year_fraction: "0.25"`.

## Conventions and limits

`ACT/365F` and `ACT/360` divide actual elapsed days by the stated denominator. `30E/360` caps both day numbers at 30 with no special February exception. `ACT/ACT-REGULAR` divides elapsed days by days in the supplied regular coupon period × frequency; it is not a stub-aware ISDA/ICMA implementation. Coupon rate is a decimal; amounts round half-up to cents. Elapsed days include start, exclude settlement, and at the next coupon date the result is the pre-payment accrual. No ex-coupon or business-day rules.

Background: [FINRA accrued-interest calculator](https://accruedinterest.nga.finra.org/) discusses day-count assumptions; this project uses the explicit conventions above.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
