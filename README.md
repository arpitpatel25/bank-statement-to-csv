# Bank statement to CSV, with a box on the page for every value

A short Python script that turns a bank statement (PDF, scan or photo) into a CSV of transactions, checks that the
running balances add up, and draws where each value was read from on the page.

It uses [ReadAnyDoc](https://github.com/arpitpatel25/ReadAnyDoc), an open-source (Apache-2.0) document parser that runs
on your machine with your own Anthropic key.

![The sample statement with a box around every extracted value](sample-statement-boxes.png)

Green box: high confidence. Orange: lower confidence, worth a look.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python statement_to_csv.py sample-statement.pdf
```

On the made-up sample (one page, 12 transactions):

```
12 transactions -> sample-statement.csv
opening 2450.0, closing 3704.61
checks failed: none
cost $0.0067, 46.5 s
```

You get three files:

- `sample-statement.csv`: date, description, money out, money in, balance, one row per transaction
- `sample-statement.json`: the header fields, the transactions, the checks and a citation for every value (text, page, box, confidence)
- `sample-statement-boxes.png`: the page with the citations drawn on it

## The balance check

The script does not trust the model. It walks the transactions from the opening balance and compares every running
balance and the closing balance with what the statement prints. A misread amount shows up as a broken row, for example
`row 6 (2026-03-12 Rent): balance should be 3873.65, statement says 3837.65`. That catches more than a confidence score.

## What to know

- One model call per page, about 0.7 cents for this page on Claude Haiku 5.5 (the default). Long statements cost more and
  take longer: count on 20 to 50 seconds a page.
- On this sample the closing balance was cited from the last transaction row, which prints the same number, not from the
  "Closing balance" line. The value is right; the box is on the other copy.
- The statement is made up (`make_sample.py` draws it). Try it on your own and open an issue if a row comes out wrong.
- Pages are sent to the model provider you choose (Anthropic by default). Nothing goes anywhere else.

Related: [invoice to JSON with citations](https://github.com/arpitpatel25/invoice-to-json-with-citations),
[insurance claim form to JSON](https://github.com/arpitpatel25/insurance-claim-form-to-json) (handwriting and ticked boxes),
[contract key terms with a source for every value](https://gist.github.com/arpitpatel25/ea5f0051aaced483a62077cf681797c6).

Guides: [bank statements to JSON with Claude](https://readanydoc.com/docs/use-cases/bank-statements-to-json/),
[Claude skips table rows in long PDFs: find which page lost them](https://readanydoc.com/docs/use-cases/claude-misses-table-rows/),
[how to check numbers an LLM extracted from a PDF](https://readanydoc.com/docs/use-cases/check-extracted-numbers/).


Apache-2.0.
