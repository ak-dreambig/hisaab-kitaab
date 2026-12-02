#!/bin/bash
# Smoke tests for the KPRA RAG backend. Requires the server running on :8000.
# Usage: ./run.sh in one terminal, ./test_api.sh in another.
set -u
BASE=http://127.0.0.1:8000
fail=0
check() { # check <label> <expected-substring> <actual-file>
  if grep -qF "$2" "$3"; then echo "PASS: $1"; else echo "FAIL: $1 (missing: $2)"; fail=1; fi
}

curl -s $BASE/api/v1/health > /tmp/kpra-health.json
echo "--- health ---"; cat /tmp/kpra-health.json; echo
check "health ok" '"status":"ok"' /tmp/kpra-health.json

curl -s "$BASE/api/v1/rates?q=restaurant&limit=5" > /tmp/kpra-rates.json
echo "--- rates?q=restaurant ---"; head -c 600 /tmp/kpra-rates.json; echo
check "rates returns rows" '"count"' /tmp/kpra-rates.json

echo "--- calculate: restaurant card Rs 100,000 (expect 6%, Rs 6,000) ---"
curl -s -X POST $BASE/api/v1/calculate -H 'Content-Type: application/json' \
  -d '{"kind":"tax","service":"restaurant bill","amount_pkr":100000,"payment_mode":"card"}' \
  > /tmp/kpra-calc-tax.json
cat /tmp/kpra-calc-tax.json; echo
check "card rate 6%" '"rate_pct":6.0' /tmp/kpra-calc-tax.json
check "card tax 6000" '"tax_pkr":6000.0' /tmp/kpra-calc-tax.json

echo "--- calculate: late return 20 days (expect Rs 10,000) ---"
curl -s -X POST $BASE/api/v1/calculate -H 'Content-Type: application/json' \
  -d '{"kind":"late_return","days_late":20}' > /tmp/kpra-calc-pen.json
cat /tmp/kpra-calc-pen.json; echo
check "penalty 10000" '"headline_pkr":10000.0' /tmp/kpra-calc-pen.json

echo "--- calculate: surcharge Rs 100,000, 3 months (expect Rs 6,000) ---"
curl -s -X POST $BASE/api/v1/calculate -H 'Content-Type: application/json' \
  -d '{"kind":"surcharge","tax_due":100000,"months_late":3}' > /tmp/kpra-calc-sur.json
cat /tmp/kpra-calc-sur.json; echo
check "surcharge 6000" '"headline_pkr":6000.0' /tmp/kpra-calc-sur.json

echo "--- ask (REST): restaurant card rate ---"
curl -s -X POST $BASE/api/v1/ask -H 'Content-Type: application/json' \
  -d '{"question":"What is the tax on a restaurant bill of Rs 100,000 paid by card?"}' \
  > /tmp/kpra-ask.json
python3 -c "
import json
d = json.load(open('/tmp/kpra-ask.json'))
print('mode:', d['mode'])
print('sources:', len(d['sources']), '| calculations:', len(d['calculations']))
print('rate_card:', json.dumps(d.get('rate_card'), indent=1)[:400])
print('answer (first 500 chars):', d['answer'][:500])
print('disclaimer present:', 'not legal advice' in d['answer'] or 'not legal advice' in d['disclaimer'])
"
# CalculationOut has no rate_pct field (that is CalculateResponse-only);
# the rate card carries the figure as headline_pkr + formula.
# Note: FastAPI serialises compact JSON, no space after the colon.
check "ask rate card 6% / 6000" '"headline_pkr":6000.0' /tmp/kpra-ask.json

echo "--- ask (REST): penalty 20 days late ---"
curl -s -X POST $BASE/api/v1/ask -H 'Content-Type: application/json' \
  -d '{"question":"What is the penalty if I file my monthly return 20 days late?"}' \
  > /tmp/kpra-ask-pen.json
python3 -c "
import json
d = json.load(open('/tmp/kpra-ask-pen.json'))
print('mode:', d['mode'])
print('calculations:', json.dumps(d['calculations'], indent=1)[:400])
print('answer mentions 10,000:', '10,000' in d['answer'])
print('answer mentions 9,000:', '9,000' in d['answer'])
print('answer (first 400 chars):', d['answer'][:400])
"

echo "--- ask/stream: event order (status -> sources -> token -> done) ---"
curl -s -N -X POST $BASE/api/v1/ask/stream -H 'Content-Type: application/json' \
  -d '{"question":"What is the standard rate of sales tax on services?"}' \
  > /tmp/kpra-stream.txt
python3 -c "
import json
types = []
for line in open('/tmp/kpra-stream.txt'):
    line = line.strip()
    if line.startswith('data:'):
        types.append(json.loads(line[5:])['type'])
print('event types in order:', types)
order = ['status', 'sources', 'token', 'done']
seen = [t for t in types if t in order]
print('sources before first token:', types.index('sources') < types.index('token') if 'sources' in types and 'token' in types else 'n/a')
print('ends with done:', types[-1] == 'done')
"

echo "--- conversations ---"
curl -s $BASE/api/v1/conversations > /tmp/kpra-convs.json
python3 -c "
import json
d = json.load(open('/tmp/kpra-convs.json'))
print('conversations stored:', len(d))
for c in d: print(' ', c['id'][:8], '|', c['title'][:50], '| msgs:', c['message_count'])
"

[ $fail -eq 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $fail
