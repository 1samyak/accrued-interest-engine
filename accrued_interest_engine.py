"""Calculate and audit simple accrued interest under explicit day-count conventions."""
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, timedelta


def whole(value, name, low=1, high=1200):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value

def day(value, name):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError()
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be YYYY-MM-DD") from None

def money(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name} must be numeric") from None
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result

def run(data):
    start=day(data['previous_coupon'],'previous_coupon')
    end=day(data['settlement'],'settlement')
    nxt=day(data['next_coupon'],'next_coupon')
    if not start <= end <= nxt or start == nxt: raise ValueError('settlement outside coupon period')
    face=money(data['face'],'face'); rate=money(data['annual_coupon_rate'],'annual_coupon_rate')
    if face <= 0 or rate < 0: raise ValueError('positive face and nonnegative rate required')
    method=data.get('day_count','ACT/365F')
    if method == 'ACT/365F': numerator,denominator=(end-start).days,365
    elif method == 'ACT/360': numerator,denominator=(end-start).days,360
    elif method == '30E/360':
        numerator=360*(end.year-start.year)+30*(end.month-start.month)+min(end.day,30)-min(start.day,30)
        denominator=360
    elif method == 'ACT/ACT-REGULAR':
        freq=whole(data.get('payments_per_year',2),'payments_per_year',1,12)
        numerator,denominator=(end-start).days,(nxt-start).days*freq
    else: raise ValueError('unsupported day_count')
    fraction=Decimal(numerator)/Decimal(denominator)
    amount=face*rate*fraction
    return {'day_count':method,'numerator_days':numerator,'denominator_days':denominator,'year_fraction':str(fraction),'accrued_interest':str(amount.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
