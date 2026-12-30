# Bugs

## The model found nothing

My first version asked for a list of items with a JSON schema. On the dev set it found 0 of 13. The raw reply was `{"items": []}`: offered an empty list, the small model took it every time. Asking it to pick exactly one item or "none" took it to 11 of 13.

## Plan days were off by one

The schedule counts from zero, and the sheet printed those numbers, so work starting on day 3 read as day 2. Found by reading the output in the browser. A test now covers it.
