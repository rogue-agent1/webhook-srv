# webhook-srv
Simple webhook receiver that logs all incoming requests.
```bash
python webhook.py -p 9000 -l webhooks.jsonl
curl -X POST http://localhost:9000/hook -d '{"event":"push"}' -H "Content-Type: application/json"
```
## Zero dependencies. Python 3.6+.
